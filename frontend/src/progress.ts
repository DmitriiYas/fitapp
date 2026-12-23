// Workout history and progress per exercise (KAN-11), worked out from the finished workouts.

import type { Workout } from './api'

// One finished workout's result for one exercise.
export type ProgressPoint = {
  date: string
  // The heaviest weight lifted in any set that day.
  topWeightKg: number
  // The best estimated one-rep max of the day's sets.
  oneRepMaxKg: number
}

export type ExerciseProgress = {
  exercise_id: string
  exercise_name: string
  // Oldest first.
  points: ProgressPoint[]
}

// Epley's estimate of the most weight that could be lifted once: weight × (1 + reps / 30).
export function estimateOneRepMax(weightKg: number, reps: number): number {
  if (reps <= 0) return 0
  if (reps === 1) return weightKg
  return Math.round(weightKg * (1 + reps / 30) * 10) / 10
}

// Per exercise, one point per workout in which it had sets; exercises in first-seen order.
export function progressByExercise(history: Workout[]): ExerciseProgress[] {
  const oldestFirst = [...history].sort((a, b) => workoutDate(a).localeCompare(workoutDate(b)))
  const byExercise = new Map<string, ExerciseProgress>()
  for (const workout of oldestFirst) {
    for (const exercise of workout.exercises) {
      const sets = exercise.logged_sets
      if (sets.length === 0) continue
      let progress = byExercise.get(exercise.exercise_id)
      if (!progress) {
        progress = {
          exercise_id: exercise.exercise_id,
          exercise_name: exercise.exercise_name,
          points: [],
        }
        byExercise.set(exercise.exercise_id, progress)
      }
      progress.points.push({
        date: workoutDate(workout),
        topWeightKg: Math.max(...sets.map((set) => set.weight_kg)),
        oneRepMaxKg: Math.max(...sets.map((set) => estimateOneRepMax(set.weight_kg, set.reps))),
      })
    }
  }
  return [...byExercise.values()]
}

// When the workout was done, or planned for when it has no finish time.
export function workoutDate(workout: Workout): string {
  return workout.finished_at ?? workout.planned_for
}

// "+20 kg since 10 Nov", "No change since 10 Nov", or '' with fewer than two points.
export function describeChange(points: ProgressPoint[], locale?: string): string {
  if (points.length < 2) return ''
  const change = Math.round((points[points.length - 1].topWeightKg - points[0].topWeightKg) * 10) / 10
  const since = `since ${shortDate(points[0].date, locale)}`
  if (change === 0) return `No change ${since}`
  return `${change > 0 ? '+' : ''}${change} kg ${since}`
}

// "10 Nov"
export function shortDate(iso: string, locale?: string): string {
  return new Date(iso).toLocaleDateString(locale, { day: 'numeric', month: 'short' })
}

// "Tue 10 Nov"
export function longDate(iso: string, locale?: string): string {
  return new Date(iso).toLocaleDateString(locale, { weekday: 'short', day: 'numeric', month: 'short' })
}
