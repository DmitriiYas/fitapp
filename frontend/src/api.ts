// Client for the auth endpoints in docs/api.md.
// The session lives in an HttpOnly cookie set by the server; the browser sends it with every call.

const API_PREFIX = '/api'

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

// Status used when the request never reached the server.
export const NETWORK_ERROR = 0

export type User = { id: number; email: string; created_at: string }

async function send(path: string, init: RequestInit = {}): Promise<Response> {
  let response: Response
  try {
    response = await fetch(API_PREFIX + path, {
      ...init,
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', ...init.headers },
    })
  } catch {
    throw new ApiError(NETWORK_ERROR, 'Cannot reach the server.')
  }
  if (!response.ok) {
    throw new ApiError(response.status, await readErrorDetail(response))
  }
  return response
}

// Errors have `detail` as a string, or as a list of field errors when FastAPI rejects the input.
async function readErrorDetail(response: Response): Promise<string> {
  const body: unknown = await response.json().catch(() => null)
  const detail = body && typeof body === 'object' && 'detail' in body ? body.detail : null
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map((fieldError) => String(fieldError?.msg ?? fieldError)).join('; ')
  }
  return response.statusText
}

export async function register(email: string, password: string): Promise<User> {
  const response = await send('/auth/register', {
    method: 'POST',
    // The form only submits after the age box is ticked, so the value is always true here.
    body: JSON.stringify({ email, password, confirms_age_16_or_older: true }),
  })
  return response.json()
}

export async function login(email: string, password: string): Promise<void> {
  await send('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
}

export async function logout(): Promise<void> {
  await send('/auth/logout', { method: 'POST' })
}

export async function fetchCurrentUser(): Promise<User> {
  const response = await send('/users/me')
  return response.json()
}
