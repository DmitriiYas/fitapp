import { describe, expect, it } from 'vitest'
import type { DoneSet } from './api'
import { describeSets, describeTotals, describeXp, groupByExercise } from './summary'

const legPress = (weight_kg: number, reps: number): DoneSet => ({
  exercise_id: 'leg-press',
  exercise_name: 'Leg press',
  weight_kg,
  reps,
})
const chestPress = (weight_kg: number, reps: number): DoneSet => ({
  exercise_id: 'chest-press',
  exercise_name: 'Chest press machine',
  weight_kg,
  reps,
})

describe('groupByExercise', () => {
  it('is empty when no set was done', () => {
    expect(groupByExercise([])).toEqual([])
  })

  it('groups sets under their exercise, in the order done', () => {
    const groups = groupByExercise([legPress(40, 12), legPress(35, 10), chestPress(22.5, 8)])

    expect(groups).toEqual([
      {
        exercise_id: 'leg-press',
        exercise_name: 'Leg press',
        sets: [
          { weight_kg: 40, reps: 12 },
          { weight_kg: 35, reps: 10 },
        ],
      },
      {
        exercise_id: 'chest-press',
        exercise_name: 'Chest press machine',
        sets: [{ weight_kg: 22.5, reps: 8 }],
      },
    ])
  })

  it('keeps an exercise in one group when its sets are not next to each other', () => {
    const groups = groupByExercise([legPress(40, 12), chestPress(20, 12), legPress(40, 11)])

    expect(groups.map((group) => group.exercise_id)).toEqual(['leg-press', 'chest-press'])
    expect(groups[0].sets).toHaveLength(2)
  })
})

describe('describeSets', () => {
  it('lists weight × reps', () => {
    expect(describeSets([{ weight_kg: 40, reps: 12 }, { weight_kg: 22.5, reps: 8 }])).toBe(
      '40 kg × 12, 22.5 kg × 8',
    )
  })
})

describe('describeTotals', () => {
  it('counts sets and kg', () => {
    expect(describeTotals(9, 3060)).toBe('9 sets · 3060 kg lifted')
  })

  it('says "1 set"', () => {
    expect(describeTotals(1, 480)).toBe('1 set · 480 kg lifted')
  })

  it('rounds floating-point noise', () => {
    expect(describeTotals(2, 0.1 + 0.2)).toBe('2 sets · 0.3 kg lifted')
  })
})

describe('describeXp', () => {
  it('gives 1 XP per 10 kg lifted', () => {
    expect(describeXp(3060)).toBe('+306 XP')
  })

  it('counts whole points only, rounding down', () => {
    expect(describeXp(99.5)).toBe('+9 XP')
  })

  it('gives nothing for an empty workout', () => {
    expect(describeXp(0)).toBe('+0 XP')
  })
})
