import { useEffect, useState } from 'react'
import { fetchMuscles, type MuscleStatus } from '../api'
import BodyMap from '../components/BodyMap'
import {
  LEVEL_NAMES,
  describeRecovery,
  describeVolume,
  muscleName,
  volumeLevel,
  type VolumeLevel,
} from '../muscles'

type Props = {
  onBack: () => void
}

type Loaded = { state: 'loading' } | { state: 'error' } | { state: 'ready'; muscles: MuscleStatus[] }

const LEVELS: VolumeLevel[] = ['none', 'low', 'half', 'done']

// This week's training per muscle group on a body map (KAN-10), from KAN-44's numbers.
// Nothing to work out or choose: tapping a group only shows its numbers.
export default function MusclesScreen({ onBack }: Props) {
  const [loaded, setLoaded] = useState<Loaded>({ state: 'loading' })
  const [selected, setSelected] = useState<string | null>(null)

  useEffect(() => {
    let mounted = true
    fetchMuscles()
      .then((muscles) => {
        if (mounted) setLoaded({ state: 'ready', muscles })
      })
      .catch(() => {
        if (mounted) setLoaded({ state: 'error' })
      })
    return () => {
      mounted = false
    }
  }, [])

  const chosen =
    loaded.state === 'ready' ? loaded.muscles.find((muscle) => muscle.group === selected) : undefined

  return (
    <main className="screen">
      <h1>Your muscles this week</h1>
      {loaded.state === 'loading' && <p>Loading…</p>}
      {loaded.state === 'error' && (
        <p className="error" role="alert">
          Could not load your muscles.
        </p>
      )}
      {loaded.state === 'ready' && (
        <>
          <BodyMap muscles={loaded.muscles} selected={selected} onSelect={setSelected} />
          <section className="plan muscle-detail" aria-live="polite">
            {chosen ? (
              <>
                <p className="plan-when">{muscleName(chosen.group)}</p>
                <p>{describeVolume(chosen)}</p>
                <p>{describeRecovery(chosen)}</p>
              </>
            ) : (
              <p className="hint">Tap a muscle to see its sets and recovery.</p>
            )}
          </section>
          <ul className="legend" aria-label="Colours">
            {LEVELS.map((level) => (
              <li key={level}>
                <span className={`swatch level-${level}`} aria-hidden="true" />
                {LEVEL_NAMES[level]}
              </li>
            ))}
            <li>
              <span className="swatch recovering" aria-hidden="true" />
              Dashed outline: still recovering
            </li>
          </ul>
          <ul className="muscle-list" aria-label="All muscle groups">
            {loaded.muscles.map((muscle) => (
              <li key={muscle.group}>
                <span className={`swatch level-${volumeLevel(muscle)}`} aria-hidden="true" />
                <strong>{muscleName(muscle.group)}</strong>
                <span>
                  {describeVolume(muscle)} · {describeRecovery(muscle)}
                </span>
              </li>
            ))}
          </ul>
        </>
      )}
      <button type="button" className="secondary" onClick={onBack}>
        Back
      </button>
    </main>
  )
}
