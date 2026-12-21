// The rules of one-tap workout mode (KAN-8): which set comes next, at what weight, and how far
// along the workout is. Everything is worked out from the workout the server returned, so a
// reloaded page carries on from the first set not yet done.

import type { LoggedSet, PlannedExercise, SetRating, Workout } from './api'

export type SetStep = {
  exercise: PlannedExercise
  // 1 for the first set of the exercise.
  setNumber: number
  weightKg: number
}

// The weight of the next set after a rated one, the same rule as the planner (spec R8):
// "too easy" adds one step, "too hard" takes one away (never below zero), no rating keeps it.
export function nextSetWeight(weightKg: number, stepKg: number, rating: SetRating | null): number {
  if (rating === 'too_easy') return roundKg(weightKg + stepKg)
  if (rating === 'too_hard') return roundKg(Math.max(0, weightKg - stepKg))
  return weightKg
}

// The set to show now: the first set not yet done, in exercise order. Null when all are done.
export function currentStep(workout: Workout): SetStep | null {
  const exercise = byPosition(workout).find((planned) => planned.logged_sets.length < planned.sets)
  if (!exercise) return null
  const lastSet = exercise.logged_sets.at(-1)
  return {
    exercise,
    setNumber: exercise.logged_sets.length + 1,
    weightKg: lastSet
      ? nextSetWeight(lastSet.weight_kg, exercise.weight_step_kg, lastSet.rating)
      : exercise.weight_kg,
  }
}

// Sets done and sets planned, over the whole workout.
export function progress(workout: Workout): { done: number; total: number } {
  return workout.exercises.reduce(
    (sum, planned) => ({
      done: sum.done + Math.min(planned.logged_sets.length, planned.sets),
      total: sum.total + planned.sets,
    }),
    { done: 0, total: 0 },
  )
}

// The workout with one more set done, without changing the original.
export function withLoggedSet(workout: Workout, set: LoggedSet): Workout {
  return {
    ...workout,
    exercises: workout.exercises.map((planned) =>
      planned.id === set.planned_exercise_id
        ? { ...planned, logged_sets: [...planned.logged_sets, set] }
        : planned,
    ),
  }
}

function byPosition(workout: Workout): PlannedExercise[] {
  return [...workout.exercises].sort((a, b) => a.position - b.position)
}

// Two decimals, as the backend stores weights, so 22.5 + 2.5 is exactly 25.
function roundKg(weightKg: number): number {
  return Math.round(weightKg * 100) / 100
}
