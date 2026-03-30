"""General-purpose helper utilities."""

import re
import uuid


def generate_uuid() -> str:
    """Generate a new UUID4 string."""
    return str(uuid.uuid4())


def format_score(score: float, decimals: int = 1) -> str:
    """Format a numeric score for display.

    Examples:
        format_score(85.678)   -> "85.7"
        format_score(100.0)    -> "100.0"
        format_score(0.0, 0)   -> "0"
    """
    return f"{score:.{decimals}f}"


def sanitize_input(text: str) -> str:
    """Sanitize user input by stripping dangerous characters.

    - Removes null bytes
    - Strips leading/trailing whitespace
    - Collapses multiple whitespace to single spaces
    - Removes basic HTML tags
    """
    if not text:
        return ""
    # Remove null bytes
    text = text.replace("\x00", "")
    # Remove HTML tags
    text = re.sub(r"<[^>]+>", "", text)
    # Collapse whitespace
    text = re.sub(r"\s+", " ", text)
    return text.strip()
