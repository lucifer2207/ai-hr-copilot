import faiss
import os
import pickle
import numpy as np
from typing import List

VECTORSTORE_PATH = "backend/vectorstore/faiss_index/index.pkl"

def create_faiss_index(embeddings: List[List[float]]):
    """
    Creates a FAISS index from a list of embedding vectors.
    """

    # Convert list of lists → NumPy array (float32)
    vectors = np.array(embeddings).astype("float32")

    dim = vectors.shape[1]   # embedding dimension
    index = faiss.IndexFlatL2(dim)

    index.add(vectors)       # FAISS now accepts this

    return index

def save_faiss_index(index):
    os.makedirs("backend/vectorstore/faiss_index", exist_ok=True)
    with open(VECTORSTORE_PATH, "wb") as f:
        pickle.dump(index, f)

def load_faiss_index():
    if not os.path.exists(VECTORSTORE_PATH):
        return None

    with open(VECTORSTORE_PATH, "rb") as f:
        return pickle.load(f)

def search_faiss_index(query_embedding: list[float], top_k: int = 5):
    """
    Searches FAISS index and returns indices of top matching vectors.
    """
    index = load_faiss_index()
    if index is None:
        return []

    import numpy as np

    query_vector = np.array([query_embedding]).astype("float32")
    distances, indices = index.search(query_vector, top_k)

    return indices[0]   # list of indices

