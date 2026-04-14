"""LLM client supporting OpenAI and Google Gemini with retry logic and caching."""

import json
import logging
import asyncio
from pathlib import Path
from functools import lru_cache
from typing import Any

import openai
import google.generativeai as genai

from app.core.config import get_settings
from app.core.constants import AIProvider

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent / "prompts"


def _load_prompt(filename: str) -> str:
    """Load a prompt template from the prompts directory."""
    return (PROMPTS_DIR / filename).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# In-memory response cache (keyed by a hash of the request parameters)
# ---------------------------------------------------------------------------
_cache: dict[str, Any] = {}


def _cache_key(*parts: str) -> str:
    """Build a deterministic cache key from string parts."""
    import hashlib
    raw = "|".join(parts)
    return hashlib.sha256(raw.encode()).hexdigest()


class LLMClient:
    """Unified LLM client that dispatches to OpenAI or Google Gemini."""

    def __init__(self, provider: str | None = None) -> None:
        self.settings = get_settings()
        self.provider = provider or self._detect_provider()
        self._setup_clients()

    def _detect_provider(self) -> str:
        """Pick a provider based on which API key looks valid."""
        openai_key = (self.settings.OPENAI_API_KEY or "").strip()
        google_key = (self.settings.GOOGLE_API_KEY or "").strip()
        # Ignore obvious placeholder values
        if openai_key and "your-" not in openai_key and "your_" not in openai_key:
            return AIProvider.OPENAI
        if google_key and "your-" not in google_key and "your_" not in google_key:
            return AIProvider.GOOGLE
        # Fallback — will fail at call time with a clear error
        logger.warning("No valid AI API key configured — set OPENAI_API_KEY or GOOGLE_API_KEY in .env")
        return AIProvider.OPENAI

    # ------------------------------------------------------------------
    # Provider setup
    # ------------------------------------------------------------------
    def _setup_clients(self) -> None:
        if self.provider == AIProvider.OPENAI:
            self._openai = openai.AsyncOpenAI(api_key=self.settings.OPENAI_API_KEY)
            self._model = self.settings.OPENAI_MODEL
        else:
            genai.configure(api_key=self.settings.GOOGLE_API_KEY)
            self._gemini = genai.GenerativeModel(self.settings.GOOGLE_MODEL)
            self._model = self.settings.GOOGLE_MODEL

    # ------------------------------------------------------------------
    # Low-level completion with retry + exponential backoff
    # ------------------------------------------------------------------
    async def _complete(self, prompt: str, *, max_retries: int = 3) -> str:
        """Send a prompt to the configured LLM and return the raw response text."""
        last_exc: Exception | None = None
        for attempt in range(max_retries):
            try:
                if self.provider == AIProvider.OPENAI:
                    return await self._complete_openai(prompt)
                else:
                    return await self._complete_gemini(prompt)
            except Exception as exc:
                last_exc = exc
                wait = 2 ** attempt  # 1s, 2s, 4s
                logger.warning(
                    "LLM call failed (attempt %d/%d): %s – retrying in %ds",
                    attempt + 1,
                    max_retries,
                    exc,
                    wait,
                )
                await asyncio.sleep(wait)

        raise RuntimeError(
            f"LLM call failed after {max_retries} attempts: {last_exc}"
        ) from last_exc

    async def _complete_openai(self, prompt: str) -> str:
        response = await self._openai.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2048,
        )
        return response.choices[0].message.content or ""

    async def _complete_gemini(self, prompt: str) -> str:
        # google-generativeai is synchronous; run in a thread
        loop = asyncio.get_running_loop()
        response = await loop.run_in_executor(
            None, lambda: self._gemini.generate_content(prompt)
        )
        return response.text or ""

    # ------------------------------------------------------------------
    # JSON helper
    # ------------------------------------------------------------------
    def _parse_json(self, text: str) -> dict[str, Any]:
        """Parse JSON from the LLM response, stripping markdown fences if present."""
        cleaned = text.strip()
        if cleaned.startswith("```"):
            # Remove opening fence (possibly ```json)
            first_newline = cleaned.index("\n")
            cleaned = cleaned[first_newline + 1:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        return json.loads(cleaned.strip())

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    async def generate_questions(
        self,
        role: str,
        difficulty: str,
        count: int = 5,
        question_type: str = "mixed",
    ) -> list[dict[str, str]]:
        """Generate interview questions for a given role and difficulty.

        Returns a list of dicts with keys: question_text, question_type, expected_answer.
        """
        key = _cache_key("questions", role, difficulty, str(count), question_type)
        if key in _cache:
            logger.debug("Returning cached questions for key=%s", key[:12])
            return _cache[key]

        template = _load_prompt("question_prompt.txt")
        prompt = template.format(
            role=role,
            difficulty=difficulty,
            count=count,
            question_type=question_type,
        )

        raw = await self._complete(prompt)
        data = self._parse_json(raw)
        questions: list[dict[str, str]] = data.get("questions", [])

        _cache[key] = questions
        return questions

    async def evaluate_answer(
        self,
        question: str,
        answer: str,
        expected_answer: str | None = None,
    ) -> dict[str, Any]:
        """Evaluate a candidate's answer and return scores + feedback.

        Returns dict with: technical_accuracy, communication_quality,
        strengths, weaknesses, suggestions.
        """
        template = _load_prompt("evaluation_prompt.txt")
        prompt = template.format(
            question=question,
            answer=answer,
            expected_answer=expected_answer or "No expected answer provided.",
        )

        raw = await self._complete(prompt)
        return self._parse_json(raw)

    async def generate_feedback(
        self,
        scores: dict[str, float],
        question: str,
        answer: str,
    ) -> dict[str, Any]:
        """Generate detailed improvement suggestions.

        Returns dict with: overall_assessment, technical_depth,
        communication_tips, confidence_building, action_items.
        """
        template = _load_prompt("feedback_prompt.txt")
        prompt = template.format(
            question=question,
            answer=answer,
            technical_score=scores.get("technical", 0),
            communication_score=scores.get("communication", 0),
            confidence_score=scores.get("confidence", 0),
        )

        raw = await self._complete(prompt)
        return self._parse_json(raw)
