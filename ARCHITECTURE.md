# Architecture

First outline, filled in as the code grows. The why behind each choice is in
[DECISIONS.md](DECISIONS.md).

## Parts

```
phone browser ──HTTP(S)──▶ backend (FastAPI)
                            ├── api/         routes: request in, response out, no rules
                            ├── planner/     deterministic workout rules, no web or database code
                            ├── set_logs.py  repository: the only code that queries set_logs
                            └── db.py, models.py
                                             └── SQLite locally, PostgreSQL deployed
```

- **Frontend** (`frontend/`): static HTML, CSS and JavaScript, served by the backend at `/`.
  It talks to the backend only through `/api/...`.
- **API** (`backend/app/api/`): one module per resource. Routes validate input, call the planner
  or a repository, and shape the response.
- **Planner** (`backend/app/planner/`): pure functions from the exercise catalogue and the user's
  log to the next workout. It imports nothing from the web framework or the database, so every
  rule is unit tested on its own. The catalogue is a data file, `planner/data/exercises.json`.
- **Repositories** (`backend/app/set_logs.py`): all queries for a table live in one module.
- **Database** (`backend/app/db.py`, `backend/app/models.py`): engine, sessions and table models.
  Tables change only through Alembic migrations in `backend/migrations/versions/`.

## Configuration

All settings come from environment variables, read only in `backend/app/config.py`. The list is
in `backend/.env.example`.

## Tests

- `backend/tests/unit/`: planner rules, no database or network.
- `backend/tests/integration/`: the API against a temporary SQLite database migrated by Alembic.
