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
| `POST /api/auth/register` | no | `RegisterRequest` | `201` `UserResponse`; the account gets the starter schedule (DECISIONS.md, entry 9) | `409` e-mail taken, `422` invalid or age not confirmed |
| `POST /api/auth/login` | no | `LoginRequest` | `204`, sets the cookie | `401` wrong e-mail or password, `422` invalid |
| `POST /api/auth/logout` | no | none | `204`, clears the cookie | none |
| `GET /api/users/me` | yes | none | `200` `UserResponse` | `401` |
| `PATCH /api/users/me` | yes | `UpdateMeRequest` | `200` `UserResponse` | `401`, `409` e-mail taken, `422` invalid |
| `GET /api/users/me/training-days` | yes | none | `200` `TrainingDayResponse[]`, Monday first; `[]` when no schedule is set | `401` |
| `GET /api/users/me/muscles` | yes | none | `200` `MuscleStatusResponse[]`: all 13 muscle groups with weighted sets of the last 7 days, the weekly target and recovery (planner spec rules 7 and 8) | `401` |
| `GET /api/users/me/character` | yes | none | `200` `CharacterResponse`: XP and level, a level and fatigue per muscle group, best estimated one-rep max per exercise | `401` |
| `GET /api/workouts/next` | yes | none | `200` `WorkoutResponse` | `401`, `404` nothing planned |
| `POST /api/workouts/next` | yes | none | `201` `WorkoutResponse` planned now, or `200` the one already planned | `401` |
| `POST /api/workouts/next/sets` | yes | `RecordSetRequest` | `201` `LoggedSetResponse` | `401`, `404` nothing planned or exercise not in it, `422` invalid |
| `POST /api/workouts/next/finish` | yes | none | `200` `WorkoutSummaryResponse` | `401`, `404` nothing planned |
| `GET /api/workouts/history` | yes | none | `200` list of `WorkoutResponse`: the latest finished workouts (`HISTORY_LIMIT`, default 50), newest first | `401` |

Routes about a user always act on the logged-in user and never take a user id, so there is no
way to ask for someone else's data.

## Shapes

```text
RegisterRequest  { email: string (e-mail), password: string (8-128 chars), confirms_age_16_or_older: true }
LoginRequest     { email: string (e-mail), password: string }
UpdateMeRequest  { email: string (e-mail) }
UserResponse     { id: integer, email: string, created_at: ISO 8601 date-time }
ErrorResponse    { detail: string }

TrainingDayResponse     { weekday: integer (1 = Monday ... 7 = Sunday),
                          start_time: "HH:MM:SS" (local time at the gym), gym: string }
RecordSetRequest        { client_id: UUID, planned_exercise_id: integer,
                          weight_kg: number (0-9999.99, 2 decimals), reps: integer (0-100),
                          rating?: "too_easy" | "too_hard" }
LoggedSetResponse       { id: integer, client_id: UUID, planned_exercise_id: integer | null,
                          exercise_id: string, weight_kg: number, reps: integer,
                          rating: "too_easy" | "too_hard" | null, performed_at: date-time }
PlannedExerciseResponse { id: integer, position: integer, exercise_id: string,
                          exercise_name: string, sets: integer, target_reps: integer,
                          weight_kg: number, weight_step_kg: number, explanation: string,
                          logged_sets: LoggedSetResponse[] }
WorkoutResponse         { id: integer, planned_for: date-time, status: "planned" | "done" | "missed",
                          started_at: date-time | null, finished_at: date-time | null,
                          exercises: PlannedExerciseResponse[] }
DoneSetResponse         { exercise_id: string, exercise_name: string, weight_kg: number,
                          reps: integer }
WorkoutSummaryResponse  { workout_id: integer, started_at: date-time | null,
                          finished_at: date-time, sets: DoneSetResponse[], set_count: integer,
                          total_kg: number }
```

Workout times are given in UTC.

`confirms_age_16_or_older` is the "I am 16 or older" checkbox (FR-1.5); anything other than
`true` is refused. No birth date is collected.

E-mails are compared ignoring upper and lower case and stored in lower case. Validation errors
(`422` from FastAPI itself) have `detail` as a list describing each wrong field.

## Workouts

The **next workout** is the logged-in user's earliest workout with status `planned`. The routes
take no workout id: the session decides whose workout it is, so no request can reach another
user's workout.

1. `POST /api/workouts/next` plans the next workout when none is planned: the full-body session
   of `planner/data/demo_workout.json` (leg press, chest press, lat pulldown, 3 × 12). Each weight
   comes from the user's sets: the catalogue start weight the first time, one step up when every
   planned set of the last session reached the target reps, otherwise the same weight.
2. `GET /api/workouts/next` shows it, with the sets already done under each exercise.
3. `POST /api/workouts/next/sets` stores one done set. `planned_exercise_id` must be an exercise
   of the next workout. The browser makes `client_id` (`crypto.randomUUID()`), one per set:
   sending the same `client_id` again (a double tap, a retry after a lost connection) stores
   nothing and returns the set already stored. The first set sets the workout's `started_at`.
   `rating` says how the set felt: `too_easy` or `too_hard`; leave it out for a set done as
   planned. `weight_step_kg` of each planned exercise is what "lower weight" takes off.
4. `POST /api/workouts/next/finish` marks it `done` and returns every set and the total weight
   lifted (weight × reps, summed). After that nothing is planned until step 1 runs again.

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
