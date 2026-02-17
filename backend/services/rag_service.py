import os
import json
import faiss
import numpy as np
from backend.services.embedding_service import embed_texts
from backend.db import get_connection

BASE_VECTOR_PATH = "backend/data/vectorstores"
BASE_CHUNK_PATH = "backend/data/chunks"


def answer_from_documents(user_id: int, query: str) -> str:
    # ---- Resolve company_id ----
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT company_id FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return "Invalid user."

    company_id = row["company_id"]

    vector_path = f"{BASE_VECTOR_PATH}/company_{company_id}.faiss"
    chunk_path = f"{BASE_CHUNK_PATH}/company_{company_id}.json"

    if not (os.path.exists(vector_path) and os.path.exists(chunk_path)):
        return "No policy documents uploaded for your company yet."

    index = faiss.read_index(vector_path)

    with open(chunk_path, "r") as f:
        chunks = json.load(f)

    # ---- Embed query ----
    query_embedding = embed_texts([query])[0]

    # ---- Convert query embedding to NumPy (FAISS requirement) ----
    query_vec = np.array(query_embedding).astype("float32").reshape(1, -1)

    # ---- Search top-k ----
    D, I = index.search(query_vec, k=3)

    matched_chunks = [chunks[i] for i in I[0] if i < len(chunks)]

    if not matched_chunks:
        return "Not found in policy."

    context = "\n".join(matched_chunks)

    from backend.services.llm_service import generate_answer

    return generate_answer(context, query)
