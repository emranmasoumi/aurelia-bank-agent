import {
  BriefcaseBusiness,
  Clock3,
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
    iconStyle: 'bg-blue-50 text-[#0070AD]',
  },
  {
    key: 'underReview',
    label: 'Under Review',
    icon: Clock3,
    iconStyle: 'bg-cyan-50 text-[#12ABDB]',
  },
  {
    key: 'readyForDecision',
    label: 'Ready for Decision',
    icon: ShieldCheck,
    iconStyle: 'bg-emerald-50 text-emerald-600',
  },
] as const

export default function StatCards({ stats }: StatCardsProps) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
      {cards.map((card) => {
        const Icon = card.icon

        return (
          <div
            key={card.key}
            className="rounded-xl border border-slate-200/80 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md"
          >
            <div className="flex items-center justify-between">
              <span className="text-[12px] font-medium text-slate-500">
                {card.label}
              </span>
              <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${card.iconStyle}`}>
                <Icon size={19} strokeWidth={1.8} />
              </div>
            </div>

            <div className="mt-4 text-[29px] font-semibold tracking-tight text-[#102A43]">
              {stats[card.key].toLocaleString()}
            </div>
          </div>
        )
      })}
    </div>
  )
}
