# app/services/github_service.py
from typing import List

from githubkit import GitHub


async def fetch_pr_diffs(client: GitHub, repo: str, pr_number: int) -> List[str]:
    """Return the per-file patch (diff) text for a PR, paginating all files."""
    owner, name = repo.split("/")
    patches: List[str] = []
    async for f in client.paginate(
        client.rest.pulls.async_list_files, owner=owner, repo=name, pull_number=pr_number
    ):
        patch = getattr(f, "patch", None)
        if patch:
            patches.append(f"### {f.filename}\n{patch}")
    return patches


async def post_general_review(client: GitHub, repo: str, pr_number: int, body: str) -> None:
    """Post a single general (COMMENT) review on the PR."""
    owner, name = repo.split("/")
    await client.rest.pulls.async_create_review(
        owner,
        name,
        pr_number,
        body=body,
        event="COMMENT",
    )
