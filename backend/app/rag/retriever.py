import json
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Dict, Any
from backend.app.db.models import KnowledgeChunk
from backend.app.rag.embeddings import get_embedding

def retrieve_relevant_chunks(db: Session, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Computes query embedding and runs a cosine similarity vector search.
    On PostgreSQL, queries are executed via pgvector distance metrics in SQL.
    On SQLite, similarity metrics are computed in memory using numpy.
    """
    query_vector = get_embedding(query)
    dialect_name = db.bind.dialect.name
    
    if dialect_name == "postgresql":
        # pgvector operator <=> represents cosine distance (1 - cosine_similarity).
        # We calculate similarity as 1 - distance.
        results = db.query(
            KnowledgeChunk,
            (1 - KnowledgeChunk.embedding.cosine_distance(query_vector)).label("similarity")
        ).order_by(KnowledgeChunk.embedding.cosine_distance(query_vector)).limit(top_k).all()
        
        return [
            {
                "source": row[0].source_doc,
                "section": row[0].section,
                "score": float(row[1]),
                "content": row[0].chunk_text,
                "metadata": json.loads(row[0].chunk_metadata) if row[0].chunk_metadata else {}
            } for row in results
        ]
    else:
        # Local SQLite fallback: Load all chunks and calculate similarity using numpy
        chunks = db.query(KnowledgeChunk).all()
        if not chunks:
            return []
            
        q_vec = np.array(query_vector, dtype=np.float32)
        results = []
        
        for chunk in chunks:
            # Reconstruct list from database field
            if isinstance(chunk.embedding, bytes):
                c_vec = np.frombuffer(chunk.embedding, dtype=np.float32)
            else:
                c_vec = np.array(chunk.embedding, dtype=np.float32)
                
            # Vector magnitude computation
            q_norm = np.linalg.norm(q_vec)
            c_norm = np.linalg.norm(c_vec)
            
            if q_norm > 0 and c_norm > 0:
                similarity = np.dot(q_vec, c_vec) / (q_norm * c_norm)
            else:
                similarity = 0.0
                
            results.append((chunk, similarity))
            
        # Sort by similarity score descending
        results.sort(key=lambda x: x[1], reverse=True)
        top_results = results[:top_k]
        
        return [
            {
                "source": item[0].source_doc,
                "section": item[0].section,
                "score": float(item[1]),
                "content": item[0].chunk_text,
                "metadata": json.loads(item[0].chunk_metadata) if item[0].chunk_metadata else {}
            } for item in top_results
        ]
