interface TopbarProps {
  title: string
  subtitle: string
}

export default function Topbar({ title, subtitle }: TopbarProps) {
  return (
    <header className="sticky top-0 z-20 flex min-h-[76px] items-center border-b border-slate-200/80 bg-white/95 px-6 py-4 backdrop-blur-xl md:px-8">
      <div>
        <div className="mb-1 text-[11px] text-slate-400">
          Aurelia Bank
        </div>
        <h1 className="text-base font-semibold text-[#102A43]">
          {title}
        </h1>
        <p className="mt-0.5 text-xs text-slate-500">
          {subtitle}
        </p>
      </div>
    </header>
  )
}
