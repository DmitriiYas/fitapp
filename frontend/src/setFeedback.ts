// The rules behind the per-set buttons (KAN-39): lowering the weight, and what one tap sends.

import type { PlannedExercise, SetRating, SetToRecord } from './api'

// The weight after one tap on "lower weight": one step less, never below zero.
// Rounded to 2 decimals, as the backend stores it, so 22.5 - 2.5 is exactly 20.
export function lowerWeight(weightKg: number, stepKg: number): number {
  const lowered = Math.max(0, weightKg - stepKg)
  return Math.round(lowered * 100) / 100
}

// The set one tap records: the planned reps at the weight shown, with the rating if one was
// tapped. Without a rating the set was done as planned.
export function setToRecord(
  exercise: PlannedExercise,
  clientId: string,
  weightKg: number,
  rating?: SetRating,
): SetToRecord {
  const set: SetToRecord = {
    client_id: clientId,
    planned_exercise_id: exercise.id,
    weight_kg: weightKg,
    reps: exercise.target_reps,
  }
  if (rating) set.rating = rating
  return set
}
