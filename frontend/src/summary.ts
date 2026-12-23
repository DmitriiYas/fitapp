// How the workout summary (KAN-40) lists what was done.

import type { DoneSet } from './api'

export type ExerciseDone = {
  exercise_id: string
  exercise_name: string
  sets: { weight_kg: number; reps: number }[]
}

// The sets grouped by exercise, exercises in the order they were first done.
export function groupByExercise(sets: DoneSet[]): ExerciseDone[] {
  const groups = new Map<string, ExerciseDone>()
  for (const set of sets) {
    let group = groups.get(set.exercise_id)
    if (!group) {
      group = { exercise_id: set.exercise_id, exercise_name: set.exercise_name, sets: [] }
      groups.set(set.exercise_id, group)
    }
    group.sets.push({ weight_kg: set.weight_kg, reps: set.reps })
  }
  return [...groups.values()]
}

// "40 kg × 12, 35 kg × 10"
export function describeSets(sets: ExerciseDone['sets']): string {
  return sets.map((set) => `${set.weight_kg} kg × ${set.reps}`).join(', ')
}

// "9 sets · 3060 kg lifted", "1 set · 480 kg lifted"
export function describeTotals(setCount: number, totalKg: number): string {
  const sets = setCount === 1 ? '1 set' : `${setCount} sets`
  return `${sets} · ${Math.round(totalKg * 100) / 100} kg lifted`
}

// Temporary XP rule until the character stats exist (KAN-58): 1 XP per 10 kg lifted, so XP grows
// with training volume as the proposal describes. DECISIONS.md, entry 9.
export const KG_PER_XP = 10

// "+306 XP"; never negative, and whole points only.
export function describeXp(totalKg: number): string {
  return `+${Math.max(0, Math.floor(totalKg / KG_PER_XP))} XP`
}
