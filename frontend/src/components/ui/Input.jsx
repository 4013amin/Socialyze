import { forwardRef } from 'react'

export const Input = forwardRef(({
  id, label, error, helperText, className = '', ...props
}, ref) => {
  return (
    <div className="flex flex-col gap-1.5">
      {label && <label htmlFor={id} className="text-sm font-semibold text-slate-700">{label}</label>}
      <input
        id={id}
        ref={ref}
        aria-invalid={error ? 'true' : 'false'}
        aria-describedby={helperText || error ? `${id}-desc` : undefined}
        className={`flex h-11 w-full rounded-lg border px-3 py-2 text-slate-900 placeholder:text-slate-400 focus-visible:ring-2 focus-visible:ring-[#0f172a]/50 focus-visible:border-transparent sm:text-sm transition-colors disabled:bg-slate-50 disabled:text-slate-500 ${error ? 'border-red-500/50 focus-visible:ring-red-500/50' : 'border-slate-200 hover:border-slate-300'} ${className}`} {...props} />
      {error && <p id={`${id}-desc`} className="text-xs text-red-600" role="alert">{error}</p>}
      {!error && helperText && <p id={`${id}-desc`} className="text-xs text-slate-500">{helperText}</p>}
    </div>
  )
})

Input.displayName = 'Input'
