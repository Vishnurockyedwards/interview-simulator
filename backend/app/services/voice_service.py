"""Service for audio transcription and voice metrics analysis."""

import logging
from pathlib import Path
from typing import Any, BinaryIO

import openai

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class VoiceService:
    """Handles audio transcription via OpenAI Whisper and basic voice analysis."""

    SUPPORTED_FORMATS = {"mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm", "ogg"}

    def __init__(self) -> None:
        settings = get_settings()
        self._client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def transcribe_audio(self, audio_file: BinaryIO, filename: str = "audio.webm") -> dict[str, Any]:
        """Transcribe an audio file using OpenAI Whisper API.

        Args:
            audio_file: File-like object containing the audio data.
            filename: Original filename (used to determine format).

        Returns:
            Dict with keys: text, duration (if available), language.
        """
        extension = Path(filename).suffix.lstrip(".").lower()
        if extension not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported audio format '{extension}'. "
                f"Supported: {', '.join(sorted(self.SUPPORTED_FORMATS))}"
            )

        try:
            transcript = await self._client.audio.transcriptions.create(
                model="whisper-1",
                file=(filename, audio_file),
                response_format="verbose_json",
            )

            result = {
                "text": transcript.text,
                "language": getattr(transcript, "language", None),
                "duration": getattr(transcript, "duration", None),
            }

            logger.info(
                "Transcribed audio (%s): %d chars, language=%s",
                filename,
                len(result["text"]),
                result.get("language"),
            )
            return result

        except Exception:
            logger.exception("Audio transcription failed for %s", filename)
            raise

    def analyze_voice_metrics(
        self,
        audio_duration: float,
        text: str,
    ) -> dict[str, Any]:
        """Analyze basic voice metrics from transcription data.

        Args:
            audio_duration: Duration of the audio in seconds.
            text: The transcribed text.

        Returns:
            Dict with pace, estimated_pauses, word_count, and assessment.
        """
        words = text.split()
        word_count = len(words)

        if audio_duration <= 0:
            return {
                "words_per_minute": 0.0,
                "word_count": word_count,
                "audio_duration_seconds": audio_duration,
                "estimated_pauses": 0.0,
                "pace_assessment": "unknown",
                "recommendations": [],
            }

        wpm = (word_count / audio_duration) * 60

        # Estimate pause time: assume average speaking rate of ~150 wpm
        # If actual WPM is lower, the difference suggests pauses
        expected_speaking_time = (word_count / 150) * 60  # seconds
        estimated_pauses = max(0.0, audio_duration - expected_speaking_time)

        # Assess pace
        if wpm < 100:
            pace_assessment = "too_slow"
        elif wpm < 120:
            pace_assessment = "slightly_slow"
        elif wpm <= 160:
            pace_assessment = "ideal"
        elif wpm <= 180:
            pace_assessment = "slightly_fast"
        else:
            pace_assessment = "too_fast"

        # Build recommendations
        recommendations: list[str] = []
        if pace_assessment == "too_slow":
            recommendations.append("Try to increase your speaking pace. Practice delivering answers more fluently.")
        elif pace_assessment == "slightly_slow":
            recommendations.append("Your pace is a bit slow. Practice to build a more natural rhythm.")
        elif pace_assessment == "slightly_fast":
            recommendations.append("Slow down slightly to ensure clarity and let key points land.")
        elif pace_assessment == "too_fast":
            recommendations.append("You are speaking too fast. Slow down and use pauses for emphasis.")

        if estimated_pauses > audio_duration * 0.35:
            recommendations.append(
                "There seem to be significant pauses. Practice to reduce hesitation and filler gaps."
            )

        if word_count < 30:
            recommendations.append("Your answer was quite short. Try to elaborate more on your points.")

        return {
            "words_per_minute": round(wpm, 1),
            "word_count": word_count,
            "audio_duration_seconds": round(audio_duration, 1),
            "estimated_pauses_seconds": round(estimated_pauses, 1),
            "pace_assessment": pace_assessment,
            "recommendations": recommendations,
        }
