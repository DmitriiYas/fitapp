# Architecture

First outline, based on the proposed stack in [DECISIONS.md](DECISIONS.md) (KAN-80). It changes
with the team vote and grows as the code arrives.

## Parts

```
phone browser (PWA)  ──HTTPS, /api──▶  backend (FastAPI)  ──▶  PostgreSQL
  service worker                         │
  IndexedDB (offline sets)               └──▶ language model API (assistant only, later)
```

- **Frontend** (`frontend/`): React and TypeScript, built with Vite. It talks to the server only
  through `/api`. Sets recorded offline wait in IndexedDB and are sent when the connection
  returns.
- **Backend** (`backend/`): the JSON API, sign-up and login, and the rules that prepare each
  workout. The rules (planner, health questionnaire) are kept as plain Python with no web or
  database code, so they can be tested on their own.
- **Screening** (`backend/app/screening/`): the health questionnaire asked once at sign-up
  (questions in `data/health_questions.json`). A "yes" flags the user: conservative weights,
  advice to see a doctor and no supplement advice. It has no web or database code.
- **Database**: PostgreSQL. Tables change only through Alembic migrations.
- **Language model**: an outside service used only to answer questions. It never changes the plan
  and receives no name, e-mail or other identifier (NFR12).

## Running

Locally, Docker Compose starts the backend and PostgreSQL; the frontend runs on the Vite dev
server, which forwards `/api` to the backend. All settings come from environment variables,
listed in `.env.example`. Hosting on Azure for Students comes later.
