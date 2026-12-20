# ER diagram

The database schema for the core scope of the Statement of Work (Confluence, space SD), drawn for
[KAN-81](https://fitappproject.atlassian.net/browse/KAN-81). Build issues add tables by following
it; a change to the plan is made here first, in the same pull request as its migration.

`users` and `sessions` (migration `0001`, KAN-15), `workouts`, `planned_exercises` and
`logged_sets` (migration `0002`, KAN-89) and `training_days` (migration `0003`, KAN-38) exist and
are drawn as built. Every other table is
planned and has no migration yet.

As built in `0002`, until the `exercises` table exists (open point 1 below): `exercise_id` and
`replaced_exercise_id` are catalogue ids checked by the application, not foreign keys.
`logged_sets.planned_exercise_id` is `ON DELETE SET NULL`, so a set stays in the history if its
planned exercise goes away. `workouts.status` is limited to its three values by a check
constraint; `logged_sets.rating` is not limited yet, because the "too easy" and "too hard"
spelling is still to be agreed with the planner (KAN-45 uses `too_easy` and `too_hard`).

```mermaid
erDiagram
    users ||--o{ sessions : "logs in with"
    users ||--|| profiles : has
    users ||--o{ training_days : "trains on"
    users ||--o{ unavailable_equipment : "cannot use"
    users ||--o{ health_answers : answers
    users ||--o{ consents : gives
    users ||--o{ body_weights : records
    users ||--o{ food_targets : "is given"
    users ||--o{ workouts : "is planned"
    users ||--o{ logged_sets : logs
    users ||--o{ decisions : "is asked"

    exercises ||--|{ exercise_muscles : trains
    exercises ||--|{ exercise_equivalents : "can be replaced by"
    exercises ||--o{ exercise_equivalents : "replaces"

    workouts ||--|{ planned_exercises : contains
    exercises ||--o{ planned_exercises : "is planned as"
    planned_exercises ||--o{ logged_sets : "is done as"
    exercises ||--o{ logged_sets : "is logged as"
    workouts |o--o{ decisions : "happens during"

    users {
        bigint id PK
        varchar(320) email UK "stored lower-case"
        varchar(255) password_hash "Argon2id"
        timestamptz created_at
    }
    sessions {
        bigint id PK
        bigint user_id FK "ON DELETE CASCADE, indexed"
        varchar(64) token_hash UK "SHA-256 of the cookie token"
        timestamptz created_at
        timestamptz expires_at
    }
    profiles {
        bigint user_id PK, FK
        text goal
        text experience_level
        smallint session_length_min
        smallint age_years "for the calorie target"
        smallint height_cm
        text sex
        timestamptz updated_at
    }
    training_days {
        bigint user_id PK, FK
        smallint weekday PK "1 = Monday"
        time start_time "local time at the gym"
        text gym
    }
    unavailable_equipment {
        bigint user_id PK, FK
        text equipment PK "catalogue equipment name"
    }
    health_answers {
        bigint user_id PK, FK
        text question_id PK "id in health_questions.json"
        boolean answer "true = risk"
        timestamptz answered_at
    }
    consents {
        bigint id PK
        bigint user_id FK
        text purpose "e.g. health-data"
        text notice_version
        timestamptz given_at
        timestamptz withdrawn_at "null while in force"
    }
    body_weights {
        bigint user_id PK, FK
        date measured_on PK
        numeric weight_kg
    }
    food_targets {
        bigint user_id PK, FK
        date valid_from PK
        integer calories_kcal
        integer protein_g
    }
    exercises {
        text id PK "slug, e.g. leg-press"
        text name
        text equipment
        numeric start_weight_kg
        numeric weight_step_kg "greater than 0"
    }
    exercise_muscles {
        text exercise_id PK, FK
        text muscle_group PK "one of the 13 groups"
        text role "primary or secondary"
    }
    exercise_equivalents {
        text exercise_id PK, FK
        text equivalent_id PK, FK "shares a primary muscle"
        smallint position "1 = first choice"
    }
    workouts {
        bigint id PK
        bigint user_id FK
        timestamptz planned_for "unique per user"
        text status "planned, done or missed"
        timestamptz started_at
        timestamptz finished_at
    }
    planned_exercises {
        bigint id PK
        bigint workout_id FK
        smallint position "unique per workout"
        text exercise_id FK
        text replaced_exercise_id FK "set after a swap"
        smallint sets
        smallint target_reps
        numeric weight_kg
        text explanation "one line, FR-2.5"
    }
    logged_sets {
        bigint id PK
        uuid client_id "unique per user; made on the phone"
        bigint user_id FK
        bigint planned_exercise_id FK "null for an unplanned set"
        text exercise_id FK
        numeric weight_kg
        smallint reps
        text rating "too-easy, too-hard or null"
        timestamptz performed_at
    }
    decisions {
        bigint id PK
        uuid client_id "unique per user; made on the phone"
        bigint user_id FK
        bigint workout_id FK "null outside a workout"
        text kind
        text screen
        timestamptz occurred_at
    }
```

## Relations

| Relation | Cardinality | Why |
|---|---|---|
| users – sessions | 1 to 0..n | One row per logged-in browser; deleting the user deletes them (FR-9.3). |
| users – profiles | 1 to 1 | The answers asked once at sign-up (FR-1.2, FR-1.3); a profile row is created with the user. |
| users – training_days | 1 to 0..n | The when-and-where plan: one row per training weekday, with its time and gym. |
| users – unavailable_equipment | 1 to 0..n | Equipment the planner must skip (planner spec, rule 9). |
| users – health_answers | 1 to 0..n | One answer per question; empty until the questionnaire is done. Any `true` flags the user. |
| users – consents | 1 to 0..n | Health data is stored only while a health-data consent is in force (FR-9.1). |
| users – body_weights | 1 to 0..n | Weight at sign-up, then the trend the food targets follow (FR-6.2). |
| users – food_targets | 1 to 0..n | One row each time the weekly adjustment changes the targets (FR-6.1, FR-6.2). |
| exercises – exercise_muscles | 1 to 1..n | Every exercise has at least one primary muscle. |
| exercises – exercise_equivalents | 1 to 1..n | Every exercise has at least one equivalent (catalogue rule). |
| users – workouts | 1 to 0..n | One row per planned session, prepared before it starts (FR-2.2). |
| workouts – planned_exercises | 1 to 1..n | The exercises of a workout, in order. |
| planned_exercises – logged_sets | 1 to 0..n | A planned exercise is done as one set per tap; a missed one has none. |
| exercises – logged_sets | 1 to 0..n | The planner reads each exercise's history from here (rules 5 and 6). |
| users – decisions | 1 to 0..n | Every decision the app asks of the user: type, screen, time (FR-9.2). |
| workouts – decisions | 0..1 to 0..n | Lets the pilot report count decisions per workout (NFR1). |

## Rules the schema keeps

- **Each user sees only their own rows.** Every user-owned table carries `user_id`, so a query can
  always be limited to the logged-in user, as the `users` and `sessions` code already does.
- **Offline sets are stored once.** A set or decision recorded offline gets its `client_id` on the
  phone; a unique key on (`user_id`, `client_id`) makes a resent copy a no-op (FR-8.5, NFR7).
- **Muscle groups are the 13 values of `MuscleGroup`** in `backend/app/planner/catalogue.py`, not a
  table, so the planner and the database cannot disagree on them.
- **Deleting a user deletes everything they own** (`ON DELETE CASCADE` on every `user_id`), so
  FR-9.3 is one delete.
- **Character stats are not stored.** Volume, recovery, strength and fatigue are computed from
  `logged_sets` (planner spec, rules 6 to 8). If that gets slow, a cache table is added then.

## Open points for the team

1. **Exercise catalogue: file or table.** Today it lives in `planner/data/exercises.json`. The
   `exercises` tables above are what it becomes once team members edit it through a screen
   (FR-10.1). Until then other tables can still point at an exercise by its text id.
2. **Age.** DECISIONS.md entry 8 stores no birth date and adds age only when a feature needs it.
   The calorie target (Mifflin-St Jeor) is that feature; `age_years` is the smallest choice.
3. **Health data at rest** (NFR13): whether `health_answers`, `body_weights` and the body fields
   of `profiles` are also encrypted in the app is still open in DECISIONS.md.

## Not drawn yet

Outside this issue's list, so added by their own issues: XP, levels and quests (HF5), machine
setup per exercise (FR-3.5), the daily food check-in (FR-6.4), supplement and food rules (HF10),
assistant chats (HF7) and push subscriptions (HF8).
