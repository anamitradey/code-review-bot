# app/controllers/github_controller.py
import asyncio
import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.utils.gh_app_auth import get_installation_client
from app.services.github_service import fetch_pr_diffs, post_general_review
from app.services.llm_service import generate_review
from app.services.db_service import SessionLocal
from app.models.Agent import Agent

logger = logging.getLogger(__name__)


async def handle_github_event(event_type: str, payload: dict[str, Any]) -> None:
    """Dispatch the GitHub events we care about."""
    try:
        if event_type == "pull_request" and payload.get("action") in {"opened", "synchronize"}:
            await _review_pull_request(payload)
        elif event_type == "issue_comment" and payload.get("action") == "created":
            await _maybe_rereview_on_command(payload)
    except Exception:  # pragma: no cover - background task, never surfaces to GitHub
        logger.exception("Failed to handle GitHub event %s", event_type)


async def _review_pull_request(pr_payload: dict[str, Any]) -> None:
    installation_id = pr_payload["installation"]["id"]
    client = get_installation_client(installation_id)

    repo = pr_payload["repository"]["full_name"]
    pr_number = pr_payload["number"]

    diffs = await fetch_pr_diffs(client, repo, pr_number)
    if not diffs:
        logger.info("PR %s#%s has no reviewable diff; skipping.", repo, pr_number)
        return

    agents = _get_active_agents()
    if not agents:
        logger.info("No active reviewers; skipping automated review.")
        return

    diff_text = "\n\n".join(diffs)
    await asyncio.gather(
        *(_run_agent_review(agent, diff_text, client, repo, pr_number) for agent in agents)
    )


async def _maybe_rereview_on_command(comment_payload: dict[str, Any]) -> None:
    comment = comment_payload["comment"]["body"].strip()
    if comment != "/review":
        return
    issue = comment_payload.get("issue", {})
    if "pull_request" not in issue:
        return  # comment was on a plain issue, not a PR

    client = get_installation_client(comment_payload["installation"]["id"])
    pr_api_url = issue["pull_request"]["url"]
    resp = await client.arequest("GET", pr_api_url)
    await _review_pull_request(resp.json())


async def _run_agent_review(
    agent: Agent, diff: str, client, repo: str, pr_number: int
) -> None:
    system_prompt = agent.generation_prompt
    if agent.evaluation_prompt:
        system_prompt += "\n\nEvaluation Criteria:\n" + agent.evaluation_prompt

    review_body = await generate_review(
        provider=agent.provider,
        model=agent.model,
        system_prompt=system_prompt,
        diff=diff,
    )
    header = f"### 🤖 {agent.name}\n\n"
    await post_general_review(client, repo, pr_number, header + review_body)


def _get_active_agents() -> list[Agent]:
    db: Session = SessionLocal()
    try:
        stmt = select(Agent).where(Agent.active.is_(True))
        return list(db.execute(stmt).scalars())
    finally:
        db.close()
