import { ApiError, NETWORK_ERROR } from './api'

const GENERIC_ERROR = 'Something went wrong. Please try again.'

export function signUpErrorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) return GENERIC_ERROR
  if (error.status === 409) return 'An account with this e-mail already exists.'
  if (error.status === 422) return `Please check your input: ${error.message}`
  return commonErrorMessage(error)
}

export function loginErrorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) return GENERIC_ERROR
  if (error.status === 401) return 'Wrong e-mail or password.'
  if (error.status === 422) return `Please check your input: ${error.message}`
  return commonErrorMessage(error)
}

function commonErrorMessage(error: ApiError): string {
  if (error.status === NETWORK_ERROR) return 'Cannot reach the server. Check your connection.'
  return GENERIC_ERROR
}
