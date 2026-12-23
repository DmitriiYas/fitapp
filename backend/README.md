# Backend

FastAPI server with PostgreSQL. What the API offers: [docs/api.md](../docs/api.md), or
`/api/docs` while it runs. Why this stack: [DECISIONS.md](../DECISIONS.md).

## Layout

| Path | Contents |
|---|---|
| `app/config.py` | All settings, read from environment variables or `.env` |
| `app/models.py` | Database tables (SQLAlchemy) |
| `app/repositories.py` | All queries on those tables |
| `app/accounts.py` | Account use cases: register, log in, log out, change e-mail |
| `app/workouts.py` | Workout use cases: prepare the next workout, record a set, finish it |
| `app/schedule.py` | Schedule use cases: read and set the user's training days, times and gym |
| `app/seed.py` | Creates the demo accounts (`python -m app.seed`) |
| `app/security.py` | Password hashing and session tokens |
| `app/schemas.py` | Request and response bodies |
| `app/api/` | Routes and the logged-in-user dependency |
| `app/planner/` | Exercise catalogue (`data/exercises.json`) and the next-workout rules (`workout.py`, template in `data/demo_workout.json`), weekly volume and recovery per muscle group (`volume.py`), character stats: XP, levels, strength, fatigue (`character.py`); no web or database code |
| `migrations/` | Alembic migrations, the only way the schema changes |
| `tests/unit/` | Tests without a database |
| `tests/integration/` | Tests through the HTTP API against PostgreSQL |

## Run with Docker

```bash
cd backend
cp .env.example .env        # then change the password
docker compose up --build
```

This starts the database, the API and the frontend. The app is on <http://localhost:5173>, the
API on <http://localhost:8000/api/docs>. The backend container applies migrations on start. For local http testing set `SESSION_COOKIE_SECURE=false` in `.env`.

## Run without Docker

Needs Python 3.14 and a PostgreSQL server; `DATABASE_URL` in `.env` must point at it.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## Demo accounts

Set `DEMO_ACCOUNT_PASSWORD` in `.env` (at least 8 characters), then, with Compose running:

```bash
docker compose exec backend python -m app.seed
```

Without Docker, run `python -m app.seed` from `backend/`. It creates
`demo.new@example.com` (nothing logged yet) and `demo.returning@example.com` (six weeks of
made-up workouts, three a week), both with that password. Both get the starter schedule that every new account
gets (DECISIONS.md, entry 9): 18:00 at "Campus Gym" on the day the script runs (in UTC) and two
and four days later, so the home screen offers today's workout. Running it again deletes and recreates only these two
accounts, so every demo starts from the same state.

## Tests and lint

```bash
ruff check .
pytest
```

Integration tests run only when `TEST_DATABASE_URL` points at a database meant for tests: they
**drop every table in it** before running. With the Compose database running:

```bash
docker compose exec db createdb -U fitapp fitapp_test     # once
export TEST_DATABASE_URL=postgresql+psycopg://fitapp:<password>@localhost:5432/fitapp_test
pytest
```

Without it they are skipped locally; in CI they always run (CI provides PostgreSQL).

## Edit the exercise catalogue

The catalogue is data, not code: `app/planner/data/exercises.json`. Add or change an entry there;
no code change is needed. Each entry has:

- `id`, `name`, `equipment`
- `primary_muscles` (at least one) and `secondary_muscles`, chosen from the 13 groups in
  `MuscleGroup` in `app/planner/catalogue.py`
- `start_weight_kg` and `weight_step_kg`
- `equivalents`: ids of exercises that can replace it, at least one, sharing a primary muscle

Run the tests after an edit. Reading the file refuses a missing or unknown field, an unknown
muscle group, a weight step that is not positive, an exercise listed as its own equivalent and an
equivalent that shares no primary muscle; the error names the exercise. The tests also fail if one
of the 13 groups has no exercise that trains it as a primary muscle.

## Changing the schema

Edit `app/models.py`, then generate and review a migration:

```bash
alembic revision --autogenerate -m "what changed"
```

A test fails when the models and the migrations disagree.
