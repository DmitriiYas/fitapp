import { useCallback, useEffect, useState } from 'react'
import { ApiError, fetchCurrentUser, type User, type WorkoutSummary } from './api'
import CharacterScreen from './screens/CharacterScreen'
import HistoryScreen from './screens/HistoryScreen'
import HomeScreen from './screens/HomeScreen'
import LoginScreen from './screens/LoginScreen'
import MusclesScreen from './screens/MusclesScreen'
import SignUpScreen from './screens/SignUpScreen'
import SummaryScreen from './screens/SummaryScreen'
import WorkoutScreen from './screens/WorkoutScreen'

// A few screens only, so plain state switches between them; no router library is needed yet.
type Screen =
  | { name: 'loading' }
  | { name: 'login' }
  | { name: 'signup' }
  | { name: 'home'; user: User }
  | { name: 'workout'; user: User }
  | { name: 'history'; user: User }
  | { name: 'summary'; user: User; summary: WorkoutSummary }
  | { name: 'muscles'; user: User }
  | { name: 'character'; user: User }
  | { name: 'error' }

export default function App() {
  const [screen, setScreen] = useState<Screen>({ name: 'loading' })

  // Asks the server who is logged in; the session cookie decides between home and login.
  const loadCurrentUser = useCallback(async (): Promise<Screen> => {
    try {
      return { name: 'home', user: await fetchCurrentUser() }
    } catch (caught) {
      const loggedOut = caught instanceof ApiError && caught.status === 401
      return loggedOut ? { name: 'login' } : { name: 'error' }
    }
  }, [])

  const showCurrentUser = useCallback(async () => {
    setScreen(await loadCurrentUser())
  }, [loadCurrentUser])

  useEffect(() => {
    let mounted = true
    loadCurrentUser().then((next) => {
      if (mounted) setScreen(next)
    })
    return () => {
      mounted = false
    }
  }, [loadCurrentUser])

  switch (screen.name) {
    case 'loading':
      return <main className="screen">Loading…</main>
    case 'error':
      return (
        <main className="screen">
          <p className="error" role="alert">
            Cannot reach the server. Please try again later.
          </p>
          <button type="button" onClick={showCurrentUser}>
            Try again
          </button>
        </main>
      )
    case 'login':
      return (
        <LoginScreen onLoggedIn={showCurrentUser} onShowSignUp={() => setScreen({ name: 'signup' })} />
      )
    case 'signup':
      return (
        <SignUpScreen onSignedUp={showCurrentUser} onShowLogin={() => setScreen({ name: 'login' })} />
      )
    case 'home':
      return (
        <HomeScreen
          user={screen.user}
          onLoggedOut={() => setScreen({ name: 'login' })}
          onOpenWorkout={() => setScreen({ name: 'workout', user: screen.user })}
          onOpenMuscles={() => setScreen({ name: 'muscles', user: screen.user })}
          onOpenCharacter={() => setScreen({ name: 'character', user: screen.user })}
          onOpenHistory={() => setScreen({ name: 'history', user: screen.user })}
        />
      )
    case 'workout':
      return (
        <WorkoutScreen
          onBack={() => setScreen({ name: 'home', user: screen.user })}
          onFinished={(summary) => setScreen({ name: 'summary', user: screen.user, summary })}
        />
      )
    case 'history':
      return <HistoryScreen onBack={() => setScreen({ name: 'home', user: screen.user })} />
    case 'summary':
      return (
        <SummaryScreen
          summary={screen.summary}
          onDone={() => setScreen({ name: 'home', user: screen.user })}
        />
      )
    case 'character':
      return <CharacterScreen onBack={() => setScreen({ name: 'home', user: screen.user })} />
    case 'muscles':
      return <MusclesScreen onBack={() => setScreen({ name: 'home', user: screen.user })} />
  }
}
