import { describe, expect, it } from 'vitest'
import type { Level, MuscleStats } from './api'
import {
  buildFactor,
  characterTier,
  characterTitle,
  describeFatigue,
  describeXp,
  levelProgressPercent,
  strongestFirst,
} from './character'

const level = (n: number, current: number, start: number, next: number): Level => ({
  level: n,
  current,
  level_start: start,
  next_level_start: next,
})

const muscle = (group: string, n: number, total_sets = 0): MuscleStats => ({
  group,
  total_sets,
  level: level(n, total_sets, 0, 5),
  fatigue_percent: 0,
})

describe('levelProgressPercent', () => {
  it('is how far the current amount is between this level and the next', () => {
    expect(levelProgressPercent(level(2, 250, 100, 400))).toBe(50)
  })

  it('is 0 at the start of a level', () => {
    expect(levelProgressPercent(level(1, 0, 0, 100))).toBe(0)
  })
})

describe('characterTitle', () => {
  it.each([
    [1, 'Newcomer'],
    [2, 'Newcomer'],
    [3, 'Regular'],
    [6, 'Athlete'],
    [12, 'Veteran'],
    [20, 'Champion'],
  ])('level %i is %s', (n, title) => {
    expect(characterTitle(n)).toBe(title)
  })

  it('moves to a new tier with each title', () => {
    expect([1, 3, 6, 10, 15].map(characterTier)).toEqual([1, 2, 3, 4, 5])
  })
})

describe('buildFactor', () => {
  it('is 0 for an untrained character', () => {
    expect(buildFactor([muscle('chest', 1), muscle('abs', 1)])).toBe(0)
  })

  it('grows with the average muscle level and stops at 1', () => {
    expect(buildFactor([muscle('chest', 3), muscle('abs', 3)])).toBeCloseTo(0.4)
    expect(buildFactor([muscle('chest', 9), muscle('abs', 9)])).toBe(1)
  })
})

describe('strongestFirst', () => {
  it('orders by level, then by sets', () => {
    const order = strongestFirst([muscle('abs', 1), muscle('chest', 3, 20), muscle('lats', 3, 25)])

    expect(order.map((m) => m.group)).toEqual(['lats', 'chest', 'abs'])
  })
})

describe('describeXp and describeFatigue', () => {
  it('says the XP needed for the next level', () => {
    expect(describeXp(level(4, 1240, 900, 1600))).toBe('1240 / 1600 XP to level 5')
  })

  it('says how tired a muscle group is', () => {
    expect(describeFatigue(0)).toBe('Fresh')
    expect(describeFatigue(60)).toBe('Tired: 60%')
  })
})
