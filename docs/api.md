# Backend API

The server's JSON API, all under `/api`. The live, always-current version with every field and
a "Try it out" button is at `/api/docs` while the backend runs (machine-readable:
`/api/openapi.json`). This page is the short overview.

## Authentication

`POST /api/auth/login` sets a cookie (name `session` by default) holding a random token. It is
`HttpOnly` (page JavaScript cannot read it), `Secure` and `SameSite=Lax`, and lasts 14 days by
default. The browser sends it with every request; no `Authorization` header is used. The server
stores only a SHA-256 hash of the token in the `sessions` table, and logout deletes that row,
which ends the session at once.

Passwords are stored as Argon2id hashes, never in plain text.

## Endpoints

| Method and path | Needs login | Request body | Success | Errors |
|---|---|---|---|---|
| `POST /api/auth/register` | no | `RegisterRequest` | `201` `UserResponse` | `409` e-mail taken, `422` invalid or age not confirmed |
| `POST /api/auth/login` | no | `LoginRequest` | `204`, sets the cookie | `401` wrong e-mail or password, `422` invalid |
| `POST /api/auth/logout` | no | none | `204`, clears the cookie | none |
| `GET /api/users/me` | yes | none | `200` `UserResponse` | `401` |
| `PATCH /api/users/me` | yes | `UpdateMeRequest` | `200` `UserResponse` | `401`, `409` e-mail taken, `422` invalid |

Routes about a user always act on the logged-in user and never take a user id, so there is no
way to ask for someone else's data.

## Shapes

```text
RegisterRequest  { email: string (e-mail), password: string (8-128 chars), confirms_age_16_or_older: true }
LoginRequest     { email: string (e-mail), password: string }
UpdateMeRequest  { email: string (e-mail) }
UserResponse     { id: integer, email: string, created_at: ISO 8601 date-time }
ErrorResponse    { detail: string }
```

`confirms_age_16_or_older` is the "I am 16 or older" checkbox (FR-1.5); anything other than
`true` is refused. No birth date is collected.

E-mails are compared ignoring upper and lower case and stored in lower case. Validation errors
(`422` from FastAPI itself) have `detail` as a list describing each wrong field.

## Example

```bash
curl -i -c cookies.txt -X POST http://localhost:8000/api/auth/register \
  -H 'content-type: application/json' \
  -d '{"email": "ada@example.com", "password": "a long passphrase", "confirms_age_16_or_older": true}'
curl -i -c cookies.txt -X POST http://localhost:8000/api/auth/login \
  -H 'content-type: application/json' \
  -d '{"email": "ada@example.com", "password": "a long passphrase"}'
curl -b cookies.txt http://localhost:8000/api/users/me
```

Some clients (Safari, some curl versions) do not send a `Secure` cookie back over plain
`http://localhost`; set `SESSION_COOKIE_SECURE=false` in `backend/.env` for local tests like this.
