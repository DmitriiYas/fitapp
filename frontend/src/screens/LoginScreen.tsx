import { useState, type FormEvent } from 'react'
import { login } from '../api'
import { loginErrorMessage } from '../errorMessages'

type Props = {
  onLoggedIn: () => void
  onShowSignUp: () => void
}

export default function LoginScreen({ onLoggedIn, onShowSignUp }: Props) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await login(email, password)
      onLoggedIn()
    } catch (caught) {
      setError(loginErrorMessage(caught))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="screen">
      <h1>Log in</h1>
      <form onSubmit={handleSubmit} noValidate>
        <label>
          E-mail
          <input
            type="email"
            autoComplete="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </label>
        <label>
          Password
          <input
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </label>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        <button type="submit" disabled={submitting}>
          {submitting ? 'Logging in…' : 'Log in'}
        </button>
      </form>
      <p className="switch">
        New here?{' '}
        <button type="button" className="link" onClick={onShowSignUp}>
          Create an account
        </button>
      </p>
    </main>
  )
}
