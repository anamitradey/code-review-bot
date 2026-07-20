from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.models.Agent import Agent


class AgentCreate(BaseModel):
    name: str = Field(..., max_length=100)
    provider: Literal["openai", "anthropic"] = "openai"
    model: str = Field(..., max_length=100)
    generation_prompt: str
    evaluation_prompt: str = ""
    active: bool = True


class AgentUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    provider: Literal["openai", "anthropic"] | None = None
    model: str | None = Field(default=None, max_length=100)
    generation_prompt: str | None = None
    evaluation_prompt: str | None = None
    active: bool | None = None


class AgentRead(AgentCreate):
    id: int

    model_config = {"from_attributes": True}


def list_agents(db: Session) -> List[Agent]:
    return db.query(Agent).all()


def get_agent(agent_id: int, db: Session) -> Agent | None:
    return db.get(Agent, agent_id)


def create_agent(agent_data: AgentCreate, db: Session) -> Agent:
    agent = Agent(**agent_data.model_dump())
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


def update_agent(agent_id: int, agent_data: AgentUpdate, db: Session) -> Agent | None:
    agent = db.get(Agent, agent_id)
    if agent is None:
        return None
    for field, value in agent_data.model_dump(exclude_unset=True).items():
        setattr(agent, field, value)
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


def delete_agent_controller(agent_id: int, db: Session) -> Agent | None:
    agent = db.get(Agent, agent_id)
    if agent is None:
        return None
    db.delete(agent)
    db.commit()
    return agent


def set_agent_active(agent_id: int, active: bool, db: Session) -> Agent | None:
    agent = db.get(Agent, agent_id)
    if agent is None:
        return None
    agent.active = active
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent
