from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from core.settings import config

class SemanticChunker:
    """
    Splits large texts into semantic chunks for vectorization.
    """
    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.TEXT_CHUNK_SIZE,
            chunk_overlap=config.TEXT_CHUNK_OVERLAP,
            separators=["\n\n", "\n", " ", ""]
        )

    def process_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        chunked_output = []
        for doc in documents:
            text_blocks = self.splitter.split_text(doc["content"])
            for block_idx, block_text in enumerate(text_blocks):
                block_meta = doc["metadata"].copy()
                block_meta["block_id"] = block_idx
                chunked_output.append({
                    "content": block_text,
                    "metadata": block_meta
                })
        return chunked_output
