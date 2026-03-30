"""Embeddings service using OpenAI with cosine similarity via numpy."""

import logging
from typing import List

import numpy as np
import openai

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class EmbeddingsService:
    """Generate text embeddings via OpenAI and compute similarity."""

    MODEL = "text-embedding-3-small"

    def __init__(self) -> None:
        settings = get_settings()
        self._client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    # ------------------------------------------------------------------
    # Core methods
    # ------------------------------------------------------------------
    async def get_embedding(self, text: str) -> List[float]:
        """Get the embedding vector for a single text string."""
        text = text.replace("\n", " ").strip()
        if not text:
            raise ValueError("Cannot compute embedding for empty text.")

        response = await self._client.embeddings.create(
            input=text,
            model=self.MODEL,
        )
        return response.data[0].embedding

    async def batch_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts in a single API call.

        OpenAI supports batched inputs natively, so this is more efficient
        than calling get_embedding in a loop.
        """
        cleaned = [t.replace("\n", " ").strip() for t in texts]
        if not cleaned or all(t == "" for t in cleaned):
            raise ValueError("Cannot compute embeddings for empty texts.")

        response = await self._client.embeddings.create(
            input=cleaned,
            model=self.MODEL,
        )
        # Sort by index to preserve input order
        sorted_data = sorted(response.data, key=lambda d: d.index)
        return [item.embedding for item in sorted_data]

    async def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts.

        Returns a float in [-1, 1] (typically [0, 1] for natural language).
        """
        embeddings = await self.batch_embeddings([text1, text2])
        return self._cosine_similarity(embeddings[0], embeddings[1])

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        """Cosine similarity using numpy."""
        a = np.array(vec_a, dtype=np.float64)
        b = np.array(vec_b, dtype=np.float64)
        dot = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(dot / (norm_a * norm_b))
