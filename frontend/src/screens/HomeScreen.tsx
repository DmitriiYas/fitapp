import { useState } from 'react'
import { logout, type User } from '../api'

type Props = {
  user: User
  onLoggedOut: () => void
}

export default function HomeScreen({ user, onLoggedOut }: Props) {
  const [error, setError] = useState('')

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
