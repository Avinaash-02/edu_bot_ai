from langchain_community.vectorstores import Chroma
from services.embedding_service import get_embeddings
from config import settings

_vectorstore = None

def get_vectorstore():
    """
    Returns the Chroma vectorstore singleton.
    """
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = Chroma(
            collection_name=settings.COLLECTION_NAME,
            embedding_function=get_embeddings(),
            persist_directory=settings.CHROMA_DB_DIR
        )
    return _vectorstore

def retrieve_top_k(query: str, k: int = 5):
    """
    Retrieves the top K most relevant documents for a given query
    using Cosine Similarity (the default distance metric under the hood).
    """
    vectorstore = get_vectorstore()
    results = vectorstore.similarity_search(query, k=k)
    return results

def get_all_documents():
    """
    Retrieves all documents for the checklist filtering.
    (In a real large-scale app, we might query an SQL DB. Here, we can 
    extract from Chroma or read the CSV directly. We will return Chroma docs 
    to keep everything consistent.)
    """
    vectorstore = get_vectorstore()
    # Since we have ~200 colleges, we can just fetch all by searching an empty string with a large k
    # Or fetch from DB directly
    try:
        data = vectorstore.get()
        return data
    except Exception as e:
        print(f"Error fetching all documents: {e}")
        return {"documents": [], "metadatas": []}
