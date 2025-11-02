# app/utils/verify_sig.py
import os, hmac, hashlib

_WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"].encode()

def verify_github_signature(raw_body: bytes, sig_header: str | None) -> None:
    if not sig_header:
        raise ValueError("Missing X-Hub-Signature-256")
    sha_name, signature = sig_header.split("=", 1)
    if sha_name != "sha256":
        raise ValueError("Unsupported hash algorithm")
    mac = hmac.new(_WEBHOOK_SECRET, msg=raw_body, digestmod=hashlib.sha256)
    if not hmac.compare_digest(mac.hexdigest(), signature):
        raise ValueError("Invalid signature")
