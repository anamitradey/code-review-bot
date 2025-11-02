# app/routes/github_webhook.py
from fastapi import APIRouter, Request, HTTPException, status
from app.utils.verify_sig import verify_github_signature
from app.controllers.github_controller import handle_github_event

router = APIRouter()

@router.post("")
async def github_webhook(request: Request):
    raw_body = await request.body()
    sig_header = request.headers.get("X-Hub-Signature-256")
    try:
        verify_github_signature(raw_body, sig_header)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    event_type = request.headers.get("X-GitHub-Event", "unknown")
    payload = await request.json()

    # fire-and-forget is okay, or await if you need result
    await handle_github_event(event_type, payload)

    return {"ok": True}
