import { CAP, WORDS } from '../lib/psLogotype'
import { cn } from '../lib/cn'

// The PS Store's platform tag, ported from the PS5 app (native/ui/PlatformBadge.jsx):
// PS5 white with dark type, PS4 dark with white type and outline, both editions joined
// in one tag split by a slanted cut. Units are logical px.
const H = 18, W = 44, SLANT = 5, GAP = 2, R = 2.5
// The logotype's cap height in the tag, in logical px.
const TYPE = 6.5
const STYLE = {
  ps5: { fill: '#ffffff', ink: '#000000', edge: 'none' },
  ps4: { fill: '#000000b3', ink: '#ffffff', edge: '#ffffff' },
} as const

// One segment between two edges, each either the tag's rounded end or a slanted cut at `cut`.
function segment(i: number, count: number) {
  const left = i === 0 ? null : i * W + GAP / 2, right = i === count - 1 ? null : (i + 1) * W - GAP / 2
  const top = right == null
    ? `L${count * W - R} 0A${R} ${R} 0 0 1 ${count * W} ${R}L${count * W} ${H - R}A${R} ${R} 0 0 1 ${count * W - R} ${H}`
    : `L${right + SLANT / 2} 0L${right - SLANT / 2} ${H}`
  const start = left == null ? `M0 ${R}A${R} ${R} 0 0 1 ${R} 0` : `M${left + SLANT / 2} 0`
  const end = left == null ? `L${R} ${H}A${R} ${R} 0 0 1 0 ${H - R}Z` : `L${left - SLANT / 2} ${H}Z`
  return start + top + end
}

export function PlatformBadge({ platforms, className }: { platforms: string[]; className?: string }) {
  const order = [...platforms].sort().reverse()
  const width = order.length * W
  return (
    <svg width={width} height={H} viewBox={`0 0 ${width} ${H}`} className={cn(className)} aria-hidden>
      {order.map((platform, i) => {
        const { fill, ink, edge } = STYLE[platform as keyof typeof STYLE]
        const word = WORDS[platform as keyof typeof WORDS], scale = TYPE / CAP
        const x = i * W + (W - (word.right - word.left) * scale) / 2 - word.left * scale
        return [
          <path key={`${platform}-box`} d={segment(i, order.length)} fill={fill} stroke={edge} strokeWidth={1} />,
          <g key={`${platform}-text`} transform={`translate(${x} ${(H - TYPE) / 2}) scale(${scale})`}>
            <path d={word.d} fill={ink} />
          </g>,
        ]
      })}
    </svg>
  )
}
