import {
  Activity,
  BriefcaseBusiness,
  LayoutDashboard,
  ShieldCheck,
} from 'lucide-react'

interface SidebarProps {
  activeItem: string
  onNavigate: (item: string) => void
}

const navigation = [
  { label: 'Dashboard', icon: LayoutDashboard },
  { label: 'Applications', icon: BriefcaseBusiness },
  { label: 'AI Assessments', icon: ShieldCheck },
  { label: 'Credit Policy', icon: Activity },
]

export default function Sidebar({
  activeItem,
  onNavigate,
}: SidebarProps) {
  return (
    <aside className="fixed inset-y-0 left-0 z-30 flex w-[240px] flex-col bg-[#102A43] text-white">
      <div className="flex h-[76px] items-center gap-3 border-b border-white/10 px-6">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#12ABDB] text-lg font-bold">
          A
        </div>
        <div>
          <div className="text-[17px] font-semibold tracking-wide">
            Aurelia
          </div>
          <div className="text-[10px] tracking-[2px] text-blue-200/70">
            BANK AGENT
          </div>
        </div>
      </div>

      <nav className="flex-1 px-4 py-7">
        <p className="mb-4 px-3 text-[10px] font-semibold tracking-[1.5px] text-blue-200/50">
          WORKSPACE
        </p>

        <div className="space-y-1">
          {navigation.map(({ label, icon: Icon }) => {
            const active = activeItem === label

            return (
              <button
                key={label}
                onClick={() => onNavigate(label)}
                className={`flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-[13px] transition ${
                  active
                    ? 'bg-[#0070AD] font-medium text-white shadow-lg shadow-black/10'
                    : 'text-blue-100/75 hover:bg-white/10 hover:text-white'
                }`}
              >
                <Icon size={18} strokeWidth={1.8} />
                <span>{label}</span>
              </button>
            )
          })}
        </div>
      </nav>

      <div className="border-t border-white/10 px-6 py-4">
        <p className="text-[10px] text-blue-200/50">
          Human-reviewed loan assessment
        </p>
      </div>
    </aside>
  )
}
