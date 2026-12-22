import { describe, expect, it } from 'vitest'
import type { MuscleStatus } from './api'
import { describeRecovery, describeVolume, muscleName, volumeLevel } from './muscles'

const status = (weekly_sets: number, recovery_percent = 100): MuscleStatus => ({
  group: 'chest',
  weekly_sets,
  target_sets: 10,
  last_trained_at: null,
  recovery_percent,
  recovered: recovery_percent >= 100,
})

describe('volumeLevel', () => {
  it('is none without sets', () => expect(volumeLevel(status(0))).toBe('none'))
  it('is low under half the target', () => expect(volumeLevel(status(4.5))).toBe('low'))
  it('is half from half the target', () => expect(volumeLevel(status(5))).toBe('half'))
  it('is done at the target and above', () => {
    expect(volumeLevel(status(10))).toBe('done')
    expect(volumeLevel(status(14))).toBe('done')
  })
})

describe('describeVolume', () => {
  it('shows half sets from secondary muscles', () => {
    expect(describeVolume(status(6.5))).toBe('6.5 of 10 sets this week')
  })
})

describe('describeRecovery', () => {
  it('says recovered at 100%', () => expect(describeRecovery(status(3))).toBe('Recovered'))
  it('gives the percentage while recovering', () => {
    expect(describeRecovery(status(3, 60))).toBe('Recovering: 60%')
  })
})

describe('muscleName', () => {
  it('names a known group', () => expect(muscleName('upper-back')).toBe('Upper back'))
  it('falls back to the id for a new group', () => expect(muscleName('neck')).toBe('neck'))
})
