# app/services/db_service.py
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import get_settings

DATABASE_URL = get_settings().DATABASE_URL

class Base(DeclarativeBase):
    """Shared SQLAlchemy declarative base."""


# 1️⃣ create the shared engine (opens a pool under the hood)
engine = create_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    pool_pre_ping=True,
)

# 2️⃣ factory that gives you a new Session bound to that engine
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def ensure_schema() -> None:
    """Lightweight, idempotent schema reconciliation for additive columns.

    We have no migration tool (Alembic); ``create_all`` creates missing tables
    but never alters existing ones. This adds columns introduced after a table
    was first created so an older ``dev.db`` keeps working without a wipe.
    """
    from sqlalchemy import inspect, text

    inspector = inspect(engine)
    if "agents" not in inspector.get_table_names():
        return  # create_all will build it fresh with every column
    existing = {col["name"] for col in inspector.get_columns("agents")}
    if "provider" not in existing:
        with engine.begin() as conn:
            conn.execute(
                text("ALTER TABLE agents ADD COLUMN provider VARCHAR(50) "
                     "NOT NULL DEFAULT 'openai'")
            )

