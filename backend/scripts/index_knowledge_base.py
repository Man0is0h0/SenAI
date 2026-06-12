import os
import sys
import time
import logging

# Ensure root directory is on the path for local imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db.database import SessionLocal, Base, engine
from backend.app.rag.loader import load_knowledge_base
from backend.app.rag.indexer import index_document_chunks

logger = logging.getLogger("kb_seeder")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def seed_knowledge_base():
    """Reads, chunks, embeds, and indexes the Markdown policy files."""
    start_time = time.time()
    
    # Establish root and path to knowledge base directory
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    kb_dir = os.path.join(base_dir, "knowledge_base")
    
    logger.info(f"Scanning for knowledge base documentation in: {kb_dir}")
    
    # Check directory
    if not os.path.exists(kb_dir):
        logger.error(f"Cannot locate knowledge base folder at: {kb_dir}")
        return
        
    # 1. Load and chunk documents
    logger.info("Parsing and chunking documents...")
    chunks = load_knowledge_base(kb_dir)
    
    if not chunks:
        logger.warning("No knowledge chunks found. Seeding skipped.")
        return
        
    logger.info(f"Extracted {len(chunks)} text chunks from documentation files.")
    
    # 2. Write chunks to Database
    logger.info("Connecting to database...")
    # Force table creation if not exists
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        logger.info("Starting vector embedding computation and database indexing...")
        indexed_count = index_document_chunks(db, chunks)
        
        elapsed_time = time.time() - start_time
        logger.info("==================================================")
        logger.info("KNOWLEDGE BASE INDEXING COMPLETE")
        logger.info(f"Total time elapsed: {elapsed_time:.2f} seconds")
        logger.info(f"Total chunks indexed: {indexed_count}")
        logger.info("==================================================")
        
    except Exception as err:
        logger.error(f"Indexing seed transaction failed: {err}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_knowledge_base()
