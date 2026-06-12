import sys
import os
import pytest
from sqlalchemy.orm import Session

# Add parent path to sys path for absolute imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db.database import SessionLocal, Base, engine
from backend.app.db.models import KnowledgeChunk
from backend.app.rag.chunker import chunk_markdown
from backend.app.rag.embeddings import get_embedding
from backend.app.rag.indexer import index_document_chunks
from backend.app.rag.retriever import retrieve_relevant_chunks

def test_markdown_chunking():
    """Verifies that markdown content splits correctly by headers and aggregates text."""
    import textwrap
    test_md = textwrap.dedent("""\
        # Pricing Policy
        SenAI Solutions Standard plan costs $49 per seat.
        
        ## Section A: Non-Profits
        Registered 501(c)(3) entities receive 30% off.
    """)
    
    chunks = chunk_markdown(test_md, max_chunk_words=10, overlap_words=2)
    assert len(chunks) >= 2
    # Verify metadata tracking
    assert any(chunk["section"] == "Pricing Policy" for chunk in chunks)
    assert any(chunk["section"] == "Section A: Non-Profits" for chunk in chunks)


def test_embedding_dimension():
    """Ensures generated embedding vectors match the required 384 dimensions."""
    test_text = "Standard plan pricing details"
    vector = get_embedding(test_text)
    
    assert isinstance(vector, list)
    assert len(vector) == 384
    assert all(isinstance(val, float) for val in vector)


def test_indexing_and_semantic_retrieval():
    """Verifies the complete flow of indexing chunks and retrieving them semantically."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    test_doc = "test_unit_policy.md"
    try:
        # Mock chunks representing distinct policy themes with unique keywords
        mock_chunks = [
            {
                "source_doc": test_doc,
                "section": "Non-Profit Discount",
                "chunk_text": "SenAI offers a flat 30% discount on Standard and Pro plans for nonprofitxyzcharity 501(c)(3) entities.",
                "metadata": {"idx": 0}
            },
            {
                "source_doc": test_doc,
                "section": "Uptime Compensation",
                "chunk_text": "Enterprise SLA guarantees 99.9% uptime. Failure triggers 10% credit per 30 minutes of downtime for slacreditabc system.",
                "metadata": {"idx": 1}
            }
        ]
        
        # 1. Test indexing write
        indexed = index_document_chunks(db, mock_chunks)
        assert indexed == 2
        
        # 2. Test semantic search query matches non-profit
        query_non_profit = "How much discount do nonprofitxyzcharity get?"
        matches = retrieve_relevant_chunks(db, query_non_profit, top_k=1)
        
        assert len(matches) == 1
        assert matches[0]["source"] == test_doc
        assert matches[0]["section"] == "Non-Profit Discount"
        assert "30%" in matches[0]["content"]
        assert matches[0]["score"] > 0.0
        
        # 3. Test semantic search query matches SLA
        query_outage = "What are service credits for slacreditabc outage?"
        matches_outage = retrieve_relevant_chunks(db, query_outage, top_k=1)
        
        assert len(matches_outage) == 1
        assert matches_outage[0]["source"] == test_doc
        assert matches_outage[0]["section"] == "Uptime Compensation"
        assert "99.9%" in matches_outage[0]["content"]
        
    finally:
        # Clean up database records created during test runs
        db.query(KnowledgeChunk).filter(KnowledgeChunk.source_doc == test_doc).delete()
        db.commit()
        db.close()
