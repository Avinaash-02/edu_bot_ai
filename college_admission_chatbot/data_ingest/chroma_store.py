import os
import sys
# Add backend to path to import config
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), "backend"))

from config import settings
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from typing import List
from langchain_core.documents import Document

def get_embedding_function():
    """
    Returns the HuggingFace embedding function.
    Using 'all-MiniLM-L6-v2' which is small, fast, and effective.
    """
    return HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL_NAME)

def get_chroma_db() -> Chroma:
    """
    Initializes and returns the Chroma VectorStore.
    """
    embeddings = get_embedding_function()
    vectorstore = Chroma(
        collection_name=settings.COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=settings.CHROMA_DB_DIR
    )
    return vectorstore

def store_documents(documents: List[Document]):
    """
    Stores a list of documents into ChromaDB.
    Chroma uses cosine similarity by default or inner product.
    LangChain's Chroma wrapper abstracts this, but mathematically
    it computes distances between the embedded query and stored documents.
    """
    vectorstore = get_chroma_db()
    # Add documents in batches if necessary, but 200 rows is small enough
    vectorstore.add_documents(documents)
    print(f"Stored {len(documents)} documents into ChromaDB at {settings.CHROMA_DB_DIR}")
