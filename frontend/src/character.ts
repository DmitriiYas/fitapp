// How the character screen (KAN-29) shows the stats from KAN-58.

import type { Level, MuscleStats } from './api'

// How far through the current level, 0 to 100.
export function levelProgressPercent({ current, level_start, next_level_start }: Level): number {
  const span = next_level_start - level_start
  if (span <= 0) return 0
  return Math.min(100, Math.max(0, Math.floor(((current - level_start) * 100) / span)))
}

// Titles by character level, lowest first: a title holds from its level up to the next one.
const TITLES: [number, string][] = [
  [1, 'Newcomer'],
  [3, 'Regular'],
  [6, 'Athlete'],
  [10, 'Veteran'],
  [15, 'Champion'],
]

export function characterTitle(level: number): string {
  let title = TITLES[0][1]
  for (const [from, name] of TITLES) if (level >= from) title = name
  return title
}

// Which look the character has, by title: the avatar's colours change with it.
export function characterTier(level: number): number {
  return TITLES.filter(([from]) => level >= from).length
}

// How built the avatar looks, 0 to 1, from the average level of the muscle groups, so that
// training more groups shows on the figure. Level 1 everywhere is 0; an average of 6 or more is 1.
export const FULL_BUILD_LEVEL = 6

export function buildFactor(muscles: MuscleStats[]): number {
  if (muscles.length === 0) return 0
  const average = muscles.reduce((sum, muscle) => sum + muscle.level.level, 0) / muscles.length
  return Math.min(1, Math.max(0, (average - 1) / (FULL_BUILD_LEVEL - 1)))
}

// Highest level first; equal levels by more sets.
export function strongestFirst(muscles: MuscleStats[]): MuscleStats[] {
  return [...muscles].sort(
    (a, b) => b.level.level - a.level.level || b.total_sets - a.total_sets,
  )
}

// "1240 / 1600 XP to level 5"
export function describeXp(level: Level): string {
  return `${Math.floor(level.current)} / ${level.next_level_start} XP to level ${level.level + 1}`
}

// "Fresh", "Tired: 60%"
export function describeFatigue(fatiguePercent: number): string {
  return fatiguePercent > 0 ? `Tired: ${fatiguePercent}%` : 'Fresh'
}
