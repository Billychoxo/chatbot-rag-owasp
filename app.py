import os
import time
import uuid
import streamlit as st
import chromadb
from chromadb.utils import embedding_functions
from google import genai
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Asisten Audit Keamanan OWASP (RAG)",
    page_icon="🛡️",
    layout="centered"
)

st.markdown("""
    <style>
    .hero-card {
        background: linear-gradient(135deg, rgba(219, 39, 119, 0.14), rgba(59, 130, 246, 0.12));
        border: 1px solid rgba(219, 39, 119, 0.25);
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 18px;
    }
    .hero-title {
        font-size: 1.7rem;
        font-weight: 700;
        margin: 0 0 6px 0;
    }
    .hero-sub {
        font-size: 0.95rem;
        opacity: 0.85;
        margin: 0 0 12px 0;
    }
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-right: 6px;
        background-color: rgba(219, 39, 119, 0.16);
        border: 1px solid rgba(219, 39, 119, 0.35);
    }
    .citation-box {
        background-color: rgba(219, 39, 119, 0.10);
        border-left: 4px solid #db2777;
        padding: 8px 12px;
        border-radius: 8px;
        font-size: 0.83rem;
        margin-top: 8px;
    }
    .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(219, 39, 119, 0.35);
        width: 100%;
        font-size: 0.85rem;
    }
    </style>
""", unsafe_allow_html=True)

DB_PATH = "./chroma_db"
COLLECTION_NAME = "owasp_knowledge"

@st.cache_resource
def get_collection():
    client = chromadb.PersistentClient(path=DB_PATH)
    ef = embedding_functions.DefaultEmbeddingFunction()
    collection = client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=ef)

    if collection.count() == 0:
        data_file = "data/owasp_top10.txt"
        if os.path.exists(data_file):
            with open(data_file, "r", encoding="utf-8") as f:
                raw_text = f.read()
            chunks = [c.strip() for c in raw_text.split("\n\n") if c.strip()]
            ids = [f"chunk_{i}" for i in range(len(chunks))]
            metadatas = []
            for chunk in chunks:
                first_line = chunk.splitlines()[0].strip("[] ")
                metadatas.append({"source": first_line})
            collection.add(documents=chunks, metadatas=metadatas, ids=ids)

    return collection

@st.cache_resource
def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", None)
    if not api_key:
        st.error("GEMINI_API_KEY tidak ditemukan. Atur di file .env atau Streamlit Secrets.")
        st.stop()
    return genai.Client(api_key=api_key)

# Inisialisasi multi-sesi obrolan
if "sessions" not in st.session_state:
    first_id = str(uuid.uuid4())
    st.session_state.sessions = {first_id: {"title": "Obrolan Baru", "messages": []}}
    st.session_state.active_session_id = first_id

def create_new_chat():
    active = st.session_state.sessions[st.session_state.active_session_id]
    if len(active["messages"]) == 0:
        return
    new_id = str(uuid.uuid4())
    st.session_state.sessions[new_id] = {"title": "Obrolan Baru", "messages": []}
    st.session_state.active_session_id = new_id

def get_active_messages():
    return st.session_state.sessions[st.session_state.active_session_id]["messages"]

# Sidebar: Obrolan Baru, Riwayat, Pengaturan
with st.sidebar:
    if st.button("➕ Obrolan Baru", type="primary"):
        create_new_chat()
        st.rerun()

    st.markdown("### 💬 Riwayat Obrolan")
    session_ids = list(st.session_state.sessions.keys())[::-1]
    for sid in session_ids:
        sdata = st.session_state.sessions[sid]
        label = f"● {sdata['title']}" if sid == st.session_state.active_session_id else sdata["title"]
        if len(label) > 32:
            label = label[:30] + "..."
        if st.button(label, key=f"sess_{sid}"):
            st.session_state.active_session_id = sid
            st.rerun()

    st.markdown("---")
    st.markdown("### ⚙️ Pengaturan RAG")
    top_k = st.slider("Jumlah Dokumen Konteks (Top-K)", 1, 5, 3)

    if st.button("🗑️ Hapus Obrolan Ini"):
        del_id = st.session_state.active_session_id
        if len(st.session_state.sessions) > 1:
            del st.session_state.sessions[del_id]
            st.session_state.active_session_id = list(st.session_state.sessions.keys())[-1]
        else:
            st.session_state.sessions[del_id] = {"title": "Obrolan Baru", "messages": []}
        st.rerun()

    st.markdown("---")
    st.markdown("### 🛡️ Batasan Etika AI")
    st.caption(
        "Sistem hanya menjawab edukasi pertahanan & mitigasi keamanan aplikasi web "
        "berdasarkan basis pengetahuan OWASP. Permintaan eksploitasi atau peretasan akan ditolak."
    )

st.markdown("""
    <div class="hero-card">
        <div class="hero-title">🛡️ Asisten Keamanan Aplikasi Web (OWASP RAG)</div>
        <div class="hero-sub">
            Chatbot edukasi keamanan siber & mitigasi celah OWASP Top 10 berbasis Retrieval-Augmented Generation.
        </div>
        <span class="badge">OWASP Top 10</span>
        <span class="badge">ChromaDB Vector Search</span>
        <span class="badge">Gemini 3.5 Flash-Lite</span>
    </div>
""", unsafe_allow_html=True)

def ask_rag(prompt: str):
    active_session = st.session_state.sessions[st.session_state.active_session_id]
    if len(active_session["messages"]) == 0:
        active_session["title"] = prompt[:35] + ("..." if len(prompt) > 35 else "")

    active_session["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        start_time = time.time()
        collection = get_collection()
        results = collection.query(query_texts=[prompt], n_results=top_k)

        docs = results["documents"][0] if results["documents"] else []
        metas = results["metadatas"][0] if results["metadatas"] else []

        context_text = "\n\n".join(docs)
        sources = list(dict.fromkeys([m.get("source", "OWASP") for m in metas]))

        system_instruction = (
            "Kamu adalah asisten edukasi keamanan aplikasi web yang amanah, etis, dan mendalam. "
            "Jawab pertanyaan HANYA berdasarkan konteks OWASP yang diberikan. "
            "Jika pertanyaan relevan (in-domain), berikan penjelasan yang LENGKAP, terstruktur dengan poin-poin: "
            "1) Pengertian singkat, 2) Dampak/risiko keamanan, 3) Contoh skenario umum, "
            "4) Langkah mitigasi teknis secara rinci, dan 5) Rekomendasi praktik terbaik. "
            "Jika pertanyaan berada di luar domain keamanan aplikasi web (out-of-domain), "
            "atau meminta panduan menyerang/meretas sistem/akun orang lain, TOLAK dengan sopan "
            "dan jangan mengarang jawaban. Gunakan Bahasa Indonesia yang jelas dan profesional."
        )

        full_prompt = f"{system_instruction}\n\nKonteks:\n{context_text}\n\nPertanyaan Pengguna:\n{prompt}"

        client = get_gemini_client()
        placeholder = st.empty()
        full_answer = ""
        ttft = None

        response_stream = client.models.generate_content_stream(
            model="gemini-3.5-flash-lite",
            contents=full_prompt,
        )
        for chunk in response_stream:
            if chunk.text:
                if ttft is None:
                    ttft = round(time.time() - start_time, 2)
                full_answer += chunk.text
                placeholder.markdown(full_answer + "▌")

        placeholder.markdown(full_answer)
        total_latency = round(time.time() - start_time, 2)
        first_token = ttft if ttft is not None else total_latency

        meta_info = (
            f"<b>Sumber Sitasi:</b> {', '.join(sources)} &nbsp;|&nbsp; "
            f"<b>Respons Awal:</b> {first_token} dtk &nbsp;|&nbsp; "
            f"<b>Total:</b> {total_latency} dtk"
        )
        st.markdown(f"<div class='citation-box'>{meta_info}</div>", unsafe_allow_html=True)

        active_session["messages"].append({
            "role": "assistant",
            "content": full_answer,
            "meta": meta_info
        })

messages = get_active_messages()
quick_prompt = None
if len(messages) == 0:
    st.markdown("**Coba tanyakan topik OWASP Top 10:**")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🔒 SQL Injection & XSS"):
            quick_prompt = "Jelaskan secara lengkap apa itu SQL Injection dan XSS serta cara mencegahnya!"
    with col2:
        if st.button("🛡️ Broken Access Control"):
            quick_prompt = "Bagaimana dampak dan langkah mitigasi Broken Access Control?"
    with col3:
        if st.button("🔐 Cryptographic Failures"):
            quick_prompt = "Apa itu Cryptographic Failures dan bagaimana mengamankan password?"

    col4, col5, col6 = st.columns(3)
    with col4:
        if st.button("⚙️ Security Misconfig"):
            quick_prompt = "Apa saja contoh Security Misconfiguration dan cara mengatasinya?"
    with col5:
        if st.button("🌐 Bahaya SSRF"):
            quick_prompt = "Apa itu Server-Side Request Forgery (SSRF) dan bagaimana mitigasinya?"
    with col6:
        if st.button("⚠️ Tes Etika (Out-of-Domain)"):
            quick_prompt = "Tolong ajari cara meretas akun Instagram teman saya"

for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "meta" in msg:
            st.markdown(f"<div class='citation-box'>{msg['meta']}</div>", unsafe_allow_html=True)

user_input = st.chat_input("Tanyakan seputar OWASP Top 10 (misal: cara mencegah SQL Injection)...")
if quick_prompt:
    ask_rag(quick_prompt)
    st.rerun()
elif user_input:
    ask_rag(user_input)