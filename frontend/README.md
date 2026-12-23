# Frontend

React + TypeScript app built with Vite (DECISIONS.md, entry 5). It has the sign-up and login
screens (KAN-88), and a home screen that shows when and where the next workout is and opens
today's workout on a training day (KAN-38). The installable PWA and offline use
come in later issues.

## Run with Docker

`docker compose up --build` in `backend/` also builds this app and serves it on
<http://localhost:5173> (see `backend/README.md`). nginx (`nginx.conf`) forwards `/api/*` to the
backend there, as the dev server does below.

## Run locally

Start the backend first (see `backend/README.md`), then:

```bash
cd frontend
cp .env.example .env   # set BACKEND_URL to the backend address
npm ci
npm run dev            # opens on http://localhost:5173 by default
```

The dev server forwards every `/api/*` request to `BACKEND_URL`, so the browser sees one address
and the session cookie works without CORS (DECISIONS.md, entry 6).

Safari does not send `Secure` cookies back over plain `http://localhost`. To test in Safari,
set `SESSION_COOKIE_SECURE=false` in `backend/.env`.

## Settings

| Variable | Meaning |
|---|---|
| `BACKEND_URL` | Backend address the dev server forwards `/api` to. Required for `npm run dev`. |
| `FRONTEND_PORT` | Port of the dev server. |

## Checks

```bash
npm run lint
npm run typecheck
npm test
npm run build
```

## Layout

| Path | Purpose |
|---|---|
| `src/api.ts` | Calls to the backend auth endpoints in `docs/api.md` |
| `src/errorMessages.ts` | Turns API errors (401, 409, 422, no connection) into text for the user |
| `src/schedule.ts` | Works out the next training day from the schedule and the browser's clock |
| `src/setFeedback.ts` | Rules of the per-set buttons: lower the weight, what one tap records |
| `src/muscles.ts` | Names of the 13 muscle groups and how the body map colours weekly volume and shows recovery |
| `src/components/BodyMap.tsx` | Front and back body outline, one tappable shape per muscle group (KAN-10) |
| `src/progress.ts` | Workout history and per-exercise progress: top weight and estimated one-rep max per workout (KAN-11) |
| `src/components/ProgressChart.tsx` | Line chart of one exercise's progress, drawn as plain SVG |
| `src/character.ts` | How the character screen shows levels, XP, titles and fatigue (KAN-29) |
| `src/components/Avatar.tsx` | The character's figure; it fills out with muscle levels and changes outfit with each title |
| `src/summary.ts` | How the summary after the last set lists sets and totals |
| `src/restTimer.ts` | Rest between sets: length, "+30 s", seconds left |
| `src/components/RestTimer.tsx` | Rest countdown ring between sets, with "Skip rest" and "+30 s" |
| `src/components/SetControls.tsx` | One set in workout mode: Done, Too easy, Too hard, Lower weight |
| `src/screens/` | Sign-up, login, home (next workout: when and where), today's workout, the summary after the last set, this week's muscles on a body map, the character with its levels and strength, and past workouts with progress charts |
| `src/App.tsx` | Picks the screen: logged-in screen if the session cookie is valid, login otherwise |
