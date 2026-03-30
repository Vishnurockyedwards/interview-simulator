from sqlalchemy.orm import DeclarativeBase, MappedAsDataclass


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all ORM models.

    Every model should inherit from this class so that Alembic can
    auto-detect schema changes.
    """

    pass
