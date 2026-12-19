import { useState, type FormEvent } from 'react'
import { login, register } from '../api'
import { signUpErrorMessage } from '../errorMessages'
import { PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH } from '../limits'

type Props = {
  onSignedUp: () => void
  onShowLogin: () => void
}

export default function SignUpScreen({ onSignedUp, onShowLogin }: Props) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmsAge, setConfirmsAge] = useState(false)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!confirmsAge) {
      setError('You must be 16 or older to use the app.')
      return
    }
    setError('')
    setSubmitting(true)
    try {
      await register(email, password)
      await login(email, password)
      onSignedUp()
    } catch (caught) {
      setError(signUpErrorMessage(caught))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="screen">
      <h1>Create account</h1>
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
            autoComplete="new-password"
            maxLength={PASSWORD_MAX_LENGTH}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
          <span className="hint">At least {PASSWORD_MIN_LENGTH} characters.</span>
        </label>
        <label className="check">
          <input
            type="checkbox"
            checked={confirmsAge}
            onChange={(event) => setConfirmsAge(event.target.checked)}
          />
          I am 16 or older
        </label>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        <button type="submit" disabled={submitting}>
          {submitting ? 'Creating account…' : 'Sign up'}
        </button>
      </form>
      <p className="switch">
        Already have an account?{' '}
        <button type="button" className="link" onClick={onShowLogin}>
          Log in
        </button>
      </p>
    </main>
  )
}
