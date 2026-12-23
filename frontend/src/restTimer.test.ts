import { describe, expect, it } from 'vitest'
import {
  REST_EXTEND_SECONDS,
  REST_SECONDS,
  extendedRest,
  formatSeconds,
  remainingShare,
  restEndsAt,
  secondsLeft,
} from './restTimer'

const START_MS = 1_000_000

describe('restEndsAt and extendedRest', () => {
  it('ends the rest REST_SECONDS after it starts', () => {
    expect(restEndsAt(START_MS)).toBe(START_MS + REST_SECONDS * 1000)
  })

  it('adds REST_EXTEND_SECONDS per tap', () => {
    const endsAt = restEndsAt(START_MS)
    expect(extendedRest(endsAt)).toBe(endsAt + REST_EXTEND_SECONDS * 1000)
  })
})

describe('secondsLeft', () => {
  const endsAt = restEndsAt(START_MS)

  it('starts at the full rest', () => {
    expect(secondsLeft(endsAt, START_MS)).toBe(REST_SECONDS)
  })

  it('rounds up, so a part second still counts', () => {
    expect(secondsLeft(endsAt, endsAt - 100)).toBe(1)
  })

  it('is 0 at the end and stays 0 after it', () => {
    expect(secondsLeft(endsAt, endsAt)).toBe(0)
    expect(secondsLeft(endsAt, endsAt + 5000)).toBe(0)
  })
})

describe('remainingShare', () => {
  const endsAt = restEndsAt(START_MS)

  it('goes from 1 at the start to 0 at the end', () => {
    expect(remainingShare(endsAt, REST_SECONDS, START_MS)).toBe(1)
    expect(remainingShare(endsAt, REST_SECONDS, START_MS + (REST_SECONDS / 2) * 1000)).toBe(0.5)
    expect(remainingShare(endsAt, REST_SECONDS, endsAt)).toBe(0)
  })

  it('stays between 0 and 1 after an extension or past the end', () => {
    expect(remainingShare(extendedRest(endsAt), REST_SECONDS, START_MS)).toBe(1)
    expect(remainingShare(endsAt, REST_SECONDS, endsAt + 5000)).toBe(0)
  })
})

describe('formatSeconds', () => {
  it('shows minutes and two-digit seconds', () => {
    expect(formatSeconds(90)).toBe('1:30')
    expect(formatSeconds(65)).toBe('1:05')
    expect(formatSeconds(9)).toBe('0:09')
    expect(formatSeconds(0)).toBe('0:00')
  })
})
