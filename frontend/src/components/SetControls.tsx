import { useState } from 'react'
import { recordSet, type LoggedSet, type PlannedExercise, type SetRating } from '../api'
import { lowerWeight, setToRecord } from '../setFeedback'

type Props = {
  exercise: PlannedExercise
  // 1 for the first set of the exercise, shown as "Set 1".
  setNumber: number
  // The weight this set starts at; after a rated set it differs from the planned weight.
  startWeightKg: number
  onRecorded: (set: LoggedSet) => void
}

const RATING_LABELS: Record<SetRating, string> = {
  too_easy: 'too easy',
  too_hard: 'too hard',
}

// One set of an exercise in workout mode (KAN-39). Every button records the set in one tap:
// "Done" as planned, or "Too easy" / "Too hard" with that rating. "Lower weight" is one tap too,
// on every set. Workout mode (KAN-8) shows one of these per planned set.
export default function SetControls({ exercise, setNumber, startWeightKg, onRecorded }: Props) {
  // One id per set, kept across retries, so a set resent after an error is stored once.
  const [clientId] = useState(() => crypto.randomUUID())
  const [weightKg, setWeightKg] = useState(startWeightKg)
  const [recorded, setRecorded] = useState<LoggedSet | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  async function record(rating?: SetRating) {
    setError('')
    setSubmitting(true)
    try {
      const stored = await recordSet(setToRecord(exercise, clientId, weightKg, rating))
      setRecorded(stored)
      onRecorded(stored)
    } catch {
      setError('Could not save this set. Tap again to retry.')
    } finally {
      setSubmitting(false)
    }
  }

  if (recorded) {
    return (
      <div className="set set-done">
        Set {setNumber}: {recorded.weight_kg} kg × {recorded.reps}
        {recorded.rating && ` · ${RATING_LABELS[recorded.rating]}`} ✓
      </div>
    )
  }

  return (
    <div className="set">
      <div className="set-weight">
        <span>
          Set {setNumber}: {weightKg} kg × {exercise.target_reps}
        </span>
        <button
          type="button"
          className="secondary"
          disabled={submitting || weightKg === 0}
          onClick={() => setWeightKg((current) => lowerWeight(current, exercise.weight_step_kg))}
        >
          Lower weight (−{exercise.weight_step_kg} kg)
        </button>
      </div>
      <div className="set-actions">
        <button type="button" disabled={submitting} onClick={() => record()}>
          Done
        </button>
        <button
          type="button"
          className="secondary"
          disabled={submitting}
          onClick={() => record('too_easy')}
        >
          Too easy
        </button>
        <button
          type="button"
          className="secondary"
          disabled={submitting}
          onClick={() => record('too_hard')}
        >
          Too hard
        </button>
      </div>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}
