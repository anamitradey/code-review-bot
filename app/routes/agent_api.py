# app/routes/agent_api.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.controllers.agent_controllers import (
    AgentCreate,
    AgentRead,
    AgentUpdate,
    create_agent as create_agent_controller,
    delete_agent_controller,
    get_agent as get_agent_controller,
    list_agents as list_agents_controller,
    set_agent_active as set_agent_active_controller,
    update_agent as update_agent_controller,
)

router = APIRouter(prefix="/agents")

_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")


@router.get("", response_model=list[AgentRead])
def list_agents(db: Session = Depends(get_db)):
    return list_agents_controller(db)


@router.post("", response_model=AgentRead, status_code=status.HTTP_201_CREATED)
def create_agent(agent_data: AgentCreate, db: Session = Depends(get_db)):
    return create_agent_controller(agent_data, db)


@router.get("/{agent_id}", response_model=AgentRead)
def get_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = get_agent_controller(agent_id, db)
    if agent is None:
        raise _NOT_FOUND
    return agent


@router.put("/{agent_id}", response_model=AgentRead)
def update_agent(agent_id: int, agent_data: AgentUpdate, db: Session = Depends(get_db)):
    agent = update_agent_controller(agent_id, agent_data, db)
    if agent is None:
        raise _NOT_FOUND
    return agent


@router.delete("/{agent_id}", response_model=AgentRead)
def delete_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = delete_agent_controller(agent_id, db)
    if agent is None:
        raise _NOT_FOUND
    return agent


@router.post("/{agent_id}/activate", response_model=AgentRead)
def activate_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = set_agent_active_controller(agent_id, True, db)
    if agent is None:
        raise _NOT_FOUND
    return agent


@router.post("/{agent_id}/deactivate", response_model=AgentRead)
def deactivate_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = set_agent_active_controller(agent_id, False, db)
    if agent is None:
        raise _NOT_FOUND
    return agent
