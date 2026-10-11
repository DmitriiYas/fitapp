# Backend

REST API, planner and database access. The frontend in `../frontend` is served at `/`.

## Run locally

Needs Python 3.12 or newer. From this folder:

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/alembic upgrade head
.venv/Scripts/uvicorn --factory app.main:create_app --reload
```

On macOS or Linux use `.venv/bin/` instead of `.venv/Scripts/`. Then open
http://127.0.0.1:8000. The database is a SQLite file, `fitapp.db`, created by the migration step.
Settings are listed in `.env.example`.

## Test and lint

```bash
.venv/Scripts/python -m pytest
.venv/Scripts/ruff check .
```

## Change the database

Edit `app/models.py`, then add a migration in `migrations/versions/` and apply it with
`alembic upgrade head`. Never change tables by hand.
