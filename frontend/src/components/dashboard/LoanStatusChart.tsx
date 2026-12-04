import type { LoanStatusSegment } from '../../types/dashboard'

interface LoanStatusChartProps {
  segments: LoanStatusSegment[]
}

export default function LoanStatusChart({
  segments,
}: LoanStatusChartProps) {
  const total = segments.reduce((sum, item) => sum + item.count, 0)
  const radius = 65
  const circumference = 2 * Math.PI * radius

  const chartSegments = segments.reduce<
    { segment: LoanStatusSegment; length: number; offset: number }[]
  >((acc, segment) => {
    const length =
      total > 0 ? (segment.count / total) * circumference : 0

    const offset =
      acc.length > 0
        ? acc[acc.length - 1].offset + acc[acc.length - 1].length
        : 0

    return [...acc, { segment, length, offset }]
  }, [])

  return (
    <section className="rounded-xl border border-slate-200/80 bg-white p-5 shadow-sm">
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-sm font-semibold text-[#102A43]">
            Application Overview
          </h2>
          <p className="mt-1 text-[11px] text-slate-400">
            Distribution by current status
          </p>
        </div>
        <span className="rounded-md bg-slate-50 px-2.5 py-1 text-[10px] text-slate-500">
          All time
        </span>
      </div>

      <div className="mt-5 flex flex-col items-center gap-7 sm:flex-row">
        <div className="relative h-[180px] w-[180px] shrink-0">
          <svg viewBox="0 0 180 180" className="-rotate-90">
            <circle
              cx="90"
              cy="90"
              r={radius}
              fill="none"
              stroke="#F1F5F9"
              strokeWidth="17"
            />

            {chartSegments.map(({ segment, length, offset }) => (
              <circle
                key={segment.label}
                cx="90"
                cy="90"
                r={radius}
                fill="none"
                stroke={segment.color}
                strokeWidth="17"
                strokeDasharray={`${length} ${circumference - length}`}
                strokeDashoffset={-offset}
                strokeLinecap="butt"
              />
            ))}
          </svg>

          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-[29px] font-semibold text-[#102A43]">
              {total}
            </span>
            <span className="text-[10px] text-slate-400">
              Applications
            </span>
          </div>
        </div>

        <div className="w-full space-y-4">
          {segments.map((segment) => (
            <div key={segment.label}>
              <div className="mb-1.5 flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span
                    className="h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: segment.color }}
                  />
                  <span className="text-[11px] text-slate-600">
                    {segment.label}
                  </span>
                </div>
                <span className="text-xs font-semibold text-[#102A43]">
                  {segment.count}
                </span>
              </div>
              <div className="h-1.5 overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full"
                  style={{
                    width: `${(segment.count / total) * 100}%`,
                    backgroundColor: segment.color,
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
