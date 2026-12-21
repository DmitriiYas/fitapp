import { useEffect, useState } from 'react'
import {
  REST_EXTEND_SECONDS,
  REST_OVER_VIBRATION_MS,
  REST_SECONDS,
  extendedRest,
  formatSeconds,
  remainingShare,
  secondsLeft,
} from '../restTimer'

type Props = {
  // When the rest ends, in Date.now() milliseconds.
  endsAtMs: number
  // What comes after the rest, e.g. "Leg press · set 2 · 50 kg".
  upNext: string
  onEndsAtChange: (endsAtMs: number) => void
  onDone: () => void
}

// How often the countdown redraws. Under a second, so the display never skips a second.
const TICK_MS = 250
// Size of the countdown ring in SVG units.
const RING_SIZE = 160
const RING_STROKE = 10
const RING_RADIUS = (RING_SIZE - RING_STROKE) / 2
const RING_LENGTH = 2 * Math.PI * RING_RADIUS

// Rest between two sets (KAN-92): a countdown ring with "Skip rest" and "+30 s". When it reaches
// zero the phone vibrates, where the browser allows it, and the next set is shown.
export default function RestTimer({ endsAtMs, upNext, onEndsAtChange, onDone }: Props) {
  const [nowMs, setNowMs] = useState(() => Date.now())
  const left = secondsLeft(endsAtMs, nowMs)

  useEffect(() => {
    const timer = window.setInterval(() => setNowMs(Date.now()), TICK_MS)
    return () => window.clearInterval(timer)
  }, [])

  useEffect(() => {
    if (left > 0) return
    navigator.vibrate?.(REST_OVER_VIBRATION_MS)
    onDone()
  }, [left, onDone])

  const share = remainingShare(endsAtMs, REST_SECONDS, nowMs)

  return (
    <section className="rest" aria-label="Rest">
      <h2>Rest</h2>
      <div className="rest-ring">
        <svg viewBox={`0 0 ${RING_SIZE} ${RING_SIZE}`} aria-hidden="true">
          <circle className="rest-ring-track" cx="50%" cy="50%" r={RING_RADIUS} />
          <circle
            className="rest-ring-left"
            cx="50%"
            cy="50%"
            r={RING_RADIUS}
            strokeDasharray={RING_LENGTH}
            strokeDashoffset={RING_LENGTH * (1 - share)}
          />
        </svg>
        <span className="rest-time" role="timer" aria-label="Rest left">
          {formatSeconds(left)}
        </span>
      </div>
      <p className="hint">Up next: {upNext}</p>
      <div className="rest-actions">
        <button type="button" onClick={onDone}>
          Skip rest
        </button>
        <button
          type="button"
          className="secondary"
          onClick={() => onEndsAtChange(extendedRest(endsAtMs))}
        >
          +{REST_EXTEND_SECONDS} s
        </button>
      </div>
    </section>
  )
}
