import type { MuscleStatus } from '../api'
import { describeRecovery, describeVolume, muscleName, volumeLevel } from '../muscles'

// Front and back outline of a body; each of the 13 muscle groups is one or two shapes, coloured
// by this week's volume against the target (the `level-*` classes in index.css). A group that is
// still recovering gets a dashed outline. Tapping a group selects it.

type Shape =
  | { kind: 'ellipse'; cx: number; cy: number; rx: number; ry: number }
  | { kind: 'rect'; x: number; y: number; width: number; height: number; r: number }

const mirrored = (cx: number, cy: number, rx: number, ry: number): Shape[] => [
  { kind: 'ellipse', cx, cy, rx, ry },
  { kind: 'ellipse', cx: 200 - cx, cy, rx, ry },
]

// Coordinates in a 200 x 420 view per figure; the figure is symmetric about x = 100.
const FRONT: Record<string, Shape[]> = {
  'front-delts': mirrored(68, 84, 13, 11),
  'side-delts': mirrored(52, 92, 8, 13),
  chest: mirrored(83, 108, 17, 14),
  biceps: mirrored(52, 132, 9, 20),
  abs: [{ kind: 'rect', x: 86, y: 126, width: 28, height: 62, r: 9 }],
  quadriceps: mirrored(85, 258, 14, 44),
}

const BACK: Record<string, Shape[]> = {
  'rear-delts': mirrored(66, 86, 13, 11),
  'upper-back': [{ kind: 'rect', x: 80, y: 78, width: 40, height: 34, r: 10 }],
  lats: mirrored(82, 136, 13, 26),
  triceps: mirrored(52, 132, 9, 20),
  glutes: mirrored(88, 206, 13, 15),
  hamstrings: mirrored(86, 262, 12, 38),
  calves: mirrored(87, 336, 9, 26),
}

type Props = {
  muscles: MuscleStatus[]
  selected: string | null
  onSelect: (group: string) => void
}

export default function BodyMap({ muscles, selected, onSelect }: Props) {
  const byGroup = new Map(muscles.map((muscle) => [muscle.group, muscle]))
  return (
    <div className="body-map">
      <Figure title="Front" shapes={FRONT} byGroup={byGroup} selected={selected} onSelect={onSelect} />
      <Figure title="Back" shapes={BACK} byGroup={byGroup} selected={selected} onSelect={onSelect} />
    </div>
  )
}

type FigureProps = {
  title: string
  shapes: Record<string, Shape[]>
  byGroup: Map<string, MuscleStatus>
} & Omit<Props, 'muscles'>

function Figure({ title, shapes, byGroup, selected, onSelect }: FigureProps) {
  return (
    <figure>
      <svg viewBox="0 0 200 420" role="group" aria-label={`Muscles, ${title.toLowerCase()} view`}>
        <Silhouette />
        {Object.entries(shapes).map(([group, parts]) => {
          const status = byGroup.get(group)
          if (!status) return null
          const classes = [
            'muscle',
            `level-${volumeLevel(status)}`,
            status.recovered ? '' : 'recovering',
            selected === group ? 'selected' : '',
          ].join(' ')
          const label = `${muscleName(group)}: ${describeVolume(status)}, ${describeRecovery(status)}`
          return (
            <g
              key={group}
              className={classes}
              role="button"
              tabIndex={0}
              aria-label={label}
              aria-pressed={selected === group}
              onClick={() => onSelect(group)}
              onKeyDown={(event) => {
                if (event.key === 'Enter' || event.key === ' ') {
                  event.preventDefault()
                  onSelect(group)
                }
              }}
            >
              <title>{label}</title>
              {parts.map((part, index) => (
                <ShapeElement key={index} shape={part} />
              ))}
            </g>
          )
        })}
      </svg>
      <figcaption>{title}</figcaption>
    </figure>
  )
}

function ShapeElement({ shape }: { shape: Shape }) {
  if (shape.kind === 'ellipse') {
    return <ellipse cx={shape.cx} cy={shape.cy} rx={shape.rx} ry={shape.ry} />
  }
  return <rect x={shape.x} y={shape.y} width={shape.width} height={shape.height} rx={shape.r} />
}

// The body behind the muscles: head, torso, arms and legs as plain rounded shapes.
function Silhouette() {
  return (
    <g className="silhouette" aria-hidden="true">
      <circle cx="100" cy="34" r="20" />
      <rect x="92" y="52" width="16" height="16" rx="4" />
      <rect x="58" y="70" width="84" height="130" rx="26" />
      <rect x="40" y="78" width="22" height="120" rx="11" />
      <rect x="138" y="78" width="22" height="120" rx="11" />
      <rect x="40" y="196" width="18" height="44" rx="9" />
      <rect x="142" y="196" width="18" height="44" rx="9" />
      <rect x="70" y="188" width="60" height="40" rx="16" />
      <rect x="70" y="210" width="29" height="190" rx="14" />
      <rect x="101" y="210" width="29" height="190" rx="14" />
    </g>
  )
}
