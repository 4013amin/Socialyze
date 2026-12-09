export function Badge({ children, variant = 'default', className = '' }) {
  const variants = {
    default: 'border-transparent bg-slate-100 text-slate-900',
    secondary: 'border-transparent bg-slate-200 text-slate-800',
    muted: 'border-transparent bg-slate-100 text-slate-500',
    success: 'border-transparent bg-emerald-50 text-emerald-700',
    warning: 'border-transparent bg-amber-50 text-amber-800',
    error: 'border-transparent bg-red-50 text-red-700',
    info: 'border-transparent bg-blue-50 text-blue-700',
    outline: 'border-slate-200 bg-transparent text-slate-700',
  }
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${variants[variant]} ${className}`}>
      {children}
    </span>
  )
}
