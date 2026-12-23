import type { ProgressPoint } from '../progress'
import { shortDate } from '../progress'

// Drawing size in SVG units; the chart scales to the width of its container.
const WIDTH = 320
const HEIGHT = 180
const PAD = { top: 16, right: 12, bottom: 28, left: 40 }

type Props = {
  exerciseName: string
  points: ProgressPoint[]
}

// Two lines over time: the heaviest weight of each workout, and the estimated one-rep max.
export default function ProgressChart({ exerciseName, points }: Props) {
  if (points.length === 0) return null
  const values = points.flatMap((point) => [point.topWeightKg, point.oneRepMaxKg])
  const low = Math.floor(Math.min(...values) / 10) * 10
  const high = Math.max(Math.ceil(Math.max(...values) / 10) * 10, low + 10)
  const plotWidth = WIDTH - PAD.left - PAD.right
  const plotHeight = HEIGHT - PAD.top - PAD.bottom
  const x = (index: number) =>
    PAD.left + (points.length === 1 ? plotWidth / 2 : (index * plotWidth) / (points.length - 1))
  const y = (kg: number) => PAD.top + plotHeight - ((kg - low) * plotHeight) / (high - low)
  const line = (pick: (point: ProgressPoint) => number) =>
    points.map((point, index) => `${index === 0 ? 'M' : 'L'}${x(index)},${y(pick(point))}`).join(' ')
  const first = points[0]
  const last = points[points.length - 1]

  return (
    <figure className="progress-chart">
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        role="img"
        aria-label={`${exerciseName}: top weight from ${first.topWeightKg} kg to ${last.topWeightKg} kg, estimated one-rep max from ${first.oneRepMaxKg} kg to ${last.oneRepMaxKg} kg`}
      >
        {[low, (low + high) / 2, high].map((kg) => (
          <g key={kg} className="grid">
            <line x1={PAD.left} x2={WIDTH - PAD.right} y1={y(kg)} y2={y(kg)} />
            <text x={PAD.left - 6} y={y(kg) + 4} textAnchor="end">
              {kg}
            </text>
          </g>
        ))}
        <text className="axis-label" x={PAD.left} y={HEIGHT - 8}>
          {shortDate(first.date)}
        </text>
        <text className="axis-label" x={WIDTH - PAD.right} y={HEIGHT - 8} textAnchor="end">
          {shortDate(last.date)}
        </text>
        <path className="series one-rep-max" d={line((point) => point.oneRepMaxKg)} />
        <path className="series top-weight" d={line((point) => point.topWeightKg)} />
        {points.map((point, index) => (
          <circle
            key={point.date}
            className="series-dot"
            cx={x(index)}
            cy={y(point.topWeightKg)}
            r={3}
          />
        ))}
      </svg>
      <figcaption className="chart-legend">
        <span className="key top-weight">Top weight (kg)</span>
        <span className="key one-rep-max">Estimated one-rep max (kg)</span>
      </figcaption>
    </figure>
  )
}
