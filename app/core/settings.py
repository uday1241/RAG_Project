import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

# Base directory mapping
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

class AppConfiguration(BaseSettings):
    GROQ_API_KEY: str = ""
    
    LANGCHAIN_TRACING_V2: str = "true"
    LANGCHAIN_ENDPOINT: str = "https://api.smith.langchain.com"
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_PROJECT: str = "Enterprise_RAG_Core"
    
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    LLM_PROVIDER: str = "groq"
    MODEL_NAME: str = "llama-3.1-8b-instant"
    
    DB_STORAGE_PATH: str = str(PROJECT_ROOT / "database_store")
    DOC_UPLOAD_DIR: str = str(PROJECT_ROOT / "uploaded_assets")
    
    TEXT_CHUNK_SIZE: int = 1000
    TEXT_CHUNK_OVERLAP: int = 200
    MATCH_THRESHOLD: float = 0.6
    MAX_RETRIEVAL_RESULTS: int = 8
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

config = AppConfiguration()

# Ensure necessary directories exist
os.makedirs(config.DB_STORAGE_PATH, exist_ok=True)
os.makedirs(config.DOC_UPLOAD_DIR, exist_ok=True)
