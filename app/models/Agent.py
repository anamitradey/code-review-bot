from __future__ import annotations

from datetime import datetime
from typing import Final

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.services.db_service import Base

_PREVIEW_LENGTH: Final[int] = 80

class Agent(Base):
    """Persisted configuration for an OpenAI agent."""

    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    provider: Mapped[str] = mapped_column(
        String(50), nullable=False, default="openai", server_default="openai"
    )
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    generation_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    evaluation_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="1"
    )
    sessions: Mapped[list["AgentSession"]] = relationship(
        back_populates="agent",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    @property
    def system_prompt(self) -> str:
        """Backward-compatible alias used by existing services."""
        return self.generation_prompt

    @system_prompt.setter
    def system_prompt(self, value: str) -> None:
        self.generation_prompt = value

    @property
    def generation_prompt_preview(self) -> str:
        """Short preview used by dashboards."""
        return self._preview(self.generation_prompt)

    @property
    def evaluation_prompt_preview(self) -> str:
        """Short preview used by dashboards."""
        return self._preview(self.evaluation_prompt)

    @staticmethod
    def _preview(value: str, length: int = _PREVIEW_LENGTH) -> str:
        if len(value) <= length:
            return value
        return value[: length - 1].rstrip() + "…"


class AgentSession(Base):
    """Tracks OpenAI agent/session identifiers for auditing past reviews."""

    __tablename__ = "agent_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    agent_id: Mapped[int] = mapped_column(
        ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    openai_agent_id: Mapped[str] = mapped_column(String(128), nullable=False)
    openai_session_id: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    agent: Mapped[Agent] = relationship(back_populates="sessions")
