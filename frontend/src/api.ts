// Client for the auth endpoints in docs/api.md.
// The session lives in an HttpOnly cookie set by the server; the browser sends it with every call.

const API_PREFIX = '/api'

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

// Status used when the request never reached the server.
export const NETWORK_ERROR = 0

export type User = { id: number; email: string; created_at: string }

async function send(path: string, init: RequestInit = {}): Promise<Response> {
  let response: Response
  try {
    response = await fetch(API_PREFIX + path, {
      ...init,
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', ...init.headers },
    })
  } catch {
    throw new ApiError(NETWORK_ERROR, 'Cannot reach the server.')
  }
  if (!response.ok) {
    throw new ApiError(response.status, await readErrorDetail(response))
  }
  return response
}

// Errors have `detail` as a string, or as a list of field errors when FastAPI rejects the input.
async function readErrorDetail(response: Response): Promise<string> {
  const body: unknown = await response.json().catch(() => null)
  const detail = body && typeof body === 'object' && 'detail' in body ? body.detail : null
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map((fieldError) => String(fieldError?.msg ?? fieldError)).join('; ')
  }
  return response.statusText
}

export async function register(email: string, password: string): Promise<User> {
  const response = await send('/auth/register', {
    method: 'POST',
    // The form only submits after the age box is ticked, so the value is always true here.
    body: JSON.stringify({ email, password, confirms_age_16_or_older: true }),
  })
  return response.json()
}

export async function login(email: string, password: string): Promise<void> {
  await send('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
}

export async function logout(): Promise<void> {
  await send('/auth/logout', { method: 'POST' })
}

export async function fetchCurrentUser(): Promise<User> {
  const response = await send('/users/me')
  return response.json()
}

// One weekday the user trains on. weekday: 1 = Monday ... 7 = Sunday; start_time: "18:00:00".
export type TrainingDay = { weekday: number; start_time: string; gym: string }

export async function fetchTrainingDays(): Promise<TrainingDay[]> {
  const response = await send('/users/me/training-days')
  return response.json()
}

export type PlannedExercise = {
  id: number
  position: number
  exercise_id: string
  exercise_name: string
  sets: number
  target_reps: number
  weight_kg: number
  // How much "lower weight" takes off in one tap.
  weight_step_kg: number
  explanation: string
  // Sets already done of this exercise, in the order they were done.
  logged_sets: LoggedSet[]
}

export type Workout = {
  id: number
  planned_for: string
  status: 'planned' | 'done' | 'missed'
  started_at: string | null
  finished_at: string | null
  exercises: PlannedExercise[]
}

// The latest finished workouts, newest first, with every set done (KAN-11).
export async function fetchHistory(): Promise<Workout[]> {
  const response = await send('/workouts/history')
  return response.json()
}

// Plans the next workout if none is planned and returns it. Safe to call twice at once.
export async function prepareNextWorkout(): Promise<Workout> {
  const response = await send('/workouts/next', { method: 'POST' })
  return response.json()
}

// How a set felt. Leaving it out means the set was done as planned.
export type SetRating = 'too_easy' | 'too_hard'

export type SetToRecord = {
  // Made once per set in the browser, so resending after a lost connection stores it once.
  client_id: string
  planned_exercise_id: number
  weight_kg: number
  reps: number
  rating?: SetRating
}

export type LoggedSet = {
  id: number
  client_id: string
  planned_exercise_id: number | null
  exercise_id: string
  weight_kg: number
  reps: number
  rating: SetRating | null
  performed_at: string
}

export async function recordSet(set: SetToRecord): Promise<LoggedSet> {
  const response = await send('/workouts/next/sets', { method: 'POST', body: JSON.stringify(set) })
  return response.json()
}

export type DoneSet = { exercise_id: string; exercise_name: string; weight_kg: number; reps: number }

export type WorkoutSummary = {
  workout_id: number
  started_at: string | null
  finished_at: string
  sets: DoneSet[]
  set_count: number
  // Weight times reps, summed over all sets.
  total_kg: number
}

// Marks the next workout done and returns what was done. Call it once, from the tap that ends
// the workout: a second call finds no planned workout and fails with 404.
export async function finishWorkout(): Promise<WorkoutSummary> {
  const response = await send('/workouts/next/finish', { method: 'POST' })
  return response.json()
}

// One muscle group's last 7 days (KAN-44): weighted sets against the weekly target, and
// recovery from 0 (just trained) to 100 (recovered).
export type MuscleStatus = {
  group: string
  weekly_sets: number
  target_sets: number
  last_trained_at: string | null
  recovery_percent: number
  recovered: boolean
}

export async function fetchMuscles(): Promise<MuscleStatus[]> {
  const response = await send('/users/me/muscles')
  return response.json()
}

// A level on the backend's square curve (KAN-58), with where it and the next level start.
export type Level = {
  level: number
  current: number
  level_start: number
  next_level_start: number
}

export type MuscleStats = {
  group: string
  total_sets: number
  level: Level
  // 100 just after training, 0 once recovered.
  fatigue_percent: number
}

export type ExerciseStrength = {
  exercise_id: string
  exercise_name: string
  one_rep_max_kg: number
}

// The character's stats, worked out from the user's whole log (KAN-58).
export type Character = {
  xp: number
  level: Level
  muscles: MuscleStats[]
  strength: ExerciseStrength[]
}

export async function fetchCharacter(): Promise<Character> {
  const response = await send('/users/me/character')
  return response.json()
}
