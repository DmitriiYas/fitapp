# Frontend

React + TypeScript app built with Vite (DECISIONS.md, entry 5). For now it has the sign-up and
login screens and a logged-in screen with logout (KAN-88). The installable PWA and offline use
come in later issues.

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
npm run build
```

## Layout

| Path | Purpose |
|---|---|
| `src/api.ts` | Calls to the backend auth endpoints in `docs/api.md` |
| `src/errorMessages.ts` | Turns API errors (401, 409, 422, no connection) into text for the user |
| `src/screens/` | Sign-up, login and logged-in screens |
| `src/App.tsx` | Picks the screen: logged-in screen if the session cookie is valid, login otherwise |
