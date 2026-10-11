# Decisions

Record each significant decision as: date, decision, why, alternatives considered.

## 2026-10-11 · Run locally first, deploy to Azure for Students later

- **Decision:** the first version runs on each developer's machine. Before the pilot it is
  deployed to Azure for Students.
- **Why:** the course gives no hosting guidance. Azure for Students is free for students, needs no
  credit card and cannot bill beyond its credit. The pilot needs a public HTTPS address only once
  participants join.
- **Alternatives:** Heroku through the GitHub Student Developer Pack (needs a card); Render with
  Neon (free, but slow cold starts); DigitalOcean (student credit reportedly withdrawn).
  Details in [docs/hosting.md](docs/hosting.md).

## 2026-10-11 · Python and FastAPI backend, plain JavaScript frontend

- **Decision:** the backend is Python 3.12+ with FastAPI and SQLAlchemy. The frontend is plain
  HTML, CSS and JavaScript served by the backend, with no build step. The database is SQLite on a
  developer machine and PostgreSQL once deployed, chosen by `DATABASE_URL`.
- **Why:** the planner is the core of the project and needs many small unit tests, which Python
  makes cheap. A frontend without a build step keeps setup to one `pip install`. SQLite needs no
  database server locally, and SQLAlchemy lets the same code run on PostgreSQL.
- **Alternatives:** a JavaScript framework with a build step (more setup for a small UI); a
  Node.js backend (fine, but splits the planner tests from the API tests across languages).
  The team can revisit this in Refinement.
