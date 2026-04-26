import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application configuration settings.
    Loads from environment variables if present.
    """
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'), 
        env_file_encoding='utf-8', 
        extra='ignore'
    )

    # LLM Settings
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.1-8b-instant"  # Specific model name for Groq
    
    # Chroma DB Settings
    CHROMA_DB_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data_ingest", "chroma_db")
    COLLECTION_NAME: str = "indian_colleges"

    # Embedding Settings
    # We use a fast, local sentence-transformers model. 
    # This avoids external API calls just for embeddings.
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2" 

settings = Settings()
