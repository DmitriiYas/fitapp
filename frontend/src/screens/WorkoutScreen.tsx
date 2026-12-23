import { useCallback, useEffect, useState } from 'react'
import {
  finishWorkout,
  prepareNextWorkout,
  type LoggedSet,
  type Workout,
  type WorkoutSummary,
} from '../api'
import RestTimer from '../components/RestTimer'
import SetControls from '../components/SetControls'
import { restEndsAt } from '../restTimer'
import { currentStep, progress, withLoggedSet } from '../workoutMode'

type Props = {
  onBack: () => void
  onFinished: (summary: WorkoutSummary) => void
}

type Loaded = { state: 'loading' } | { state: 'error' } | { state: 'ready'; workout: Workout }

// One-tap workout mode (KAN-8): one set at a time, each recorded with one tap. "Too easy" or
// "too hard" moves the next set's weight one step. After the last set one tap finishes the
// workout and opens the summary. A reloaded page carries on from the first set not yet done.
// Between sets a rest countdown runs (KAN-92).
export default function WorkoutScreen({ onBack, onFinished }: Props) {
  const [loaded, setLoaded] = useState<Loaded>({ state: 'loading' })

  useEffect(() => {
    let mounted = true
    prepareNextWorkout()
      .then((workout) => {
        if (mounted) setLoaded({ state: 'ready', workout })
      })
      .catch(() => {
        if (mounted) setLoaded({ state: 'error' })
      })
    return () => {
      mounted = false
    }
  }, [])

  return (
    <main className="screen">
      <h1>Today's workout</h1>
      {loaded.state === 'loading' && <p>Loading…</p>}
      {loaded.state === 'error' && (
        <p className="error" role="alert">
          Could not load today's workout.
        </p>
      )}
      {loaded.state === 'ready' && (
        <WorkoutMode
          workout={loaded.workout}
          onChange={(workout) => setLoaded({ state: 'ready', workout })}
          onFinished={onFinished}
        />
      )}
      <button type="button" className="secondary" onClick={onBack}>
        Back
      </button>
    </main>
  )
}

type ModeProps = {
  workout: Workout
  onChange: (workout: Workout) => void
  onFinished: (summary: WorkoutSummary) => void
}

function WorkoutMode({ workout, onChange, onFinished }: ModeProps) {
  const step = currentStep(workout)
  const { done, total } = progress(workout)
  // When the rest before the next set ends; null while a set is shown.
  const [restEndsAtMs, setRestEndsAtMs] = useState<number | null>(null)
  // Stable, so the timer's "rest over" effect runs once when it reaches zero.
  const endRest = useCallback(() => setRestEndsAtMs(null), [])

  function recorded(set: LoggedSet) {
    const next = withLoggedSet(workout, set)
    onChange(next)
    // No rest after the last set: the finish button comes straight away.
    if (currentStep(next)) setRestEndsAtMs(restEndsAt(Date.now()))
  }

  return (
    <>
      <p className="hint" aria-label="Progress">
        {done} of {total} sets done
      </p>
      {step && restEndsAtMs !== null && (
        <RestTimer
          endsAtMs={restEndsAtMs}
          upNext={`${step.exercise.exercise_name} · set ${step.setNumber} · ${step.weightKg} kg`}
          onEndsAtChange={setRestEndsAtMs}
          onDone={endRest}
        />
      )}
      {step && restEndsAtMs === null && (
        <section className="current-set" aria-label="Current set">
          <h2>{step.exercise.exercise_name}</h2>
          <p className="hint">{step.exercise.explanation}</p>
          <SetControls
            // A new key per set gives each set a fresh id and its own weight.
            key={`${step.exercise.id}-${step.setNumber}`}
            exercise={step.exercise}
            setNumber={step.setNumber}
            startWeightKg={step.weightKg}
            onRecorded={recorded}
          />
        </section>
      )}
      {!step && <FinishButton onFinished={onFinished} />}
    </>
  )
}

function FinishButton({ onFinished }: { onFinished: (summary: WorkoutSummary) => void }) {
  const [finishing, setFinishing] = useState(false)
  const [error, setError] = useState('')

  async function finish() {
    setError('')
    setFinishing(true)
    try {
      onFinished(await finishWorkout())
    } catch {
      setError('Could not finish the workout. Tap again to retry.')
      setFinishing(false)
    }
  }

  return (
    <section aria-label="Workout complete">
      <p>All sets done. Nice work!</p>
      <button type="button" disabled={finishing} onClick={finish}>
        Finish workout
      </button>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </section>
  )
}
