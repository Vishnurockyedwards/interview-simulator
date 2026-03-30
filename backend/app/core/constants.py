from enum import StrEnum


# ---------------------------------------------------------------------------
# Interview roles
# ---------------------------------------------------------------------------
class InterviewRole(StrEnum):
    SDE = "Software Development Engineer"
    DATA_SCIENTIST = "Data Scientist"
    DATA_ENGINEER = "Data Engineer"
    ML_ENGINEER = "Machine Learning Engineer"
    FRONTEND_DEVELOPER = "Frontend Developer"
    BACKEND_DEVELOPER = "Backend Developer"
    FULLSTACK_DEVELOPER = "Fullstack Developer"
    DEVOPS_ENGINEER = "DevOps Engineer"
    QA_ENGINEER = "QA Engineer"
    PRODUCT_MANAGER = "Product Manager"
    HR = "Human Resources"
    SYSTEM_DESIGN = "System Design"


# ---------------------------------------------------------------------------
# Difficulty levels
# ---------------------------------------------------------------------------
class DifficultyLevel(StrEnum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


# ---------------------------------------------------------------------------
# Interview / session statuses
# ---------------------------------------------------------------------------
class InterviewStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


# ---------------------------------------------------------------------------
# Question types
# ---------------------------------------------------------------------------
class QuestionType(StrEnum):
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    SITUATIONAL = "situational"
    CODING = "coding"
    SYSTEM_DESIGN = "system_design"


# ---------------------------------------------------------------------------
# AI provider selection
# ---------------------------------------------------------------------------
class AIProvider(StrEnum):
    OPENAI = "openai"
    GOOGLE = "google"


# ---------------------------------------------------------------------------
# Scoring weights
# ---------------------------------------------------------------------------
SCORING_WEIGHTS = {
    "technical": 0.5,
    "communication": 0.3,
    "confidence": 0.2,
}

# Convenience constants
MAX_QUESTIONS_PER_SESSION = 15
DEFAULT_QUESTIONS_PER_SESSION = 5
ANSWER_TIME_LIMIT_SECONDS = 300  # 5 minutes per question
