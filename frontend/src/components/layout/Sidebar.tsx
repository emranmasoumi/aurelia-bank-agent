import {
  Activity,
  BarChart3,
  BriefcaseBusiness,
  ChevronDown,
  FolderOpen,
  LayoutDashboard,
  Settings,
  ShieldCheck,
  Users,
} from 'lucide-react'

interface SidebarProps {
  activeItem: string
  onNavigate: (item: string) => void
}

const navigation = [
  {
    section: 'WORKSPACE',
    items: [
      { label: 'Dashboard', icon: LayoutDashboard },
      { label: 'Loan Applications', icon: BriefcaseBusiness, badge: '12' },
      { label: 'Customers', icon: Users },
      { label: 'Document Center', icon: FolderOpen },
    ],
  },
  {
    section: 'INTELLIGENCE',
    items: [
      { label: 'AI Assessment', icon: ShieldCheck },
      { label: 'Agent Activity', icon: Activity },
      { label: 'Reports & Analytics', icon: BarChart3 },
    ],
  },
]

export default function Sidebar({
  activeItem,
  onNavigate,
}: SidebarProps) {
  return (
    <aside className="fixed inset-y-0 left-0 z-30 flex w-[260px] flex-col bg-[#102A43] text-white">
      <div className="flex h-[76px] items-center gap-3 border-b border-white/10 px-6">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#12ABDB] text-lg font-bold">
          A
        </div>
        <div>
          <div className="text-[17px] font-semibold tracking-wide">
            aurelia
          </div>
          <div className="text-[10px] tracking-[2px] text-blue-200/70">
            BANK INTELLIGENCE
          </div>
        </div>
      </div>

      <div className="border-b border-white/10 px-4 py-5">
        <button className="flex w-full items-center gap-3 rounded-xl bg-white/10 p-3 text-left transition hover:bg-white/15">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#0070AD] text-sm font-semibold">
            NB
          </div>
          <div className="min-w-0 flex-1">
            <div className="truncate text-sm font-medium">Northbridge Bank</div>
            <div className="text-xs text-blue-200/70">Enterprise workspace</div>
          </div>
          <ChevronDown size={16} className="text-blue-200/70" />
        </button>
      </div>

      <nav className="flex-1 space-y-7 overflow-y-auto px-4 py-6">
        {navigation.map((group) => (
          <div key={group.section}>
            <p className="mb-3 px-3 text-[10px] font-semibold tracking-[1.5px] text-blue-200/50">
              {group.section}
            </p>

            <div className="space-y-1">
              {group.items.map(({ label, icon: Icon, badge }) => {
                const active = activeItem === label

                return (
                  <button
                    key={label}
                    onClick={() => onNavigate(label)}
                    className={`flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-[13px] transition ${
                      active
                        ? 'bg-[#0070AD] font-medium text-white shadow-lg shadow-black/10'
                        : 'text-blue-100/75 hover:bg-white/10 hover:text-white'
                    }`}
                  >
                    <Icon size={17} strokeWidth={1.8} />
                    <span className="flex-1">{label}</span>
                    {badge && (
                      <span className="rounded-md bg-white/15 px-2 py-0.5 text-[10px]">
                        {badge}
                      </span>
                    )}
                  </button>
                )
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-white/10 p-4">
        <button
          onClick={() => onNavigate('Settings')}
          className={`flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-[13px] transition ${
            activeItem === 'Settings'
              ? 'bg-[#0070AD] text-white'
              : 'text-blue-100/75 hover:bg-white/10 hover:text-white'
          }`}
        >
          <Settings size={17} />
          Settings
        </button>

        <div className="mt-4 flex items-center gap-3 rounded-lg bg-white/5 p-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#D9EAF4] text-xs font-semibold text-[#102A43]">
            EM
          </div>
          <div className="min-w-0 flex-1">
            <div className="truncate text-xs font-medium">Emma Morgan</div>
            <div className="text-[10px] text-blue-200/60">Credit Analyst</div>
          </div>
          <ChevronDown size={15} className="text-blue-200/60" />
        </div>
      </div>
    </aside>
  )
}
