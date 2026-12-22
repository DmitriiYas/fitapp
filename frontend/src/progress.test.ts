import { describe, expect, it } from 'vitest'
import type { LoggedSet, PlannedExercise, Workout } from './api'
import { describeChange, estimateOneRepMax, progressByExercise, type ProgressPoint } from './progress'

const set = (weight_kg: number, reps: number): LoggedSet => ({
  id: 1,
  client_id: 'c',
  planned_exercise_id: 1,
  exercise_id: 'leg-press',
  weight_kg,
  reps,
  rating: null,
  performed_at: '2026-12-01T15:00:00Z',
})

const exercise = (exercise_id: string, logged_sets: LoggedSet[]): PlannedExercise => ({
  id: 1,
  position: 1,
  exercise_id,
  exercise_name: exercise_id === 'leg-press' ? 'Leg press' : 'Chest press machine',
  sets: 3,
  target_reps: 12,
  weight_kg: 40,
  weight_step_kg: 5,
  explanation: '',
  logged_sets,
})

const workout = (finished_at: string, exercises: PlannedExercise[]): Workout => ({
  id: 1,
  planned_for: finished_at,
  status: 'done',
  started_at: finished_at,
  finished_at,
  exercises,
})

const point = (date: string, topWeightKg: number): ProgressPoint => ({
  date,
  topWeightKg,
  oneRepMaxKg: 0,
})

describe('estimateOneRepMax', () => {
  it('is the weight itself for a single rep', () => {
    expect(estimateOneRepMax(100, 1)).toBe(100)
  })

  it('adds a thirtieth of the weight per rep', () => {
    expect(estimateOneRepMax(60, 12)).toBe(84)
  })

  it('is zero for no reps', () => {
    expect(estimateOneRepMax(60, 0)).toBe(0)
  })
})

describe('progressByExercise', () => {
  it('is empty with no history', () => {
    expect(progressByExercise([])).toEqual([])
  })

  it('gives one point per workout, oldest first, from the best set of the day', () => {
    const history = [
      workout('2026-12-08T16:00:00Z', [exercise('leg-press', [set(50, 12), set(50, 10)])]),
      workout('2026-12-01T16:00:00Z', [exercise('leg-press', [set(40, 12), set(45, 8)])]),
    ]

    const [legPress] = progressByExercise(history)

    expect(legPress.exercise_name).toBe('Leg press')
    expect(legPress.points).toEqual([
      { date: '2026-12-01T16:00:00Z', topWeightKg: 45, oneRepMaxKg: 57 },
      { date: '2026-12-08T16:00:00Z', topWeightKg: 50, oneRepMaxKg: 70 },
    ])
  })

  it('skips an exercise with no sets done that day', () => {
    const history = [
      workout('2026-12-01T16:00:00Z', [
        exercise('leg-press', [set(40, 12)]),
        exercise('chest-press', []),
      ]),
    ]

    expect(progressByExercise(history).map((progress) => progress.exercise_id)).toEqual([
      'leg-press',
    ])
  })
})

describe('describeChange', () => {
  it('is empty with fewer than two points', () => {
    expect(describeChange([point('2026-12-01T16:00:00Z', 40)], 'en-GB')).toBe('')
  })

  it('gives the gain in top weight since the first point', () => {
    const points = [point('2026-11-10T16:00:00Z', 40), point('2026-12-20T16:00:00Z', 100)]

    expect(describeChange(points, 'en-GB')).toBe('+60 kg since 10 Nov')
  })

  it('says when nothing changed', () => {
    const points = [point('2026-11-10T16:00:00Z', 40), point('2026-12-20T16:00:00Z', 40)]

    expect(describeChange(points, 'en-GB')).toBe('No change since 10 Nov')
  })
})
