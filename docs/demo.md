# Demo

How to start the app on a laptop for a demo, and what to show. First version, for the advisor
meeting on 21 Dec 2026 (KAN-24); it grows into the final demonstration.

## Start the app

Needs Docker Desktop and Node.js 22. Commands are for PowerShell; on macOS or Linux use `cp`
instead of `copy`.

1. Backend and database:

   ```powershell
   cd backend
   copy .env.example .env
   ```

   In `backend/.env` change both passwords, and set `SESSION_COOKIE_SECURE=false` (the demo runs
   over plain http, so a secure cookie would never come back). Then:

   ```powershell
   docker compose up --build -d
   docker compose exec backend python -m app.seed
   ```

   Run the seed on the day of the demo: the demo accounts' training days start on the day it
   runs. Running it again resets both demo accounts.

2. Frontend, in a second window:

   ```powershell
   cd frontend
   copy .env.example .env
   npm ci
   npm run dev -- --host
   ```

   Open <http://localhost:5173>. `--host` also lets a phone on the same Wi-Fi open the app at
   the laptop's address, shown as "Network" in the output (allow Node.js through the Windows
   firewall if asked).

Demo accounts: `demo.new@example.com` (nothing logged yet) and `demo.returning@example.com` (six
weeks of made-up workouts, three a week), both with the password in `DEMO_ACCOUNT_PASSWORD`.

## What to show (about 5 minutes)

The story: the user decides only to go to the gym; the app decides the rest.

1. **Sign up live** with a new e-mail. Two fields and one checkbox, no setup questions.
2. **Home screen:** "Next: Today 18:00 at Campus Gym". The schedule is already there.
3. **Today's workout:** three exercises with weight, sets and reps, each with a one-line reason
   ("40 kg: first time, so it starts light"). Nothing to choose.
4. **Log out, log in as `demo.returning@example.com`** and open today's workout: every weight is
   built on six weeks of history ("100 kg: you did all 3 × 12 last time"). The plan follows the user's own log.
5. **Log sets and finish** (once one-tap workout mode, KAN-8, is merged): one tap per set,
   "too easy" or "too hard" moves the next set's weight, and the summary shows the XP earned
   and when the next workout is.
6. **How we work:** the Jira sprint board, a pull request with its review and checks, and the
   branch named after its Jira issue.

## Temporary in this version

- New accounts get a starter schedule instead of a setup screen (KAN-6 replaces it).
- XP is 1 XP per 10 kg lifted, shown in the summary only (KAN-58 replaces it).

Both are recorded in `DECISIONS.md`, entry 9.

## If something goes wrong

- "Cannot reach the server": the backend is not running; check `docker compose ps` in `backend/`.
- Login works but the app returns to the login screen: `SESSION_COOKIE_SECURE` is still `true`.
- No "Open today's workout" button: the seed ran on another day; run it again.
- Keep a screen recording of the whole story as a backup.
