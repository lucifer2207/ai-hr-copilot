import os
import json
import faiss
import numpy as np
from backend.services.pdf_service import extract_text_from_pdf
from backend.services.chunk_service import chunk_text
from backend.services.embedding_service import embed_texts
from backend.db import get_connection

BASE_VECTOR_PATH = "backend/data/vectorstores"
BASE_CHUNK_PATH = "backend/data/chunks"


def process_document_for_company(company_id: int, file):
    # ---- Read PDF ----
    text = extract_text_from_pdf(file.file)

    chunks = chunk_text(text)
    embeddings = embed_texts(chunks)

    # ---- Convert embeddings to NumPy (FAISS expects this) ----
    embeddings_np = np.array(embeddings).astype("float32")

    # ---- Save FAISS index per company ----
    dim = embeddings_np.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings_np)

    os.makedirs(BASE_VECTOR_PATH, exist_ok=True)
    vector_path = f"{BASE_VECTOR_PATH}/company_{company_id}.faiss"
    faiss.write_index(index, vector_path)

    # ---- Save chunks per company ----
    os.makedirs(BASE_CHUNK_PATH, exist_ok=True)
    chunk_path = f"{BASE_CHUNK_PATH}/company_{company_id}.json"

    with open(chunk_path, "w") as f:
        json.dump(chunks, f)

    # ---- Store document record ----
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO document (company_id, filename) VALUES (?, ?)",
        (company_id, file.filename)
    )
    conn.commit()
    conn.close()

    return {
        "status": "uploaded",
        "company_id": company_id,
        "filename": file.filename,
        "num_chunks": len(chunks),
        "num_vectors": len(embeddings)
    }
