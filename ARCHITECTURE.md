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
  Inside the backend, requests pass through layers that depend inward only: routes
  (`app/api/`) → use cases (`app/accounts.py`, `app/workouts.py`) → repositories (`app/repositories.py`, the only
  place with queries) → tables (`app/models.py`). See [backend/README.md](backend/README.md).
- **Planner** (`backend/app/planner/`): the exercise catalogue (`data/exercises.json`), with each
  exercise's primary and secondary muscles from 13 groups and its equivalents for substitution.
  Loading it refuses unknown muscle groups and equivalents that share no primary muscle. The
  next workout (`workout.py`) is a fixed full-body template (`data/demo_workout.json`) whose
  weights follow the user's log: catalogue start weight the first time, one step up after all
  planned sets reached the target reps and none felt too hard. During a session, "too easy" or
  "too hard" moves the next set one step up or down. It has no web or database code.
- **Screening** (`backend/app/screening/`): the health questionnaire asked once at sign-up
  (questions in `data/health_questions.json`). A "yes" flags the user: conservative weights,
  advice to see a doctor and no supplement advice. It has no web or database code.
- **Database**: PostgreSQL. Tables change only through Alembic migrations. The planned schema
  is the [ER diagram](docs/er-diagram.md).
- **Language model**: an outside service used only to answer questions. It never changes the plan
  and receives no name, e-mail or other identifier (NFR12).

## Running

Locally, Docker Compose (`backend/docker-compose.yml`) starts the backend and PostgreSQL; the
frontend runs on the Vite dev server, which forwards `/api` to the backend. All settings come
from environment variables, listed in `backend/.env.example`. Hosting on Azure for Students comes later.
