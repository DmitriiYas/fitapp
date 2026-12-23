// The character's figure (KAN-29). Its look follows progress: the shoulders, arms and legs fill
// out with the average muscle level (`build`, 0 to 1), and the outfit changes with each title
// (`tier`, 1 to 5). Drawn fresh as plain shapes.

type Props = {
  build: number
  tier: number
  level: number
}

const OUTFITS = ['#9aa5b1', '#4f86c6', '#2e7d32', '#7b4bb7', '#c98a00']

export default function Avatar({ build, tier, level }: Props) {
  const outfit = OUTFITS[Math.min(Math.max(tier, 1), OUTFITS.length) - 1]
  const shoulder = 30 + 14 * build // half the shoulder width
  const waist = 20 + 4 * build
  const arm = 8 + 6 * build // arm thickness
  const leg = 11 + 5 * build
  const torso = `M${60 - shoulder},62 L${60 + shoulder},62 L${60 + waist},128 L${60 - waist},128 Z`

  return (
    <svg className="avatar" viewBox="0 0 120 220" role="img" aria-label={`Your character, level ${level}`}>
      {tier >= 5 && <circle className="avatar-glow" cx={60} cy={110} r={58} />}
      <circle className="avatar-skin" cx={60} cy={34} r={17} />
      {tier >= 4 && <rect x={43} y={24} width={34} height={6} rx={3} fill={outfit} />}
      <rect className="avatar-skin" x={54} y={48} width={12} height={16} rx={4} />
      <rect
        className="avatar-skin"
        x={60 - shoulder - arm + 2}
        y={64}
        width={arm}
        height={62}
        rx={arm / 2}
      />
      <rect className="avatar-skin" x={60 + shoulder - 2} y={64} width={arm} height={62} rx={arm / 2} />
      <path d={torso} fill={outfit} />
      <circle cx={60 - shoulder + 2} cy={68} r={arm / 2 + 3} fill={outfit} />
      <circle cx={60 + shoulder - 2} cy={68} r={arm / 2 + 3} fill={outfit} />
      <rect x={60 - waist} y={126} width={waist * 2} height={22} rx={4} fill="#3d4652" />
      <rect className="avatar-skin" x={60 - leg - 3} y={146} width={leg} height={62} rx={leg / 2} />
      <rect className="avatar-skin" x={63} y={146} width={leg} height={62} rx={leg / 2} />
      <circle cx={60} cy={92} r={11} fill="#fff" opacity={0.9} />
      <text x={60} y={96} textAnchor="middle" className="avatar-level">
        {level}
      </text>
    </svg>
  )
}
