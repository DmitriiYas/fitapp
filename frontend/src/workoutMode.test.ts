import { describe, expect, it } from 'vitest'
import type { LoggedSet, PlannedExercise, SetRating, Workout } from './api'
import { currentStep, nextSetWeight, progress, withLoggedSet } from './workoutMode'

const planned = (id: number, position: number, weight_kg: number, logged: LoggedSet[] = []) =>
  ({
    id,
    position,
    exercise_id: `exercise-${id}`,
    exercise_name: `Exercise ${id}`,
    sets: 3,
    target_reps: 12,
    weight_kg,
    weight_step_kg: 5,
    explanation: '',
    logged_sets: logged,
  }) satisfies PlannedExercise

const done = (plannedId: number, weight_kg: number, rating: SetRating | null = null): LoggedSet => ({
  id: Math.random(),
  client_id: crypto.randomUUID(),
  planned_exercise_id: plannedId,
  exercise_id: `exercise-${plannedId}`,
  weight_kg,
  reps: 12,
  rating,
  performed_at: '2026-12-21T15:00:00Z',
})

const workout = (...exercises: PlannedExercise[]): Workout => ({
  id: 1,
  planned_for: '2026-12-21T15:00:00Z',
  status: 'planned',
  started_at: null,
  finished_at: null,
  exercises,
})

describe('nextSetWeight', () => {
  it('adds one step after "too easy"', () => {
    expect(nextSetWeight(40, 5, 'too_easy')).toBe(45)
  })

  it('takes one step off after "too hard"', () => {
    expect(nextSetWeight(40, 5, 'too_hard')).toBe(35)
  })

  it('keeps the weight without a rating', () => {
    expect(nextSetWeight(40, 5, null)).toBe(40)
  })

  it('never goes below zero', () => {
    expect(nextSetWeight(2, 5, 'too_hard')).toBe(0)
  })

  it('keeps weights to two decimals', () => {
    expect(nextSetWeight(22.5, 2.5, 'too_easy')).toBe(25)
  })
})

describe('currentStep', () => {
  it('starts with the first set of the first exercise at the planned weight', () => {
    const step = currentStep(workout(planned(1, 1, 40), planned(2, 2, 20)))
    expect(step).toMatchObject({ setNumber: 1, weightKg: 40 })
    expect(step?.exercise.id).toBe(1)
  })

  it('follows exercise positions, not the order the server listed them', () => {
    const step = currentStep(workout(planned(2, 2, 20), planned(1, 1, 40)))
    expect(step?.exercise.id).toBe(1)
  })

  it('carries on after the sets already done', () => {
    const step = currentStep(workout(planned(1, 1, 40, [done(1, 40), done(1, 40)])))
    expect(step).toMatchObject({ setNumber: 3, weightKg: 40 })
  })

  it('moves the next set one step up after a set rated too easy', () => {
    const step = currentStep(workout(planned(1, 1, 40, [done(1, 40, 'too_easy')])))
    expect(step?.weightKg).toBe(45)
  })

  it('moves the next set one step down after a set rated too hard', () => {
    const step = currentStep(workout(planned(1, 1, 40, [done(1, 40, 'too_hard')])))
    expect(step?.weightKg).toBe(35)
  })

  it('goes on to the next exercise at its own planned weight', () => {
    const first = planned(1, 1, 40, [done(1, 40), done(1, 40), done(1, 40, 'too_easy')])
    const step = currentStep(workout(first, planned(2, 2, 20)))
    expect(step).toMatchObject({ setNumber: 1, weightKg: 20 })
    expect(step?.exercise.id).toBe(2)
  })

  it('is null once every set is done', () => {
    const all = planned(1, 1, 40, [done(1, 40), done(1, 40), done(1, 40)])
    expect(currentStep(workout(all))).toBeNull()
  })
})

describe('progress', () => {
  it('counts the sets done out of all planned sets', () => {
    expect(progress(workout(planned(1, 1, 40, [done(1, 40)]), planned(2, 2, 20)))).toEqual({
      done: 1,
      total: 6,
    })
  })
})

describe('withLoggedSet', () => {
  it('adds the set to its exercise and leaves the original untouched', () => {
    const before = workout(planned(1, 1, 40), planned(2, 2, 20))
    const after = withLoggedSet(before, done(2, 20))
    expect(after.exercises[1].logged_sets).toHaveLength(1)
    expect(after.exercises[0].logged_sets).toHaveLength(0)
    expect(before.exercises[1].logged_sets).toHaveLength(0)
  })
})
