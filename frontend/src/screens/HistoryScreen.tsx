import { useEffect, useState } from 'react'
import { fetchHistory, type Workout } from '../api'
import ProgressChart from '../components/ProgressChart'
import { describeChange, longDate, progressByExercise, workoutDate } from '../progress'
import { describeSets } from '../summary'

type Props = {
  onBack: () => void
}

type History = { state: 'loading' } | { state: 'error' } | { state: 'ready'; workouts: Workout[] }

// Past workouts by date, and a progress chart for the chosen exercise (KAN-11).
export default function HistoryScreen({ onBack }: Props) {
  const [history, setHistory] = useState<History>({ state: 'loading' })
  const [chosen, setChosen] = useState<string | null>(null)

  useEffect(() => {
    let mounted = true
    fetchHistory()
      .then((workouts) => {
        if (mounted) setHistory({ state: 'ready', workouts })
      })
      .catch(() => {
        if (mounted) setHistory({ state: 'error' })
      })
    return () => {
      mounted = false
    }
  }, [])

  return (
    <main className="screen">
      <h1>Your progress</h1>
      <HistoryBody history={history} chosen={chosen} onChoose={setChosen} />
      <button type="button" className="secondary" onClick={onBack}>
        Back
      </button>
    </main>
  )
}

type BodyProps = {
  history: History
  chosen: string | null
  onChoose: (exerciseId: string) => void
}

function HistoryBody({ history, chosen, onChoose }: BodyProps) {
  if (history.state === 'loading') return <p>Loading your workouts…</p>
  if (history.state === 'error') {
    return (
      <p className="error" role="alert">
        Could not load your workouts.
      </p>
    )
  }
  if (history.workouts.length === 0) {
    return <p className="plan">No finished workouts yet. Your progress shows here after the first.</p>
  }
  const progress = progressByExercise(history.workouts)
  const shown = progress.find((item) => item.exercise_id === chosen) ?? progress[0]
  return (
    <>
      <section className="plan" aria-label="Progress per exercise">
        <div className="exercise-tabs" role="group" aria-label="Exercise">
          {progress.map((item) => (
            <button
              key={item.exercise_id}
              type="button"
              className={item === shown ? '' : 'secondary'}
              aria-pressed={item === shown}
              onClick={() => onChoose(item.exercise_id)}
            >
              {item.exercise_name}
            </button>
          ))}
        </div>
        <p className="plan-when">{describeChange(shown.points) || shown.exercise_name}</p>
        <ProgressChart exerciseName={shown.exercise_name} points={shown.points} />
      </section>
      <section aria-label="Past workouts">
        <h2>Past workouts</h2>
        <ul className="history">
          {history.workouts.map((workout) => (
            <li key={workout.id} className="history-item">
              <h3>{longDate(workoutDate(workout))}</h3>
              <ul>
                {workout.exercises
                  .filter((exercise) => exercise.logged_sets.length > 0)
                  .map((exercise) => (
                    <li key={exercise.id}>
                      <strong>{exercise.exercise_name}</strong>{' '}
                      <span>{describeSets(exercise.logged_sets)}</span>
                    </li>
                  ))}
              </ul>
            </li>
          ))}
        </ul>
      </section>
    </>
  )
}
