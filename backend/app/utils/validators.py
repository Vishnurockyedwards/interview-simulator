"""Input validation utilities."""

from app.core.constants import InterviewRole, DifficultyLevel

# Constraints
MIN_ANSWER_LENGTH = 10
MAX_ANSWER_LENGTH = 10_000

SUPPORTED_AUDIO_FORMATS = {"mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm", "ogg"}

VALID_ROLES = {member.value for member in InterviewRole}
VALID_DIFFICULTIES = {member.value for member in DifficultyLevel}


def validate_answer_length(answer: str) -> tuple[bool, str]:
    """Validate that an answer meets length requirements.

    Returns:
        Tuple of (is_valid, error_message). error_message is empty if valid.
    """
    length = len(answer.strip())
    if length < MIN_ANSWER_LENGTH:
        return False, f"Answer is too short (minimum {MIN_ANSWER_LENGTH} characters, got {length})."
    if length > MAX_ANSWER_LENGTH:
        return False, f"Answer is too long (maximum {MAX_ANSWER_LENGTH} characters, got {length})."
    return True, ""


def validate_audio_format(filename: str) -> tuple[bool, str]:
    """Validate that the audio file has a supported format.

    Returns:
        Tuple of (is_valid, error_message).
    """
    if not filename:
        return False, "Filename is empty."

    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in SUPPORTED_AUDIO_FORMATS:
        return False, (
            f"Unsupported audio format '{extension}'. "
            f"Supported formats: {', '.join(sorted(SUPPORTED_AUDIO_FORMATS))}."
        )
    return True, ""


def validate_role(role: str) -> tuple[bool, str]:
    """Validate that the role is a recognized interview role.

    Accepts both the enum value (e.g. 'Software Development Engineer')
    and common short forms (e.g. 'SDE', 'DS').
    """
    # Accept the full enum values directly
    if role in VALID_ROLES:
        return True, ""

    # Accept the enum name as a shorthand (e.g. "SDE", "HR")
    role_names = {member.name for member in InterviewRole}
    if role.upper() in role_names:
        return True, ""

    return False, (
        f"Unrecognized role '{role}'. "
        f"Valid roles: {', '.join(sorted(VALID_ROLES))}."
    )
