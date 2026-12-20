// When and where the next workout is, worked out from the user's training days and the
// browser's own clock. Training times are wall-clock times at the gym, so the browser's local
// day and time are the right ones to compare with.

import type { TrainingDay } from './api'

export type NextSession = {
  day: TrainingDay
  // Whether the next session falls on today, the day the user can open today's workout.
  isToday: boolean
}

const WEEKDAY_NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const DAYS_IN_WEEK = 7

// 1 = Monday ... 7 = Sunday, the numbering the backend uses.
function isoWeekday(date: Date): number {
  return ((date.getDay() + 6) % DAYS_IN_WEEK) + 1
}

// The next training day from today on, today included. Null when no schedule is set.
export function nextSession(days: TrainingDay[], now: Date): NextSession | null {
  return findSession(days, now, 0)
}

// The next training day after today: the one to name once today's workout is done.
export function nextSessionAfterToday(days: TrainingDay[], now: Date): NextSession | null {
  return findSession(days, now, 1)
}

// Looks `firstOffset` days ahead first, then up to a week on. Today comes up again a week later.
function findSession(days: TrainingDay[], now: Date, firstOffset: number): NextSession | null {
  const today = isoWeekday(now)
  for (let offset = firstOffset; offset < firstOffset + DAYS_IN_WEEK; offset++) {
    const weekday = ((today - 1 + offset) % DAYS_IN_WEEK) + 1
    const day = days.find((candidate) => candidate.weekday === weekday)
    if (day) return { day, isToday: offset === 0 }
  }
  return null
}

// "Next: Tue 18:00 at Campus Gym", or "Next: Today 18:00 at Campus Gym".
export function describeNextSession({ day, isToday }: NextSession): string {
  const when = isToday ? 'Today' : WEEKDAY_NAMES[day.weekday - 1]
  const time = day.start_time.slice(0, 5) // "18:00:00" -> "18:00"
  return `Next: ${when} ${time} at ${day.gym}`
}
