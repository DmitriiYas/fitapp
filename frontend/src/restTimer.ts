// Rest between sets in workout mode (KAN-92). The timer keeps the time the rest ends rather than
// counting ticks, so it stays right when the phone throttles a background tab.

// Rest before the next set. 90 seconds suits the 12-rep machine sets of the demo template.
export const REST_SECONDS = 90
// What one tap on "+30 s" adds.
export const REST_EXTEND_SECONDS = 30
// Vibration when the rest is over: buzz, pause, buzz (milliseconds).
export const REST_OVER_VIBRATION_MS = [200, 100, 200]

const MS_PER_SECOND = 1000
const SECONDS_PER_MINUTE = 60

// When a rest that starts at nowMs ends.
export function restEndsAt(nowMs: number): number {
  return nowMs + REST_SECONDS * MS_PER_SECOND
}

// The end of the rest after one "+30 s" tap.
export function extendedRest(endsAtMs: number): number {
  return endsAtMs + REST_EXTEND_SECONDS * MS_PER_SECOND
}

// Whole seconds still to rest, rounded up, so the display shows 0 only when the rest is over.
export function secondsLeft(endsAtMs: number, nowMs: number): number {
  return Math.max(0, Math.ceil((endsAtMs - nowMs) / MS_PER_SECOND))
}

// Share of the rest still to go, from 1 at the start to 0 at the end; drives the ring.
export function remainingShare(endsAtMs: number, totalSeconds: number, nowMs: number): number {
  const share = (endsAtMs - nowMs) / (totalSeconds * MS_PER_SECOND)
  return Math.min(1, Math.max(0, share))
}

// Seconds as m:ss, e.g. 90 → "1:30".
export function formatSeconds(seconds: number): string {
  const minutes = Math.floor(seconds / SECONDS_PER_MINUTE)
  const rest = seconds % SECONDS_PER_MINUTE
  return `${minutes}:${String(rest).padStart(2, '0')}`
}
