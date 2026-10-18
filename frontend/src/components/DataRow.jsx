export default function DataRow({ label, value, strong = false }) {
  return (
    <div className="flex items-baseline justify-between gap-4 py-2.5 text-sm">
      <dt className="text-slate-500">{label}</dt>
      <dd className={strong ? 'font-semibold text-slate-900' : 'font-medium text-slate-700'}>
        {value}
      </dd>
    </div>
  )
}