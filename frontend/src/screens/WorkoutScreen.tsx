import { useEffect, useState } from 'react'
import { prepareNextWorkout, type Workout } from '../api'

type Props = {
  onBack: () => void
}

type Loaded = { state: 'loading' } | { state: 'error' } | { state: 'ready'; workout: Workout }

// Today's workout as prepared: each exercise with its weight, sets and reps, and why.
// Logging sets with one tap is KAN-8.
export default function WorkoutScreen({ onBack }: Props) {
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
        <ol className="exercises">
          {loaded.workout.exercises.map((exercise) => (
            <li key={exercise.id}>
              <strong>{exercise.exercise_name}</strong>
              <span>
                {exercise.weight_kg} kg · {exercise.sets} × {exercise.target_reps}
              </span>
              <span className="hint">{exercise.explanation}</span>
            </li>
          ))}
        </ol>
      )}
      <button type="button" className="secondary" onClick={onBack}>
        Back
      </button>
    </main>
  )
}
