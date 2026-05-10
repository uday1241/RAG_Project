import chromadb
from typing import List, Dict, Any
from core.settings import config
from retrieval.embedding_engine import build_embedding_engine
from core.logging_config import setup_logger

logger = setup_logger(__name__)

class ChromaDatabaseHandler:
    """
    Manages interactions with the Chroma vector database.
    """
    def __init__(self):
        self.db_client = chromadb.PersistentClient(path=config.DB_STORAGE_PATH)
        self.embedder = build_embedding_engine()
    
    def _create_embed_wrapper(self):
        class ChromaEmbeddingWrapper:
            def __init__(self, model):
                self.model = model
            def __call__(self, input):
                if isinstance(input, str):
                    input = [input]
                elif not isinstance(input, list):
                    input = list(input)
                return self.model.embed_documents(input)
            def embed_query(self, input):
                if isinstance(input, str):
                    return self.model.embed_query(input)
                elif isinstance(input, list) and len(input) > 0:
                    return [self.model.embed_query(q) for q in input]
                return []
            def name(self):
                return "custom_huggingface_wrapper"
        return ChromaEmbeddingWrapper(self.embedder)

    def store_blocks(self, tracking_id: str, blocks: List[Dict[str, Any]]):
        logger.info(f"Storing {len(blocks)} blocks for tracking ID: {tracking_id}")
        
        safe_id = tracking_id.replace("-", "_").replace(".", "_")
        col_name = f"tracker_{safe_id}"
        
        try:
            db_collection = self.db_client.get_or_create_collection(
                name=col_name, 
                embedding_function=self._create_embed_wrapper()
            )
            
            block_ids = [f"{b['metadata']['document_source']}_p{b['metadata']['page_number']}_b{b['metadata']['block_id']}" for b in blocks]
            block_texts = [b["content"] for b in blocks]
            block_metas = [b["metadata"] for b in blocks]
            
            db_collection.upsert(
                ids=block_ids,
                documents=block_texts,
                metadatas=block_metas
            )
            logger.info("Blocks successfully stored in Vector DB.")
        except Exception as e:
            logger.error(f"Storage failed: {e}")
            raise

    def search(self, tracking_id: str, search_query: str, max_results: int = config.MAX_RETRIEVAL_RESULTS) -> List[Dict[str, Any]]:
        safe_id = tracking_id.replace("-", "_").replace(".", "_")
        col_name = f"tracker_{safe_id}"
        try:
            db_collection = self.db_client.get_collection(name=col_name, embedding_function=self._create_embed_wrapper())
            
            search_output = db_collection.query(
                query_texts=[search_query],
                n_results=max_results
            )
            
            if not search_output["documents"] or len(search_output["documents"]) == 0 or len(search_output["documents"][0]) == 0:
                return []
                
            docs, metas = search_output["documents"][0], search_output["metadatas"][0]
            dists = search_output["distances"][0] if "distances" in search_output and search_output["distances"] else [0]*len(docs)
            
            results = []
            for d, m, dist in zip(docs, metas, dists):
                results.append({
                    "content": d,
                    "metadata": m,
                    "match_score": 1 - dist if dist else 0
                })
            return results
        except Exception as e:
            logger.warning(f"Collection {col_name} missing or search failed: {e}")
            return []
            
    def purge_tracker(self, tracking_id: str):
        safe_id = tracking_id.replace("-", "_").replace(".", "_")
        col_name = f"tracker_{safe_id}"
        try:
            self.db_client.delete_collection(name=col_name)
            logger.info(f"Purged collection: {col_name}")
        except Exception:
            pass
