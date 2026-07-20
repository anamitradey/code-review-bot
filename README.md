# Code-Review Bot

A GitHub App that lets you create **custom AI code reviewers** from a dashboard.
Each reviewer has its own model (OpenAI or Anthropic/Claude) and prompts; when a
pull request is opened or updated, every active reviewer reads the PR diff and
posts a review comment.

## Architecture

```
frontend/agent-dashboard  React + Vite dashboard — create / edit / delete reviewers
        │  REST (/api/agents)
        ▼
app/  FastAPI backend
   ├─ routes/agent_api.py       CRUD API for reviewers
   ├─ routes/github_webhook.py  GitHub webhook receiver (signature-verified)
   ├─ controllers/              event dispatch + review orchestration
   ├─ services/
   │    ├─ llm_service.py       provider dispatch (OpenAI / Anthropic)
   │    ├─ github_service.py    fetch PR diffs, post reviews (githubkit)
   │    └─ db_service.py        SQLAlchemy engine/session
   ├─ models/Agent.py           reviewer table
   └─ config.py                 pydantic-settings (reads .env)
```

A reviewer ("agent") has: `name`, `provider` (`openai`|`anthropic`), `model`,
`generation_prompt`, `evaluation_prompt`, and `active`. Reviews run in a
background task so the webhook returns within GitHub's ~10s timeout.

> Single-user by design for now: reviewers are global (no login / accounts).

## Prerequisites

- Python 3.13 + [uv](https://docs.astral.sh/uv/)
- Node 22+ (for the dashboard)
- An OpenAI and/or Anthropic API key
- A GitHub App (for the automated PR reviews — see below)

## 1. Configure

```bash
cp .env.example .env
```

Fill in what you need. The app **boots without any secrets** so you can use the
dashboard immediately; each secret is only required for the feature that uses it:

| Variable | Needed for |
|---|---|
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | generating reviews with that provider |
| `APP_ID`, `PRIVATE_KEY_PATH`, `WEBHOOK_SECRET` | GitHub webhook PR reviews |
| `DATABASE_URL` | override the default SQLite file |
| `CORS_ORIGINS` | dashboard origin(s) allowed to call the API |

## 2. Run the backend

```bash
uv sync
uv run uvicorn app.main:app --reload   # http://localhost:8000  (Swagger at /docs)
```

Tables are created automatically on startup. If you have an older `dev.db` from a
previous version, the missing `provider` column is added automatically — no wipe
needed. (To start clean instead, just delete `dev.db`.)

## 3. Run the dashboard

```bash
cd frontend/agent-dashboard
npm install
npm run dev        # http://localhost:5173
```

The dev server proxies `/api` to `http://localhost:8000`, so no CORS setup is
needed for local development. Create a reviewer, pick a provider/model, write its
prompts, and it appears in the list.

## 4. Set up the GitHub App (for automated reviews)

1. GitHub → Settings → Developer settings → **GitHub Apps → New GitHub App**.
2. **Permissions:** Pull requests → *Read & write*; Contents → *Read-only*.
3. **Subscribe to events:** `Pull request` and `Issue comment`.
4. **Webhook URL:** your backend's public URL + `/webhooks/github`
   (for local testing use a tunnel such as [smee.io](https://smee.io) or ngrok).
5. **Webhook secret:** set one and copy it into `WEBHOOK_SECRET`.
6. Note the **App ID** (`APP_ID`), generate a **private key**, save the `.pem`,
   and point `PRIVATE_KEY_PATH` at it.
7. **Install** the App on a repository.

Now open a PR on that repo (or comment `/review` on an existing PR). Each active
reviewer posts a review with its name as a header. `generate_jwt.py` is a small
helper for manually minting an App JWT if you want to test auth.

## Running with Docker

```bash
cp .env.example .env    # fill in keys
docker compose up --build
```

- Backend → http://localhost:8000
- Dashboard → http://localhost:8080 (nginx serves the build and proxies `/api`)

For Postgres instead of SQLite, set `DATABASE_URL` in `.env` and uncomment the
`db` service in `docker-compose.yml`. To enable webhook reviews in containers,
mount your `.pem` (see the commented volume in `docker-compose.yml`).

## Security notes

- `.env`, `*.pem`, `dev.db`, and `jwt.txt` are gitignored — never commit secrets.
- Webhook payloads are HMAC-verified (`X-Hub-Signature-256`) before processing.
