// How the body map (KAN-10) names and colours the 13 muscle groups the backend counts.

import type { MuscleStatus } from './api'

export const MUSCLE_NAMES: Record<string, string> = {
  chest: 'Chest',
  lats: 'Lats',
  'upper-back': 'Upper back',
  quadriceps: 'Quadriceps',
  hamstrings: 'Hamstrings',
  glutes: 'Glutes',
  calves: 'Calves',
  'front-delts': 'Front shoulders',
  'side-delts': 'Side shoulders',
  'rear-delts': 'Rear shoulders',
  biceps: 'Biceps',
  triceps: 'Triceps',
  abs: 'Abs',
}

export type VolumeLevel = 'none' | 'low' | 'half' | 'done'

// Below half the target is "low", from half "half", the full target "done".
export function volumeLevel({ weekly_sets, target_sets }: MuscleStatus): VolumeLevel {
  if (weekly_sets <= 0) return 'none'
  if (weekly_sets >= target_sets) return 'done'
  return weekly_sets * 2 >= target_sets ? 'half' : 'low'
}

export const LEVEL_NAMES: Record<VolumeLevel, string> = {
  none: 'Not trained this week',
  low: 'Under half the target',
  half: 'Half the target or more',
  done: 'Weekly target reached',
}

// "6.5 of 10 sets this week"
export function describeVolume({ weekly_sets, target_sets }: MuscleStatus): string {
  const sets = Math.round(weekly_sets * 10) / 10
  return `${sets} of ${target_sets} sets this week`
}

// "Recovered" or "Recovering: 60%"
export function describeRecovery({ recovered, recovery_percent }: MuscleStatus): string {
  return recovered ? 'Recovered' : `Recovering: ${recovery_percent}%`
}

export function muscleName(group: string): string {
  return MUSCLE_NAMES[group] ?? group
}
