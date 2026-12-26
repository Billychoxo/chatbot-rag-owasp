import os
import chromadb
from chromadb.utils import embedding_functions

DATA_PATH = "data/owasp_top10.txt"
DB_PATH = "./chroma_db"
COLLECTION_NAME = "owasp_knowledge"

def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        raw_text = f.read()

    # Chunking berbasis paragraf (tiap blok dipisah baris kosong)
    chunks = [chunk.strip() for chunk in raw_text.split("\n\n") if chunk.strip()]

    client = chromadb.PersistentClient(path=DB_PATH)
    ef = embedding_functions.DefaultEmbeddingFunction()

    # Reset koleksi agar tidak duplikat saat dijalankan ulang
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef
    )

    ids = [f"owasp_{i+1}" for i in range(len(chunks))]
    metadatas = []
    for i, chunk in enumerate(chunks):
        first_line = chunk.splitlines()[0].strip("[]")
        metadatas.append({"source": first_line, "chunk_id": i + 1})

    collection.add(
        documents=chunks,
        ids=ids,
        metadatas=metadatas
    )
    print(f"Berhasil mengindeks {len(chunks)} chunk ke ChromaDB di '{DB_PATH}'.")

if __name__ == "__main__":
    main()