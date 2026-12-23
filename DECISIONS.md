# Decisions

Record each significant decision as: date, decision, why, alternatives considered.

## Tech stack, first draft (KAN-80)

**Status: proposed, not agreed yet.** This is a starting point for the team vote in the Sprint 5
refinement. Change anything the team disagrees with, then mark each entry as agreed.

KAN-15 (server API, sign-up and login, database) only needs entries 2, 3, 4 and 6 to start.
The frontend (entry 5) can be voted on separately without holding up the backend.

The requirements behind these choices are in the Statement of Work (Confluence, space SD,
page "Statement of Work"; the FR and NFR numbers below refer to it): a web app for phone
browsers that works offline in the gym and syncs later (FR-8.3 to FR-8.5, NFR7), runs on Chrome,
Safari and Firefox (NFR8), keeps health data private (NFR13, KVKK and GDPR), runs locally in
Docker during development and later on a small Azure for Students server.

### 1. One web app, one server, one database

- **Date:** 2026-12-03 (proposed)
- **Decision:** the app is a single installable web app (PWA) for phone browsers, talking to a
  single backend over a JSON API under `/api`. One backend codebase, one database. No
  microservices.
- **Why:** this is the shape the Statement of Work already describes. A team of three gets the
  most done with one deployable server, and the course only needs it to serve a pilot.
- **Alternatives:** a native Android/iOS app (only an optimistic goal in the SoW, much more
  work); splitting the backend into several services (no benefit at pilot size, more to run).

### 2. Backend: Python with FastAPI

- **Date:** 2026-12-03 (proposed)
- **Decision:** Python 3.14 and FastAPI for the server.
- **Why:** Python is already set up: the CI on `main` from KAN-21 runs Python 3.14 with pytest
  and ruff, and the health questionnaire in PR #7 (KAN-60) is plain Python. FastAPI checks request data for us, produces API docs at
  `/docs` that the frontend side can read, and is quick to learn.
- **Alternatives:**
  - Django with Django REST Framework: more built in (admin pages, users), but heavier and with
    its own way of doing everything; the admin could help content management later.
  - Node.js (Express or NestJS): one language for the whole app, but the work done so far would
    have to be rewritten.
  - Java with Spring Boot: well known from courses, but far more setup for the same result.

### 3. Database: PostgreSQL, through SQLAlchemy and Alembic

- **Date:** 2026-12-03 (proposed)
- **Decision:** PostgreSQL everywhere: locally in Docker, in CI and on the server. The code talks
  to it through SQLAlchemy 2. Every change to the tables goes through an Alembic migration.
- **Why:** the data is relational (users, exercises, sets, sessions), and offline sync needs
  unique keys so a set sent twice is stored once (FR-8.5). Using the same database in every
  place means a migration that works on a laptop also works on the server. Azure has a managed
  PostgreSQL service (Flexible Server) that the student credit can pay for.
- **Alternatives:**
  - SQLite locally and PostgreSQL on the server: easier first run, but two kinds of SQL, and
    problems show up only after deploying.
  - MongoDB: no fixed schema, but our data has clear relations and we would lose the
    constraints that keep sync safe.
  - MySQL: would work too; no reason to prefer it over PostgreSQL here.

### 4. Sign-up and login: e-mail and password, server-side sessions

- **Date:** 2026-12-03 (proposed)
- **Decision:** users register with e-mail and password (FR-1.1). Passwords are hashed with
  Argon2id. After login the server creates a session row and sends its random token in an
  `HttpOnly`, `Secure`, `SameSite=Lax` cookie. Logout or account deletion removes the session
  row, which ends it at once. Login gives the same answer for an unknown e-mail and a wrong
  password, so nobody can find out which e-mails have an account.
- **Why:** NFR13 asks for a slow hash, and Argon2id is the current recommended one. A cookie the
  page's JavaScript cannot read is safer for health data than a token kept in browser storage.
  Keeping sessions in our own database keeps all personal data on servers we control, as the
  SoW promises, and lets a user be logged out everywhere when they delete their data (FR-9).
- **Alternatives:**
  - JWT access tokens: no database lookup per request, but a token stays valid until it
    expires, so logout and account deletion are not immediate.
  - A login provider (Auth0, Firebase, Azure AD B2C): less code, but user data goes to a third
    party and adds one more account and plan to manage.
  - bcrypt instead of Argon2id: also acceptable if a library problem comes up.

### 5. Frontend: React with TypeScript, built with Vite, as a PWA

- **Date:** 2026-12-03 (proposed; needs the team's vote most of all)
- **Decision:** React with TypeScript, built with Vite. The offline part (service worker, home
  screen install) through the Vite PWA plugin, and sets done offline are kept in the browser's
  IndexedDB until they are sent to the server.
- **Why:** the app has several screens with shared state (today's workout, character and stats,
  muscle-group display, food targets, later the drag-and-drop builder) and has to work without a
  connection. A component framework keeps that manageable for three people. TypeScript catches
  mistakes in the data shared with the API. React is widely used, so help and examples are easy
  to find.
- **Alternatives:**
  - Plain HTML, CSS and JavaScript: no build step and fine for one page, but offline sync and
    many screens get messy without structure.
  - Vue or Svelte: just as suitable. If the team knows one of them better, pick that instead;
    what matters most here is what the team can already write.
  - React Native or Flutter: native apps are only an optimistic goal; the core is a web app.

### 6. Running locally and configuration

- **Date:** 2026-12-03 (proposed)
- **Decision:** Docker Compose starts the backend and PostgreSQL with one command. All settings
  (database URL, secrets, limits) come from environment variables, read in one config module;
  `.env` stays out of git and `.env.example` lists every setting with a placeholder. During
  development the frontend runs on the Vite dev server, which forwards `/api` to the backend, so
  the browser sees one address and the login cookie works without CORS.
- **Why:** the SoW says development runs locally in Docker, and CLAUDE.md forbids hardcoded
  settings. One address for the app and the API avoids cross-site cookie problems on Safari.
- **Alternatives:** installing Python and PostgreSQL by hand on each laptop (works, but setups
  drift apart between teammates); running the frontend in Compose too (possible later, slower
  reloads while developing).

### 7. Tests and tooling

- **Date:** 2026-12-03 (proposed)
- **Decision:** backend: pytest and ruff, as CI already runs them, with integration tests against
  a PostgreSQL service in CI. Frontend: Vitest for unit tests, ESLint for lint. End-to-end:
  Playwright, run on Chromium, Firefox and WebKit (Safari's engine). Everything runs in the
  existing GitHub Actions CI.
- **Why:** NFR8 asks for automated end-to-end tests on Chrome, Safari and Firefox, and NFR2 and
  NFR7 (taps per set, offline sync) are easiest to prove with browser tests. Playwright covers all
  three engines from one test suite.
- **Dependencies:** every library is pinned to an exact version (`==` in Python, exact versions
  in `package.json` with a committed lock file), so all laptops and CI install the same thing.
  A library beyond the ones named here is agreed with the team before it is added. All the
  libraries named here are free, open source under permissive licences (MIT, Apache 2.0 or the
  PostgreSQL licence) and actively maintained.
- **Alternatives:** Cypress (its WebKit support is still experimental); Selenium (slower to write and run).

### 8. Details of sign-up and sessions (KAN-15)

- **Date:** 2026-12-03 (proposed, with entry 4)
- **Decision:** sign-up has an "I am 16 or older" checkbox (FR-1.5) that must be ticked; no
  birth date is collected or stored. The cookie token is 32 random bytes; the `sessions` table
  stores only its SHA-256 hash. E-mails are stored in lower case and are unique. Sign-up does
  not log in; the app calls login next. The API docs live at `/api/docs`, so they are reachable
  through the same `/api` forwarding as the rest of the API.
- **Why:** the checkbox meets FR-1.5 with the least personal data (chosen 2026-12-03 as good
  enough for now); a birth date can be added later if a feature needs the age. A hashed token
  means a leaked database copy cannot be used to log in as anyone. Lower-case e-mails stop
  `Ada@` and `ada@` becoming two accounts.
- **Alternatives:** asking for the birth date and computing the age (the server can check it,
  but it is more personal data to protect); storing the token as is (simpler, but a database
  leak would hand out live sessions). Sign-up answers `409` for a taken e-mail,
  which tells anyone that the address has an account; login does not. Accepted, as a sign-up form
  that hid it would need e-mail confirmation first, which is not in scope yet.

### 9. Temporary stand-ins for the first demo (KAN-24)

- **Date:** 2026-12-21
- **Decision:** until the setup screen (KAN-6) exists, every new account gets a starter schedule
  on sign-up: three days a week at 18:00 at "Campus Gym", the first of them on the day of sign-up
  (UTC), the same schedule the demo accounts get. Until the character stats exist (KAN-58), the
  workout summary shows XP as 1 XP per 10 kg lifted, worked out in the frontend from the
  summary's total and not stored.
- **Why:** the end-of-semester demo shows sign-up, then a ready workout, then XP. Without a
  schedule a new account sees "No training days set yet" and cannot open a workout; without XP
  the game side of the app is not visible at all.
- **Alternatives:** demo only with the seeded accounts (no live sign-up); build KAN-6 and KAN-58
  now (too big for the time left in Sprint 6). Both stand-ins are removed by those issues.

### 10. How the character stats are worked out (KAN-58)

- **Date:** 2026-12-22
- **Decision:** the stats are worked out from the log on every read and never stored. XP is
  1 per 10 kg moved, the rate the summary already shows. Levels follow a square curve: the
  character's level n starts at 100 × (n − 1)² XP, a muscle group's level n at 5 × (n − 1)² sets
  (secondary muscles count half, as in weekly volume). Strength per exercise is the best
  estimated one-rep max (Epley: weight × (1 + reps / 30)). Fatigue per muscle group is
  100 minus its recovery percent from KAN-44.
- **Why:** a square curve makes early levels come quickly and later ones slower, so a new user
  sees progress in the first week. Working the stats out on read means they change with every
  logged set and need no migration; the log is small enough per user.
- **Alternatives:** store the stats and update them per set (needs a migration and can drift from
  the log); a linear curve (levels come too fast after a few months). The numbers are tunable
  constants in `app/planner/character.py`.

### Still open, for later issues

These do not block KAN-15 and are better decided when their feature starts:

- Which language model API the assistant uses (HF7). It must have a free or low-cost plan whose
  terms forbid training on our requests (SoW section 6).
- How health data is encrypted at rest (NFR13): the managed database's disk encryption alone, or
  also encrypting the health columns in the app.
- Which Azure for Students service hosts the app (App Service with containers or a small VM),
  and how HTTPS is set up.
- The library for browser push reminders (HF8).
