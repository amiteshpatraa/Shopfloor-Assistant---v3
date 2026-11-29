# Shopfloor Assistant

A chat assistant for a demo manufacturing plant. It answers from a linked plant database and from PDF documents, shows the sections it used, and shows how its agents reached the answer. All plant data is dummy data.

## Folders

```
frontend/   React app (Vite, TypeScript, Tailwind)
backend/    FastAPI, LangGraph, SQLite, model fallback
  app/        agents, services, database, HTTP API
  prompts/    one editable prompt file per agent
  documents/  PDF documents the assistant cites
docs/       original product brief
```

## Run

First-time setup is in [backend/README.md](backend/README.md). Then use two terminals, both starting in the project root.

Terminal 1, backend:

```bash
cd backend && .venv/bin/uvicorn app.main:app --port 8000
```

Terminal 2, frontend (run `npm install` in `frontend/` once if `node_modules` is missing):

```bash
cd frontend && npm run dev
```

Open <http://localhost:5173>.
