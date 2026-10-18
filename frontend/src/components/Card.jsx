export const cardClass = 'rounded-2xl border border-slate-200/80 bg-white shadow-sm'
export const cardHover = 'transition duration-200 hover:border-slate-300 hover:shadow-md'

export default function Card({
  title,
  icon: Icon,
  action,
  className = '',
  bodyClassName = '',
  children,
}) {
  const hasHeader = Boolean(title || action)
  return (
    <section className={`flex flex-col ${cardClass} ${cardHover} ${className}`}>
      {hasHeader && (
        <header className="flex items-center justify-between gap-3 px-5 pt-5">
          <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-800">
            {Icon && <Icon size={16} className="text-amber-500" />}
            {title}
          </h2>
          {action}
        </header>
      )}
      <div className={`flex-1 ${hasHeader ? 'px-5 pb-5 pt-4' : 'p-5'} ${bodyClassName}`}>
        {children}
      </div>
    </section>
  )
}