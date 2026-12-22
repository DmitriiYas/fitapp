import { useEffect, useState } from 'react'
import { fetchCharacter, type Character } from '../api'
import Avatar from '../components/Avatar'
import {
  buildFactor,
  characterTier,
  characterTitle,
  describeFatigue,
  describeXp,
  levelProgressPercent,
  strongestFirst,
} from '../character'
import { muscleName } from '../muscles'

type Props = {
  onBack: () => void
}

type Loaded = { state: 'loading' } | { state: 'error' } | { state: 'ready'; character: Character }

// The character (KAN-29): level, XP, a level per muscle group and strength per exercise, all
// from the user's own log. Reached from home only; never a required step.
export default function CharacterScreen({ onBack }: Props) {
  const [loaded, setLoaded] = useState<Loaded>({ state: 'loading' })

  useEffect(() => {
    let mounted = true
    fetchCharacter()
      .then((character) => {
        if (mounted) setLoaded({ state: 'ready', character })
      })
      .catch(() => {
        if (mounted) setLoaded({ state: 'error' })
      })
    return () => {
      mounted = false
    }
  }, [])

  return (
    <main className="screen">
      <h1>Your character</h1>
      <CharacterBody loaded={loaded} />
      <button type="button" className="secondary" onClick={onBack}>
        Back
      </button>
    </main>
  )
}

function CharacterBody({ loaded }: { loaded: Loaded }) {
  if (loaded.state === 'loading') return <p>Loading your character…</p>
  if (loaded.state === 'error') {
    return (
      <p className="error" role="alert">
        Could not load your character.
      </p>
    )
  }
  const { character } = loaded
  const level = character.level.level
  return (
    <>
      <section className="plan character-card" aria-label="Level and XP">
        <Avatar build={buildFactor(character.muscles)} tier={characterTier(level)} level={level} />
        <div className="character-level">
          <p className="character-title">
            Level {level} · {characterTitle(level)}
          </p>
          <Bar percent={levelProgressPercent(character.level)} label="XP to the next level" />
          <p className="muted">{describeXp(character.level)}</p>
          <p className="muted">{character.xp} XP in total</p>
        </div>
      </section>

      <section className="plan" aria-label="Muscle levels">
        <h2>Muscle levels</h2>
        <ul className="stat-list">
          {strongestFirst(character.muscles).map((muscle) => (
            <li key={muscle.group}>
              <div className="stat-row">
                <strong>{muscleName(muscle.group)}</strong>
                <span>Level {muscle.level.level}</span>
              </div>
              <Bar
                percent={levelProgressPercent(muscle.level)}
                label={`${muscleName(muscle.group)} to level ${muscle.level.level + 1}`}
              />
              <span className="muted">
                {Math.round(muscle.total_sets * 10) / 10} sets · {describeFatigue(muscle.fatigue_percent)}
              </span>
            </li>
          ))}
        </ul>
      </section>

      <section className="plan" aria-label="Strength">
        <h2>Strength</h2>
        {character.strength.length === 0 ? (
          <p className="muted">Log a set to see your strength.</p>
        ) : (
          <ul className="stat-list">
            {character.strength.map((item) => (
              <li key={item.exercise_id} className="stat-row">
                <strong>{item.exercise_name}</strong>
                <span>{item.one_rep_max_kg} kg one-rep max (estimated)</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  )
}

function Bar({ percent, label }: { percent: number; label: string }) {
  return (
    <div
      className="bar"
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={percent}
    >
      <div className="bar-fill" style={{ width: `${percent}%` }} />
    </div>
  )
}
