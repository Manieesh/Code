from __future__ import annotations

import hashlib
from functools import lru_cache

import numpy as np


@lru_cache(maxsize=1)
def _load_model():
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer("sentence-transformers/paraphrase-MiniLM-L3-v2")
    except Exception:
        return None


def _hash_embedding(text: str, dim: int = 384) -> np.ndarray:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    data = np.frombuffer((digest * ((dim // len(digest)) + 1))[:dim], dtype=np.uint8)
    emb = data.astype(np.float32)
    norm = np.linalg.norm(emb)
    return emb / norm if norm else emb


def embed_texts(texts: list[str]) -> np.ndarray:
    model = _load_model()
    if model is None:
        return np.vstack([_hash_embedding(t) for t in texts])
    vectors = model.encode(texts, normalize_embeddings=True)
    return np.array(vectors, dtype=np.float32)


def embed_query(text: str) -> np.ndarray:
    return embed_texts([text])[0]
