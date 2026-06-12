import logging
from typing import List
import numpy as np

logger = logging.getLogger("embeddings")

# Try initializing local model, falling back to mock if libraries or downloads are unavailable
try:
    from sentence_transformers import SentenceTransformer
    # downloads model automatically if not cached in HF_HOME
    model = SentenceTransformer("all-MiniLM-L6-v2")
    logger.info("Loaded local SentenceTransformer model: all-MiniLM-L6-v2")
    MOCK_EMBEDDINGS = False
except Exception as e:
    logger.warning(
        f"Unable to initialize local sentence-transformers model ({e}). Using deterministic mock embedding generator."
    )
    model = None
    MOCK_EMBEDDINGS = True


def get_embedding(text: str) -> List[float]:
    """Generates a 384-dimensional float vector for the input text."""
    if MOCK_EMBEDDINGS or model is None:
        # Generate a deterministic vector based on text content hashing
        seed = sum(ord(char) for char in text) % (2**32)
        rng = np.random.default_rng(seed)
        vec = rng.normal(0, 1, 384)
        # Normalize to unit length (cosine similarity is dot product)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()
        
    try:
        raw_emb = model.encode(text, convert_to_numpy=True)
        # Enforce unit normalization
        norm = np.linalg.norm(raw_emb)
        if norm > 0:
            raw_emb = raw_emb / norm
        return raw_emb.tolist()
    except Exception as err:
        logger.error(f"Error encoding embedding: {err}")
        # Return fallback zeros vector
        return [0.0] * 384


def get_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """Encodes a list of texts into a list of embedding vectors."""
    if MOCK_EMBEDDINGS or model is None:
        return [get_embedding(t) for t in texts]
        
    try:
        raw_embs = model.encode(texts, convert_to_numpy=True)
        results = []
        for emb in raw_embs:
            norm = np.linalg.norm(emb)
            if norm > 0:
                emb = emb / norm
            results.append(emb.tolist())
        return results
    except Exception as err:
        logger.error(f"Batch embedding generation failure: {err}")
        return [[0.0] * 384 for _ in texts]
