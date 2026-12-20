import { describe, expect, it } from 'vitest'
import type { TrainingDay } from './api'
import { describeNextSession, nextSession, nextSessionAfterToday } from './schedule'

const tuesday: TrainingDay = { weekday: 2, start_time: '18:00:00', gym: 'Campus Gym' }
const friday: TrainingDay = { weekday: 5, start_time: '07:30:00', gym: 'City Fitness' }
const sunday: TrainingDay = { weekday: 7, start_time: '10:00:00', gym: 'Campus Gym' }

// Local dates: 2026-12-21 is a Monday.
const monday = new Date(2026, 11, 21, 9, 0)
const tuesdayEvening = new Date(2026, 11, 22, 21, 0)
const saturday = new Date(2026, 11, 26, 12, 0)

describe('nextSession', () => {
  it('is null without a schedule', () => {
    expect(nextSession([], monday)).toBeNull()
  })

  it('is the next training day later in the week', () => {
    expect(nextSession([tuesday, friday], monday)).toEqual({ day: tuesday, isToday: false })
  })

  it('is today on a training day, even after its start time', () => {
    expect(nextSession([tuesday, friday], tuesdayEvening)).toEqual({ day: tuesday, isToday: true })
  })

  it('wraps around to next week', () => {
    expect(nextSession([tuesday, friday], saturday)).toEqual({ day: tuesday, isToday: false })
  })

  it('treats Sunday as day 7', () => {
    expect(nextSession([sunday], saturday)).toEqual({ day: sunday, isToday: false })
    expect(nextSession([sunday], new Date(2026, 11, 27, 8, 0))).toEqual({
      day: sunday,
      isToday: true,
    })
  })
})

describe('nextSessionAfterToday', () => {
  it('skips today, even on a training day', () => {
    expect(nextSessionAfterToday([tuesday, friday], tuesdayEvening)).toEqual({
      day: friday,
      isToday: false,
    })
  })

  it('is the same weekday next week when that is the only training day', () => {
    expect(nextSessionAfterToday([tuesday], tuesdayEvening)).toEqual({
      day: tuesday,
      isToday: false,
    })
  })

  it('is null without a schedule', () => {
    expect(nextSessionAfterToday([], tuesdayEvening)).toBeNull()
  })
})

describe('describeNextSession', () => {
  it('names the weekday, time and gym', () => {
    expect(describeNextSession({ day: tuesday, isToday: false })).toBe(
      'Next: Tue 18:00 at Campus Gym',
    )
  })

  it('says Today on a training day', () => {
    expect(describeNextSession({ day: friday, isToday: true })).toBe(
      'Next: Today 07:30 at City Fitness',
    )
  })
})
