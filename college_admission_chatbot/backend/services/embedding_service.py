from langchain_huggingface import HuggingFaceEmbeddings
from config import settings

_embeddings = None

def get_embeddings():
    """
    Returns a singleton instance of the HuggingFace embeddings model.
    This model converts text into a high-dimensional vector.
    """
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL_NAME)
    return _embeddings
