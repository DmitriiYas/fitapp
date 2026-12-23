import { useEffect, useState } from 'react'
import { fetchTrainingDays, type WorkoutSummary } from '../api'
import { describeNextSession, nextSessionAfterToday, type NextSession } from '../schedule'
import { describeSets, describeTotals, describeXp, groupByExercise } from '../summary'

type Props = {
  // What `finishWorkout()` returned after the last set.
  summary: WorkoutSummary
  onDone: () => void
}

type Next = { state: 'loading' } | { state: 'error' } | { state: 'ready'; next: NextSession | null }

// The short summary after the last set (KAN-40): what was done and when the next workout is.
// It asks nothing; the only button goes back home. Workout mode shows it after finishing.
export default function SummaryScreen({ summary, onDone }: Props) {
  const [next, setNext] = useState<Next>({ state: 'loading' })

  useEffect(() => {
    let mounted = true
    fetchTrainingDays()
      .then((days) => {
        if (mounted) setNext({ state: 'ready', next: nextSessionAfterToday(days, new Date()) })
      })
      .catch(() => {
        if (mounted) setNext({ state: 'error' })
      })
    return () => {
      mounted = false
    }
  }, [])

  return (
    <main className="screen">
      <h1>Workout done</h1>
      <p className="xp">{describeXp(summary.total_kg)}</p>
      <p className="plan-when">{describeTotals(summary.set_count, summary.total_kg)}</p>
      <ul className="exercises" aria-label="Sets done">
        {groupByExercise(summary.sets).map((exercise) => (
          <li key={exercise.exercise_id}>
            <strong>{exercise.exercise_name}</strong>
            <span>{describeSets(exercise.sets)}</span>
          </li>
        ))}
      </ul>
      <section className="plan" aria-label="Next workout">
        <NextWorkout next={next} />
      </section>
      <button type="button" onClick={onDone}>
        Back to home
      </button>
    </main>
  )
}

function NextWorkout({ next }: { next: Next }) {
  if (next.state === 'loading') return <p>Loading your plan…</p>
  if (next.state === 'error') return <p className="error">Could not load your training plan.</p>
  if (!next.next) return <p>No training days set yet.</p>
  return <p className="plan-when">{describeNextSession(next.next)}</p>
}
