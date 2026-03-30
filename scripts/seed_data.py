"""Seed the database with sample users, questions, interviews, and scores.

Usage:
    cd backend
    python -m scripts.seed_data

Or via Docker:
    docker compose exec backend python -m scripts.seed_data
"""

import asyncio
import logging
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Ensure the backend package is importable when running as a script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.base import Base
from app.models.interview import Interview
from app.models.question import Question
from app.models.response import Response
from app.models.score import Score
from app.models.user import User

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

settings = get_settings()

# ---------------------------------------------------------------------------
# Sample data
# ---------------------------------------------------------------------------

SAMPLE_USERS = [
    {
        "email": "alice@example.com",
        "password": "password123",
        "full_name": "Alice Johnson",
        "role": "candidate",
    },
    {
        "email": "bob@example.com",
        "password": "password123",
        "full_name": "Bob Smith",
        "role": "candidate",
    },
    {
        "email": "carol@example.com",
        "password": "password123",
        "full_name": "Carol Williams",
        "role": "candidate",
    },
]

QUESTIONS_BY_ROLE = {
    "SDE": [
        {
            "question_text": "Explain the difference between a process and a thread.",
            "question_type": "technical",
            "expected_answer": (
                "A process is an independent execution unit with its own memory space. "
                "A thread is a lightweight unit of execution within a process that shares "
                "the process's memory. Threads within the same process can communicate "
                "more easily but require synchronization to avoid race conditions."
            ),
        },
        {
            "question_text": "What is the time complexity of searching in a balanced binary search tree?",
            "question_type": "technical",
            "expected_answer": (
                "O(log n) for search, insert, and delete operations in a balanced BST. "
                "This is because the tree height is maintained at log(n) through rotations "
                "or other balancing mechanisms like AVL trees or Red-Black trees."
            ),
        },
        {
            "question_text": "Describe a time you had to debug a particularly challenging production issue.",
            "question_type": "behavioral",
            "expected_answer": None,
        },
        {
            "question_text": "How would you design a URL shortening service like bit.ly?",
            "question_type": "system_design",
            "expected_answer": (
                "Key components: a hash/encoding function to generate short codes, "
                "a database to map short codes to original URLs, a redirect service, "
                "and analytics tracking. Consider base62 encoding, horizontal scaling "
                "with sharding, caching popular URLs in Redis, and rate limiting."
            ),
        },
        {
            "question_text": "What are SOLID principles? Explain each one briefly.",
            "question_type": "technical",
            "expected_answer": (
                "S - Single Responsibility: a class should have one reason to change. "
                "O - Open/Closed: open for extension, closed for modification. "
                "L - Liskov Substitution: subtypes must be substitutable for base types. "
                "I - Interface Segregation: prefer small, specific interfaces. "
                "D - Dependency Inversion: depend on abstractions, not concretions."
            ),
        },
    ],
    "Data Scientist": [
        {
            "question_text": "Explain the bias-variance tradeoff.",
            "question_type": "technical",
            "expected_answer": (
                "Bias is error from oversimplified models (underfitting). Variance is "
                "error from models that are too sensitive to training data (overfitting). "
                "The tradeoff means reducing one often increases the other. The goal is "
                "to find the sweet spot that minimizes total error."
            ),
        },
        {
            "question_text": "What is the difference between L1 and L2 regularization?",
            "question_type": "technical",
            "expected_answer": (
                "L1 (Lasso) adds the absolute value of coefficients as a penalty, "
                "promoting sparsity by driving some coefficients to zero. L2 (Ridge) "
                "adds the squared coefficients, shrinking them uniformly. L1 is useful "
                "for feature selection; L2 is better when all features are relevant."
            ),
        },
        {
            "question_text": "How would you handle a dataset with 40% missing values?",
            "question_type": "situational",
            "expected_answer": (
                "First analyze the missing data pattern (MCAR, MAR, MNAR). Options include: "
                "dropping columns with excessive missing data, imputation (mean, median, KNN, "
                "or model-based), using algorithms that handle missing values natively like "
                "XGBoost, or creating indicator variables for missingness."
            ),
        },
        {
            "question_text": "Walk me through how you would build a recommendation system.",
            "question_type": "system_design",
            "expected_answer": (
                "Approaches: collaborative filtering (user-user or item-item), content-based "
                "filtering, or hybrid. Steps: collect interaction data, build a user-item "
                "matrix, apply matrix factorization or neural collaborative filtering, "
                "evaluate with metrics like precision@k, recall@k, and NDCG. Consider "
                "cold-start problems and scalability."
            ),
        },
    ],
    "Product Manager": [
        {
            "question_text": "How would you prioritize features for a new product launch?",
            "question_type": "situational",
            "expected_answer": (
                "Use frameworks like RICE (Reach, Impact, Confidence, Effort) or MoSCoW "
                "(Must-have, Should-have, Could-have, Won't-have). Gather user feedback, "
                "analyze competitor landscape, align with business goals, and work with "
                "engineering to estimate effort. Create a roadmap with clear milestones."
            ),
        },
        {
            "question_text": "Tell me about a product decision you made using data.",
            "question_type": "behavioral",
            "expected_answer": None,
        },
        {
            "question_text": "How do you measure the success of a product feature after launch?",
            "question_type": "technical",
            "expected_answer": (
                "Define success metrics before launch: adoption rate, engagement metrics, "
                "retention impact, NPS changes, and revenue impact. Use A/B testing to "
                "isolate the feature's effect. Track both leading indicators (daily active "
                "usage) and lagging indicators (monthly retention, revenue)."
            ),
        },
    ],
}

# Sample answers for generating scored interviews
SAMPLE_ANSWERS = [
    "A process is an independent program in execution with its own memory space. A thread is a lightweight unit within a process sharing its memory. Threads are more efficient for concurrent tasks but need synchronization mechanisms like mutexes to prevent race conditions.",
    "The time complexity is O(log n) because at each step we eliminate half of the remaining nodes, similar to binary search. This holds for balanced trees like AVL or Red-Black trees.",
    "At my previous company, we had a memory leak in production causing periodic crashes. I used heap profiling tools to identify that a cache was growing unbounded. I implemented an LRU eviction policy and added monitoring alerts. The fix reduced memory usage by 60%.",
    "I would use a base62 encoding scheme to generate short codes from auto-incrementing IDs. The system would have a web server for redirects, a database for URL mappings, Redis for caching hot URLs, and an analytics service. For scale, I would shard the database by hash of the short code.",
    "SOLID principles guide object-oriented design. Single Responsibility means each class does one thing. Open-Closed means extend behavior without modifying existing code. Liskov Substitution ensures derived classes can replace base classes. Interface Segregation keeps interfaces focused. Dependency Inversion means high-level modules should not depend on low-level modules directly.",
]


async def seed_database() -> None:
    """Populate the database with sample data."""
    engine = create_async_engine(settings.async_database_url, echo=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        async with session.begin():
            # ----- Users -----
            users: list[User] = []
            for user_data in SAMPLE_USERS:
                user = User(
                    id=uuid.uuid4(),
                    email=user_data["email"],
                    hashed_password=hash_password(user_data["password"]),
                    full_name=user_data["full_name"],
                    role=user_data["role"],
                )
                session.add(user)
                users.append(user)
                logger.info("Created user: %s (%s)", user.full_name, user.email)

            await session.flush()

            # ----- Interviews with questions -----
            roles_and_difficulties = [
                ("SDE", "medium"),
                ("SDE", "hard"),
                ("Data Scientist", "medium"),
                ("Product Manager", "easy"),
            ]

            for idx, (role, difficulty) in enumerate(roles_and_difficulties):
                user = users[idx % len(users)]
                now = datetime.now(timezone.utc)

                interview = Interview(
                    id=uuid.uuid4(),
                    user_id=user.id,
                    role=role,
                    difficulty=difficulty,
                    status="completed",
                    started_at=now - timedelta(hours=1),
                    completed_at=now - timedelta(minutes=30),
                    created_at=now - timedelta(hours=2),
                )
                session.add(interview)
                await session.flush()

                questions_data = QUESTIONS_BY_ROLE.get(role, QUESTIONS_BY_ROLE["SDE"])
                total_scores: list[float] = []

                for q_idx, q_data in enumerate(questions_data):
                    question = Question(
                        id=uuid.uuid4(),
                        interview_id=interview.id,
                        question_text=q_data["question_text"],
                        question_type=q_data["question_type"],
                        expected_answer=q_data.get("expected_answer"),
                        order_number=q_idx + 1,
                    )
                    session.add(question)
                    await session.flush()

                    # Create a response and score for each question
                    answer_text = SAMPLE_ANSWERS[q_idx % len(SAMPLE_ANSWERS)]
                    response = Response(
                        id=uuid.uuid4(),
                        question_id=question.id,
                        user_id=user.id,
                        answer_text=answer_text,
                        is_voice_input=False,
                    )
                    session.add(response)
                    await session.flush()

                    # Generate somewhat realistic scores
                    import random

                    technical = round(random.uniform(55.0, 95.0), 1)
                    communication = round(random.uniform(50.0, 90.0), 1)
                    confidence = round(random.uniform(45.0, 85.0), 1)
                    overall = round(
                        technical * 0.5 + communication * 0.3 + confidence * 0.2, 1
                    )

                    score = Score(
                        id=uuid.uuid4(),
                        response_id=response.id,
                        technical_score=technical,
                        communication_score=communication,
                        confidence_score=confidence,
                        overall_score=overall,
                        strengths=["Clear explanation", "Good structure"],
                        weaknesses=["Could provide more examples"],
                        suggestions=["Practice with real-world scenarios"],
                        detailed_feedback=(
                            f"## Overall Assessment\n"
                            f"Your answer scored {overall}/100 overall.\n\n"
                            f"## Technical Depth\n"
                            f"Technical accuracy was {technical}/100.\n\n"
                            f"## Communication Tips\n"
                            f"Communication quality was {communication}/100."
                        ),
                    )
                    session.add(score)
                    total_scores.append(overall)

                # Update interview total score
                interview.total_score = (
                    round(sum(total_scores) / len(total_scores), 1)
                    if total_scores
                    else 0.0
                )

                logger.info(
                    "Created interview: %s (%s, %s) - score: %.1f",
                    role,
                    difficulty,
                    user.full_name,
                    interview.total_score,
                )

        logger.info("Database seeding complete.")

    await engine.dispose()


def main() -> None:
    """Entry point for the seed script."""
    logger.info("Starting database seed...")
    asyncio.run(seed_database())
    logger.info("Done.")


if __name__ == "__main__":
    main()
