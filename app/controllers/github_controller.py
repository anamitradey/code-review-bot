# app/controllers/github_controller.py
from typing import Any
from app.utils.gh_app_auth import get_installation_client

from app.services.github_service import (
    fetch_pr_diffs,
    post_general_review,
)
from app.services.llm_service import review_with_llm


async def handle_github_event(event_type: str, payload: dict[str, Any]) -> None:
    """
    Dispatch GitHub events you care about.
    """
    if event_type == "pull_request" and payload["action"] in {"opened", "synchronize"}:
        await _review_pull_request(payload)
    elif event_type == "issue_comment" and payload["action"] == "created":
        await _maybe_rereview_on_command(payload)
    # ignore everything else


async def _review_pull_request(pr_payload: dict[str, Any]) -> None:
    installation_id = pr_payload["installation"]["id"]
    client = get_installation_client(installation_id)

    repo = pr_payload["repository"]["full_name"]
    pr_number = pr_payload["number"]

    diffs = await fetch_pr_diffs(client, repo, pr_number)
    prompt = _compose_prompt(pr_payload, diffs)

    review_body = await review_with_llm(prompt)
    await post_general_review(client, repo, pr_number, review_body)


async def _maybe_rereview_on_command(comment_payload: dict[str, Any]) -> None:
    comment = comment_payload["comment"]["body"].strip()
    if comment != "/review":
        return
    # re-use the same flow
    pr_api_url = comment_payload["issue"]["pull_request"]["url"]
    
    pr_json = (await get_installation_client(
        comment_payload["installation"]["id"]
    ).get(pr_api_url)).json() # type: ignore
    await _review_pull_request(pr_json)


def _compose_prompt(pr_payload: dict[str, Any], diffs: list[str]) -> str:
    title = pr_payload["title"]
    body  = pr_payload.get("body") or ""
    diff_text = "\n".join(diffs[:20])  # truncate as you like
    return (
        "You are a senior software engineer reviewing a pull request.\n\n"
        f"PR title: {title}\n\nPR description:\n{body}\n\nDiffs:\n{diff_text}"
    )
