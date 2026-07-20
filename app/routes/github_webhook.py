# app/routes/github_webhook.py
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, status

from app.utils.verify_sig import verify_github_signature
from app.controllers.github_controller import handle_github_event

router = APIRouter()


@router.post("")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    raw_body = await request.body()
    sig_header = request.headers.get("X-Hub-Signature-256")
    try:
        verify_github_signature(raw_body, sig_header)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    event_type = request.headers.get("X-GitHub-Event", "unknown")
    payload = await request.json()

    # Return 200 immediately; run the (slow) LLM review out of band so we don't
    # trip GitHub's ~10s webhook delivery timeout.
    background_tasks.add_task(handle_github_event, event_type, payload)
    return {"ok": True}
