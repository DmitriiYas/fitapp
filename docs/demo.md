# Demo

How to start the app on a laptop for a demo, and what to show. Written for the final
demonstration on 25 Dec 2026 (KAN-24); the first version was shown to the advisor on 21 Dec.

## Start the app

Needs Docker Desktop. Commands are for PowerShell; on macOS or Linux use `cp` instead of `copy`.

```powershell
cd backend
copy .env.example .env
```

In `backend/.env` change both passwords and `DEMO_ACCOUNT_PASSWORD`, and set
`SESSION_COOKIE_SECURE=false` (the demo runs over plain http, so a secure cookie would never come
back). Then start the database, the API and the frontend, and fill in the demo accounts:

```powershell
docker compose up --build -d
docker compose exec backend python -m app.seed
```

Open <http://localhost:5173> (`FRONTEND_PORT` in `.env`). Run the seed on the day of the demo:
the demo accounts' training days start on the day it runs. Running it again resets both demo
accounts.

Demo accounts: `demo.new@example.com` (nothing logged yet) and `demo.returning@example.com` (six
weeks of made-up workouts, three a week), both with the password in `DEMO_ACCOUNT_PASSWORD`.

## What to show (about 6 minutes)

The story: the user decides only to go to the gym; the app decides the rest.

1. **Sign up live** with a new e-mail. Two fields and the "I am 16 or older" box, no setup
   questions.
2. **Home screen:** "Next: Today 18:00 at Campus Gym". The schedule is already there.
3. **Today's workout:** three exercises with weight, sets and reps, each with a one-line reason
   ("first time, so it starts light"). Nothing to choose.
4. **Log the sets:** one tap per set, then the rest timer counts down ("Skip rest", "+30 s").
   Tap "Too easy" on one set and "Too hard" on another: the next set's weight moves, and
   "Lower weight" is always one tap away.
5. **Summary:** sets, kilograms lifted, XP earned and when the next workout is.
6. **Character:** the stats and level grow with the training volume. Missing a day resets
   nothing.
7. **Body map:** tap a muscle to see its weekly sets and how recovered it is.
8. **Log out, log in as `demo.returning@example.com`:** today's weights are built on six weeks of
   history ("you did all 3 × 12 last time"), and Progress shows the history and the chart of
   each exercise going up.
9. **How we work:** the Jira sprint board, a pull request with its review and checks, and the
   branch named after its Jira issue.

## Temporary in this version

- New accounts get a starter schedule instead of a setup screen (KAN-6 replaces it).
- The summary's XP is 1 XP per 10 kg lifted, worked out in the frontend (KAN-99 moves it to the
  backend).

Both are recorded in `DECISIONS.md`, entry 9. The shortcuts in the demo calculations are listed
as after-demo issues KAN-94 to KAN-102.

## If something goes wrong

- "Cannot reach the server": the backend is not running; check `docker compose ps` in `backend/`.
- Login works but the app returns to the login screen: `SESSION_COOKIE_SECURE` is still `true`.
- No "Open today's workout" button: the seed ran on another day; run it again.
- Keep the screen recording of the whole story as a backup.
