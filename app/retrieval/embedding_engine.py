from langchain_community.embeddings import HuggingFaceEmbeddings
from core.settings import config

def build_embedding_engine():
    """
    Initializes and returns the embedding model specified in configuration.
    """
    return HuggingFaceEmbeddings(
        model_name=config.EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': False}
    )
