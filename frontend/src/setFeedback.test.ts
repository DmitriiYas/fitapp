import { describe, expect, it } from 'vitest'
import type { PlannedExercise } from './api'
import { lowerWeight, setToRecord } from './setFeedback'

const legPress: PlannedExercise = {
  id: 7,
  position: 1,
  exercise_id: 'leg-press',
  exercise_name: 'Leg press',
  sets: 3,
  target_reps: 12,
  weight_kg: 40,
  weight_step_kg: 5,
  explanation: '40 kg: first time, so it starts light.',
  logged_sets: [],
}

describe('lowerWeight', () => {
  it('takes one step off', () => {
    expect(lowerWeight(40, 5)).toBe(35)
  })

  it('stays exact with half-kilo steps', () => {
    expect(lowerWeight(22.5, 2.5)).toBe(20)
    expect(lowerWeight(0.3, 0.1)).toBe(0.2)
  })

  it('never goes below zero', () => {
    expect(lowerWeight(2.5, 5)).toBe(0)
    expect(lowerWeight(0, 5)).toBe(0)
  })
})

describe('setToRecord', () => {
  it('records the planned reps at the weight shown, without a rating', () => {
    expect(setToRecord(legPress, 'id-1', 40)).toEqual({
      client_id: 'id-1',
      planned_exercise_id: 7,
      weight_kg: 40,
      reps: 12,
    })
  })

  it('records a lowered weight', () => {
    expect(setToRecord(legPress, 'id-1', 35).weight_kg).toBe(35)
  })

  it('saves the rating with the set', () => {
    expect(setToRecord(legPress, 'id-1', 40, 'too_hard').rating).toBe('too_hard')
    expect(setToRecord(legPress, 'id-1', 40, 'too_easy').rating).toBe('too_easy')
  })
})
