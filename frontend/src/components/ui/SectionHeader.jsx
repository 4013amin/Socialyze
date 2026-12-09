export function SectionHeader({ title, description, children, className = '' }) {
  return (
    <div className={`flex flex-wrap items-start justify-between gap-2 sm:flex-row sm:items-center ${className}`}>
      <div>
        <h2 className="text-lg font-extrabold text-slate-900 tracking-tight">{title}</h2>
        {description && <p className="mt-1 text-sm text-slate-600">{description}</p>}
      </div>
      {children && <div className="flex items-center gap-2">{children}</div>}
    </div>
  )
}
