# VibeChat development and Phase 1 validation

Status: local workflow implemented; public deployment and live Provider validation remain unverified.

## Runtime shape

- Browser/Next.js: `frontend/`, port 3000.
- Single FastAPI process: `backend/`, port 8000.
- SQLite runtime authority: `VIBECHAT_DATABASE_PATH`; the application clears stale probe runtime rows on startup.
- Provider, Base URL, API Key and Model are entered in UI-001 and kept in browser `sessionStorage`; they are not deployment environment variables. The backend validates the URL and uses all four values only for the current request.

Do not run multiple backend workers or replicas. Active WebSocket handles live in the single FastAPI process, while SQLite owns the temporary probe rows.

## Local development

Prerequisites: Node.js 22 or newer, npm, Python 3.12, and `uv`.

Backend:

```powershell
cd backend
uv sync
$env:VIBECHAT_ALLOWED_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Frontend, in another terminal:

```powershell
cd frontend
npm ci
$env:NEXT_PUBLIC_API_BASE_URL = "http://127.0.0.1:8000"
npm run dev -- --hostname 127.0.0.1 --port 3000
```

`NEXT_PUBLIC_API_BASE_URL` is embedded into the browser bundle at build time. Set it to the public HTTPS API address before a production frontend build.

## Local validation

```powershell
cd backend
uv run pytest
uv run python scripts/probe_realtime.py
```

The live WSS probe expects the backend to be running. Override its target with `VIBECHAT_PROBE_WS_URL` and `VIBECHAT_PROBE_ORIGIN`.

```powershell
cd frontend
npm test
npm run typecheck
npm run lint
npm run build
npm audit --audit-level=moderate
```

## Container candidate

`compose.yaml` preserves the confirmed architecture: one backend worker, one SQLite volume and one frontend container.

```powershell
docker compose up --build
```

The container configuration remains an unverified candidate. Docker Desktop is installed, but its WSL/Virtual Machine Platform prerequisites require a normal Windows restart, and the user has explicitly deferred Docker. All current acceptance evidence therefore comes from local Node.js and Python processes; do not treat the container files as tested evidence.

For a public target:

- terminate HTTPS/WSS at the platform edge;
- set `VIBECHAT_ALLOWED_ORIGINS` to the exact public frontend origin;
- build the frontend with the exact public HTTPS API URL;
- mount a writable, backend-only path at `/data`;
- keep exactly one FastAPI worker and one backend replica;
- disable request-body capture at the platform/proxy layer;
- run the two-client WSS, refresh disconnect, 10-minute stability and restart-cleanup probes.

## Still required for GOAL-P1-001

- User-authorized live OpenAI and Anthropic success checks with temporary test Keys.
- Selected and authorized public platform evidence.
- 1440px screenshots for empty, testing, failure and real success states.
- Clean-context independent review and a new completion gate.
