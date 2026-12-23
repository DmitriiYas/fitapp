import { useEffect, useState } from 'react'
import { fetchTrainingDays, logout, type User } from '../api'
import { describeNextSession, nextSession, type NextSession } from '../schedule'

type Props = {
  user: User
  onLoggedOut: () => void
  onOpenWorkout: () => void
  onOpenMuscles: () => void
  onOpenHistory: () => void
  onOpenCharacter: () => void
}

type Plan =
  | { state: 'loading' }
  | { state: 'error' }
  | { state: 'ready'; next: NextSession | null }

export default function HomeScreen({
  user,
  onLoggedOut,
  onOpenWorkout,
  onOpenMuscles,
  onOpenHistory,
  onOpenCharacter,
}: Props) {
  const [plan, setPlan] = useState<Plan>({ state: 'loading' })
  const [error, setError] = useState('')

  useEffect(() => {
    let mounted = true
    fetchTrainingDays()
      .then((days) => {
        if (mounted) setPlan({ state: 'ready', next: nextSession(days, new Date()) })
      })
      .catch(() => {
        if (mounted) setPlan({ state: 'error' })
      })
    return () => {
      mounted = false
    }
  }, [])

  async function handleLogout() {
    try {
      await logout()
      onLoggedOut()
    } catch {
      setError('Could not log out. Please try again.')
    }
  }

  return (
    <main className="screen">
      <h1>Welcome</h1>
      <p>
        Logged in as <strong>{user.email}</strong>
      </p>
      <NextWorkout plan={plan} onOpenWorkout={onOpenWorkout} />
      <button type="button" className="secondary" onClick={onOpenCharacter}>
        Your character
      </button>
      <button type="button" className="secondary" onClick={onOpenMuscles}>
        Your muscles this week
      </button>
      <button type="button" className="secondary" onClick={onOpenHistory}>
        Your progress
      </button>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <button type="button" className="secondary" onClick={handleLogout}>
        Log out
      </button>
    </main>
  )
}

function NextWorkout({ plan, onOpenWorkout }: { plan: Plan; onOpenWorkout: () => void }) {
  if (plan.state === 'loading') return <p>Loading your plan…</p>
  if (plan.state === 'error') {
    return (
      <p className="error" role="alert">
        Could not load your training plan.
      </p>
    )
  }
  if (!plan.next) return <p className="plan">No training days set yet.</p>
  return (
    <section className="plan" aria-label="Next workout">
      <p className="plan-when">{describeNextSession(plan.next)}</p>
      {plan.next.isToday && (
        <button type="button" onClick={onOpenWorkout}>
          Open today's workout
        </button>
      )}
    </section>
  )
}
