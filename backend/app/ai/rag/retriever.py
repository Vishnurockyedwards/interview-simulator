"""Retriever that uses the vector store to find relevant context for questions."""

import logging
from typing import Any, List

from app.ai.embeddings import EmbeddingsService
from app.ai.rag.vector_store import VectorStore

logger = logging.getLogger(__name__)


class Retriever:
    """Retrieves relevant context from the vector store for a given query.

    Combines the EmbeddingsService (to embed the query) with the VectorStore
    (to perform similarity search).
    """

    def __init__(
        self,
        vector_store: VectorStore | None = None,
        embeddings_service: EmbeddingsService | None = None,
    ) -> None:
        self.vector_store = vector_store or VectorStore()
        self.embeddings = embeddings_service or EmbeddingsService()

    async def add_documents(
        self,
        texts: List[str],
        metadatas: List[dict[str, Any]] | None = None,
    ) -> None:
        """Embed and store documents for later retrieval."""
        if not texts:
            return
        embeddings = await self.embeddings.batch_embeddings(texts)
        self.vector_store.add_documents(texts, embeddings, metadatas)
        logger.info("Indexed %d documents into retriever", len(texts))

    async def retrieve(self, query: str, top_k: int = 3) -> List[dict[str, Any]]:
        """Retrieve the most relevant documents for a given query.

        Args:
            query: The search query text.
            top_k: Number of results to return.

        Returns:
            List of dicts with keys: text, metadata, score.
        """
        if self.vector_store.size == 0:
            logger.debug("Vector store is empty; returning no results.")
            return []

        query_embedding = await self.embeddings.get_embedding(query)
        results = self.vector_store.search(query_embedding, top_k=top_k)
        logger.debug(
            "Retrieved %d results for query (top score=%.3f)",
            len(results),
            results[0]["score"] if results else 0.0,
        )
        return results

    async def retrieve_context_string(self, query: str, top_k: int = 3) -> str:
        """Retrieve relevant documents and format them as a single context string.

        Useful for injecting directly into an LLM prompt.
        """
        results = await self.retrieve(query, top_k=top_k)
        if not results:
            return ""
        parts = [f"[Relevance: {r['score']:.2f}] {r['text']}" for r in results]
        return "\n\n".join(parts)

    def clear(self) -> None:
        """Clear all stored documents."""
        self.vector_store.clear()
