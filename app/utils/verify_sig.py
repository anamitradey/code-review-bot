# app/utils/verify_sig.py
import hashlib
import hmac

from app.config import get_settings


def verify_github_signature(raw_body: bytes, sig_header: str | None) -> None:
    secret = get_settings().WEBHOOK_SECRET
    if not secret:
        raise ValueError("Webhook secret not configured (set WEBHOOK_SECRET)")
    if not sig_header:
        raise ValueError("Missing X-Hub-Signature-256")
    sha_name, _, signature = sig_header.partition("=")
    if sha_name != "sha256":
        raise ValueError("Unsupported hash algorithm")
    mac = hmac.new(secret.encode(), msg=raw_body, digestmod=hashlib.sha256)
    if not hmac.compare_digest(mac.hexdigest(), signature):
        raise ValueError("Invalid signature")
