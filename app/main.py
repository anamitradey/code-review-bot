# app/main.py
from fastapi import FastAPI
from app.routes.github_webhook import router as gh_router

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(title="PR Review Bot")
app.include_router(gh_router, prefix="/webhooks/github")
