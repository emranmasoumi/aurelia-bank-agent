import {
  ArrowDownRight,
  ArrowUpRight,
  BriefcaseBusiness,
  Clock3,
  FileWarning,
  ShieldCheck,
} from 'lucide-react'
import type { DashboardStats } from '../../types/dashboard'

interface StatCardsProps {
  stats: DashboardStats
}

const cards = [
  {
    key: 'totalApplications',
    label: 'Total Applications',
    icon: BriefcaseBusiness,
    color: 'blue',
    change: '+12.8%',
    trend: 'up',
    description: 'vs. last month',
  },
  {
    key: 'underReview',
    label: 'Under Review',
    icon: Clock3,
    color: 'cyan',
    change: '+8.2%',
    trend: 'up',
    description: 'vs. last month',
  },
  {
    key: 'pendingDocuments',
    label: 'Pending Documents',
    icon: FileWarning,
    color: 'orange',
    change: '-4.5%',
    trend: 'down',
    description: 'vs. last month',
  },
  {
    key: 'readyForDecision',
    label: 'Ready for Decision',
    icon: ShieldCheck,
    color: 'green',
    change: '+16.3%',
    trend: 'up',
    description: 'vs. last month',
  },
] as const

const iconStyles = {
  blue: 'bg-blue-50 text-[#0070AD]',
  cyan: 'bg-cyan-50 text-[#12ABDB]',
  orange: 'bg-orange-50 text-orange-600',
  green: 'bg-emerald-50 text-emerald-600',
}

export default function StatCards({ stats }: StatCardsProps) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {cards.map((card) => {
        const Icon = card.icon
        const TrendIcon =
          card.trend === 'up' ? ArrowUpRight : ArrowDownRight

        return (
          <div
            key={card.key}
            className="rounded-xl border border-slate-200/80 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md"
          >
            <div className="flex items-center justify-between">
              <span className="text-[12px] font-medium text-slate-500">
                {card.label}
              </span>
              <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${iconStyles[card.color]}`}>
                <Icon size={19} strokeWidth={1.8} />
              </div>
            </div>

            <div className="mt-4 flex items-end justify-between">
              <div className="text-[29px] font-semibold tracking-tight text-[#102A43]">
                {stats[card.key].toLocaleString()}
              </div>
              <div className="mb-1 flex items-center gap-1">
                <TrendIcon
                  size={14}
                  className={card.trend === 'up' ? 'text-emerald-600' : 'text-red-500'}
                />
                <span className={`text-[11px] font-semibold ${card.trend === 'up' ? 'text-emerald-600' : 'text-red-500'}`}>
                  {card.change}
                </span>
              </div>
            </div>

            <div className="mt-2 text-[11px] text-slate-400">
              {card.description}
            </div>
          </div>
        )
      })}
    </div>
  )
}
