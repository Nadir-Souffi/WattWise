const tones = {
  neutral: 'text-slate-500',
  good: 'text-emerald-600',
  bad: 'text-red-600',
}

export default function StatCard({ label, value, hint, hintTone = 'neutral', icon: Icon }) {
  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm transition duration-200 hover:border-slate-300 hover:shadow-md">
      <div className="flex items-center gap-2 text-sm font-medium text-slate-500">
        {Icon && <Icon size={16} className="text-amber-500" />}
        {label}
      </div>
      <p className="mt-2 text-2xl font-bold tracking-tight">{value}</p>
      {hint && <p className={`mt-1 text-sm ${tones[hintTone]}`}>{hint}</p>}
    </div>
  )
}