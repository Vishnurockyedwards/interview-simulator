"""Simple in-memory vector store for RAG functionality."""

import logging
from dataclasses import dataclass, field
from typing import Any, List

import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class Document:
    """A document with its text content, embedding vector, and optional metadata."""

    text: str
    embedding: List[float]
    metadata: dict[str, Any] = field(default_factory=dict)


class VectorStore:
    """In-memory vector store that supports adding documents and similarity search."""

    def __init__(self) -> None:
        self._documents: List[Document] = []

    @property
    def size(self) -> int:
        """Number of documents currently stored."""
        return len(self._documents)

    def add_documents(
        self,
        texts: List[str],
        embeddings: List[List[float]],
        metadatas: List[dict[str, Any]] | None = None,
    ) -> None:
        """Add documents with their pre-computed embeddings.

        Args:
            texts: The raw text content of each document.
            embeddings: The embedding vector for each document.
            metadatas: Optional metadata dicts for each document.
        """
        if len(texts) != len(embeddings):
            raise ValueError("texts and embeddings must have the same length.")

        metas = metadatas or [{} for _ in texts]
        for text, emb, meta in zip(texts, embeddings, metas):
            self._documents.append(Document(text=text, embedding=emb, metadata=meta))

        logger.info("Added %d documents to vector store (total: %d)", len(texts), self.size)

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[dict[str, Any]]:
        """Find the top-k most similar documents to the query embedding.

        Returns a list of dicts with keys: text, metadata, score.
        Results are sorted by descending similarity score.
        """
        if not self._documents:
            return []

        query_vec = np.array(query_embedding, dtype=np.float64)
        query_norm = np.linalg.norm(query_vec)
        if query_norm == 0:
            return []

        scores: List[tuple[int, float]] = []
        for idx, doc in enumerate(self._documents):
            doc_vec = np.array(doc.embedding, dtype=np.float64)
            doc_norm = np.linalg.norm(doc_vec)
            if doc_norm == 0:
                scores.append((idx, 0.0))
                continue
            similarity = float(np.dot(query_vec, doc_vec) / (query_norm * doc_norm))
            scores.append((idx, similarity))

        # Sort by score descending, take top_k
        scores.sort(key=lambda x: x[1], reverse=True)
        top = scores[:top_k]

        results = []
        for idx, score in top:
            doc = self._documents[idx]
            results.append({
                "text": doc.text,
                "metadata": doc.metadata,
                "score": score,
            })
        return results

    def clear(self) -> None:
        """Remove all documents from the store."""
        count = self.size
        self._documents.clear()
        logger.info("Cleared vector store (%d documents removed)", count)
