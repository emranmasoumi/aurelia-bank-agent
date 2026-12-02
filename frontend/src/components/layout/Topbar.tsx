import {
  Bell,
  ChevronRight,
  HelpCircle,
  Search,
} from 'lucide-react'

interface TopbarProps {
  title: string
  subtitle: string
}

export default function Topbar({ title, subtitle }: TopbarProps) {
  return (
    <header className="sticky top-0 z-20 flex h-[76px] items-center justify-between border-b border-slate-200/80 bg-white/90 px-8 backdrop-blur-xl">
      <div>
        <div className="mb-1 flex items-center gap-2 text-[11px] text-slate-400">
          <span>Aurelia</span>
          <ChevronRight size={12} />
          <span className="font-medium text-slate-600">{title}</span>
        </div>
        <div className="text-sm text-slate-500">{subtitle}</div>
      </div>

      <div className="flex items-center gap-3">
        <div className="hidden h-10 w-64 items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 md:flex">
          <Search size={16} className="text-slate-400" />
          <input
            type="text"
            placeholder="Search anything..."
            className="w-full bg-transparent text-xs text-slate-700 outline-none placeholder:text-slate-400"
          />
          <kbd className="rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[10px] text-slate-400">
            /
          </kbd>
        </div>

        <button
          aria-label="Help"
          className="flex h-10 w-10 items-center justify-center rounded-lg text-slate-500 transition hover:bg-slate-100 hover:text-[#0070AD]"
        >
          <HelpCircle size={18} />
        </button>

        <button
          aria-label="Notifications"
          className="relative flex h-10 w-10 items-center justify-center rounded-lg text-slate-500 transition hover:bg-slate-100 hover:text-[#0070AD]"
        >
          <Bell size={18} />
          <span className="absolute right-2 top-2 h-2 w-2 rounded-full border-2 border-white bg-orange-500" />
        </button>

        <div className="ml-1 hidden h-9 w-px bg-slate-200 sm:block" />

        <div className="flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#E4F3FA] text-xs font-semibold text-[#0070AD]">
            EM
          </div>
          <div className="hidden sm:block">
            <div className="text-xs font-semibold text-slate-700">
              Emma Morgan
            </div>
            <div className="text-[10px] text-slate-400">
              Senior Credit Analyst
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}
