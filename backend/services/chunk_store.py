import os
import json

CHUNK_STORE_PATH = "backend/vectorstore/faiss_index/chunks.json"

def save_chunks(chunks: list[str]):
    os.makedirs("backend/vectorstore/faiss_index", exist_ok=True)

    with open(CHUNK_STORE_PATH, "w") as f:
        json.dump(chunks, f)

def load_chunks():
    if not os.path.exists(CHUNK_STORE_PATH):
        return []

    with open(CHUNK_STORE_PATH, "r") as f:
        return json.load(f)
