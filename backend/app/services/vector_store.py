from __future__ import annotations

from pathlib import Path

import faiss
import numpy as np

from .storage import FAISS_INDEX_FILE


class FaissStore:
    def __init__(self) -> None:
        self.index = None

    def load(self, dim: int = 384) -> None:
        if Path(FAISS_INDEX_FILE).exists():
            self.index = faiss.read_index(str(FAISS_INDEX_FILE))
        else:
            self.index = faiss.IndexFlatIP(dim)

    def add(self, embeddings: np.ndarray) -> None:
        if self.index is None:
            self.load(embeddings.shape[1])
        self.index.add(embeddings)
        faiss.write_index(self.index, str(FAISS_INDEX_FILE))

    def search(self, query_embedding: np.ndarray, top_k: int = 4) -> tuple[np.ndarray, np.ndarray]:
        if self.index is None:
            self.load(query_embedding.shape[0])
        if self.index.ntotal == 0:
            return np.array([]), np.array([])
        scores, idx = self.index.search(np.array([query_embedding], dtype=np.float32), top_k)
        return scores[0], idx[0]


vector_store = FaissStore()
