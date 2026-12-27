# Asisten Keamanan Aplikasi Web (OWASP Top 10 RAG)
Tugas Final Pemrograman Lanjut | Kelompok 6 | Nur Israq Wahyunita 60900124043 & Nur Fadhilah Amaliah 60900124048 | Sistem Informasi, UIN Alauddin Makassar

Chatbot edukasi keamanan siber dan mitigasi celah aplikasi web berbasis **Retrieval-Augmented Generation (RAG)** menggunakan **OWASP Top 10** sebagai basis pengetahuan. Proyek ini dibuat untuk memenuhi **Final Project (Capstone Project) Mata Kuliah Kecerdasan Buatan (MK55)**, Program Studi Sistem Informasi, UIN Alauddin Makassar.

## Fitur Utama
- **Pencarian Semantik (RAG):** Menggunakan ChromaDB dengan 50 topik pengetahuan keamanan aplikasi web dan mitigasi OWASP Top 10.
- **Respons Cepat (Streaming):** Terintegrasi dengan Gemini API (`gemini-3.5-flash-lite`) menggunakan *streaming* untuk menekan waktu tunggu respons awal.
- **Sitasi Sumber & Metrik Latensi:** Setiap jawaban menyertakan sumber referensi dari basis pengetahuan serta waktu respons awal (TTFT) dan total latensi.
- **Batasan Etika AI (Anti-Halusinasi):** Menolak secara sopan pertanyaan di luar domain (*out-of-domain*) maupun permintaan eksploitasi/peretasan.

## Struktur Repositori
```text
chatbot-rag-owasp/
├── data/
│   └── owasp_top10.txt     # Basis pengetahuan (50 chunk OWASP & keamanan web)
├── .gitignore
├── requirements.txt
├── ingest.py               # Script chunking & indexing ke ChromaDB
├── app.py                  # Aplikasi utama Streamlit (UI + RAG)
└── README.md
