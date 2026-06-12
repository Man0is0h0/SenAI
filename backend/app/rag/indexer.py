import json
import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from backend.app.db.models import KnowledgeChunk
from backend.app.rag.embeddings import get_embeddings_batch

logger = logging.getLogger("indexer")

def index_document_chunks(db: Session, chunks: List[Dict[str, Any]], batch_size: int = 50) -> int:
    """
    Takes list of chunks, generates vector embeddings in batches,
    and inserts them into the database. Implements upsert-by-deletion (clearing
    the document's existing chunks first to prevent duplication).
    """
    if not chunks:
        return 0

    # Group by source doc to perform safe upserts
    source_docs = {chunk["source_doc"] for chunk in chunks}
    
    try:
        # Clear existing records for these source documents
        for doc in source_docs:
            deleted_count = db.query(KnowledgeChunk).filter(KnowledgeChunk.source_doc == doc).delete()
            if deleted_count > 0:
                logger.info(f"Cleared {deleted_count} stale vector chunks for document {doc}")
        db.commit()
    except Exception as err:
        db.rollback()
        logger.error(f"Failed to clear existing index for documents: {err}")
        raise err

    # Process batch embedding generation and DB insertions
    inserted_count = 0
    
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [chunk["chunk_text"] for chunk in batch]
        
        try:
            # Generate embeddings in batch
            embeddings = get_embeddings_batch(texts)
            
            # Map batch objects to SQLAlchemy models
            db_chunks = []
            for index, chunk in enumerate(batch):
                db_chunk = KnowledgeChunk(
                    source_doc=chunk["source_doc"],
                    section=chunk["section"],
                    chunk_text=chunk["chunk_text"],
                    embedding=embeddings[index],
                    chunk_metadata=json.dumps(chunk["metadata"])
                )
                db_chunks.append(db_chunk)
                
            db.bulk_save_objects(db_chunks)
            db.commit()
            inserted_count += len(batch)
            logger.info(f"Indexed batch of {len(batch)} chunks ({inserted_count}/{len(chunks)})")
        except Exception as err:
            db.rollback()
            logger.error(f"Error bulk saving index batch starting at index {i}: {err}")
            raise err
            
    return inserted_count
