import os
import logging
from typing import List, Dict, Any
from backend.app.rag.chunker import chunk_markdown

logger = logging.getLogger("document_loader")

def load_knowledge_base(kb_dir: str) -> List[Dict[str, Any]]:
    """
    Scans the knowledge_base folder, reads all Markdown (.md) documents,
    chunks them, and appends document-level metadata.
    """
    all_chunks = []
    
    if not os.path.exists(kb_dir):
        logger.error(f"Knowledge base directory does not exist: {kb_dir}")
        return []

    for filename in os.listdir(kb_dir):
        if not filename.endswith(".md"):
            continue
            
        file_path = os.path.join(kb_dir, filename)
        logger.info(f"Loading document: {file_path}")
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                
            # Chunk the file contents
            doc_chunks = chunk_markdown(content)
            
            for index, chunk in enumerate(doc_chunks):
                all_chunks.append({
                    "source_doc": filename,
                    "section": chunk["section"],
                    "chunk_text": chunk["text"],
                    "metadata": {
                        "chunk_index": index,
                        "char_count": len(chunk["text"]),
                        "word_count": chunk["word_count"]
                    }
                })
        except Exception as err:
            logger.error(f"Failed to load/parse document {filename}: {err}")
            
    logger.info(f"Successfully loaded and chunked {len(all_chunks)} pieces of context.")
    return all_chunks
