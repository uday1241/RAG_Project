import os
from pypdf import PdfReader
from typing import List, Dict, Any
from core.logging_config import setup_logger
from core.errors import DocumentParseError

logger = setup_logger(__name__)

class PDFDocumentLoader:
    """
    Handles the ingestion and parsing of PDF documents.
    """
    @staticmethod
    def extract_content(file_path: str, session_tracker: str, source_name: str) -> List[Dict[str, Any]]:
        logger.info(f"Initiating parsing for: {file_path} [Session: {session_tracker}]")
        extracted_pages = []
        try:
            pdf_reader = PdfReader(file_path)
            for page_index in range(len(pdf_reader.pages)):
                page_obj = pdf_reader.pages[page_index]
                page_text = page_obj.extract_text()
                
                if page_text:
                    clean_text = page_text.strip()
                    if clean_text:
                        meta_info = {
                            "document_source": source_name,
                            "page_number": page_index + 1,
                            "session_tracker": session_tracker
                        }
                        extracted_pages.append({"content": clean_text, "metadata": meta_info})
            
            logger.info(f"Successfully processed {len(extracted_pages)} pages from {source_name}.")
            return extracted_pages
        except Exception as err:
            logger.error(f"Failed parsing PDF {file_path}: {err}")
            raise DocumentParseError(f"Could not extract content from {source_name}: {str(err)}")
