# app/services/github_service.py
from typing import List
# from app.utils.gh_app_auth import get_installation_client

async def fetch_pr_diffs(client, repo: str, pr_number: int) -> List[str]:
    owner, name = repo.split("/")
    files = (await client.rest.pulls.list_files(owner, name, pr_number)).json()
    return [f["patch"] for f in files if f.get("patch")]

async def post_general_review(client, repo: str, pr_number: int, body: str):
    owner, name = repo.split("/")
    await client.rest.pulls.create_review(
        owner, name, pr_number,
        body=body,
        event="COMMENT"
    )
