import {
  Activity,
  CheckCircle2,
  Clock3,
  LoaderCircle,
  Sparkles,
} from 'lucide-react'
import type { AgentActivityItem } from '../../types/dashboard'

interface AgentActivityProps {
  activities: AgentActivityItem[]
}

export default function AgentActivity({
  activities,
}: AgentActivityProps) {
  return (
    <section className="rounded-xl border border-slate-200/80 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-sm font-semibold text-[#102A43]">
            Agent Activity
          </h2>
          <p className="mt-1 text-[11px] text-slate-400">
            Recent AI workflow events
          </p>
        </div>

        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-50 text-[#0070AD]">
          <Sparkles size={18} />
        </div>
      </div>

      <div className="mt-5 space-y-5">
        {activities.map((activity, index) => {
          const Icon =
            activity.status === 'completed'
              ? CheckCircle2
              : activity.status === 'running'
                ? LoaderCircle
                : Clock3

          const color =
            activity.status === 'completed'
              ? 'text-emerald-500'
              : activity.status === 'running'
                ? 'text-[#0070AD]'
                : 'text-orange-500'

          return (
            <div key={activity.id} className="relative flex gap-3">
              {index !== activities.length - 1 && (
                <div className="absolute left-[10px] top-7 h-[calc(100%+4px)] w-px bg-slate-100" />
              )}

              <div className={`relative z-10 mt-0.5 flex h-[22px] w-[22px] shrink-0 items-center justify-center rounded-full bg-slate-50 ${color}`}>
                <Icon size={14} className={activity.status === 'running' ? 'animate-spin' : ''} />
              </div>

              <div className="min-w-0 flex-1">
                <div className="text-xs font-medium text-slate-700">
                  {activity.title}
                </div>
                <p className="mt-1 text-[11px] leading-relaxed text-slate-400">
                  {activity.description}
                </p>
                <span className="mt-1.5 block text-[10px] text-slate-400">
                  {activity.timestamp}
                </span>
              </div>
            </div>
          )
        })}
      </div>

      <button className="mt-5 flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 py-2.5 text-xs font-medium text-slate-600 transition hover:border-[#0070AD] hover:text-[#0070AD]">
        <Activity size={14} />
        View agent execution trace
      </button>
    </section>
  )
}
