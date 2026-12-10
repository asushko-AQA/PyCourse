# Grok Build Apps hosting (additive)

This document describes deploying PyCourse on **Grok Build Apps** (`*.grok.me`)
using [Vercel Services](https://vercel.com/docs/services). It does **not**
replace [DEPLOY.md](DEPLOY.md) or the Railway/Docker path.

## Stack on Grok

| Piece | Role |
|-------|------|
| `frontend/` | Next.js (lesson SSR from repo `course-*` markdown) |
| `backend/` | FastAPI (auth, progress, lesson metadata sync) |
| Postgres | Auto-provisioned when the app is published (replaces SQLite on this host) |
| `vercel.json` | Routes `/health`, `/auth/*`, `/progress/*` to Python; everything else to Next.js |

Railway continues to use `docker-compose.yml`, per-service Dockerfiles, and
SQLite on `/data`. None of that is removed or changed.

## Owner checklist (preview → publish)

1. Merge this PR (or deploy the branch) after review.
2. In the cloud agent chat, use the **preview / publish tray** (suggested slug: `pycourse`).
3. Confirm **Postgres** is attached (Grok provisions `DATABASE_URL` automatically).
4. Optional secrets (only if you need them for the trial):
   - SMTP variables if you want real verification email (default `EMAIL_BACKEND=console` logs links).
   - No Railway or GitHub tokens are required for the trial.

### Recommended app environment variables

Grok can infer several values from hosting; set these if auth or CORS misbehaves:

| Variable | Example | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | *(auto)* | Postgres from Grok |
| `SESSION_COOKIE_SECURE` | `true` | HTTPS cookies (often set when `VERCEL=1`) |
| `FRONTEND_ORIGIN` | `https://pycourse.grok.me` | CORS + verify-email links |
| `VERIFY_URL_TEMPLATE` | `https://pycourse.grok.me/en/auth/verify?token={token}` | Registration emails |

The frontend build uses `NEXT_PUBLIC_BACKEND_URL=""` (same-origin API) so session
cookies work without a separate backend subdomain.

## Stage vs production

Railway uses branches `stage` and `main` for two environments. Grok Apps uses
**one app URL per publish**; you can run a second app (e.g. `pycourse-stage`)
from the `stage` branch or duplicate the app in the Apps dashboard. There is no
branch-linked auto-deploy unless you configure it in Grok; republish after merges.

## What may differ from Railway

| Topic | Railway | Grok Apps |
|-------|---------|-----------|
| Database | SQLite volume | Managed Postgres |
| Processes | Long-running Uvicorn | Serverless Python (cold starts) |
| Lesson bodies | Baked in Docker image | Repo root on build (same git layout) |
| Homework executor | Not wired yet | Same — no in-process code run |
| Telegram `bot/` | Separate service | Not deployed in this app |

## Local verification of `vercel.json`

From repo root with Vercel CLI linked to a personal project (optional):

```bash
npx vercel@latest deploy --prebuilt
```

For day-to-day development, keep using `docker compose up --build` from [DEPLOY.md](DEPLOY.md).