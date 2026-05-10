from typing import List, Dict, Any
from retrieval.vector_db import ChromaDatabaseHandler
from core.logging_config import setup_logger

logger = setup_logger(__name__)

class SemanticRetriever:
    """
    High-level interface for fetching relevant context.
    """
    def __init__(self):
        self.db_handler = ChromaDatabaseHandler()

    def fetch_for_session(self, session_tracker: str, user_question: str) -> List[Dict[str, Any]]:
        logger.info(f"Executing semantic search for: '{user_question}'")
        return self.db_handler.search(session_tracker, user_question)
