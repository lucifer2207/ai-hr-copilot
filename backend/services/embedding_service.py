from langchain_openai import OpenAIEmbeddings
from backend.config import OPENAI_API_KEY

embeddings_model = OpenAIEmbeddings(
    api_key=OPENAI_API_KEY,
    model="text-embedding-3-small"
)

def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Converts list of texts into embeddings using OpenAI.
    """
    return embeddings_model.embed_documents(texts)
