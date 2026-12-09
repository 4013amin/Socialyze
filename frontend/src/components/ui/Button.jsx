import { forwardRef } from 'react'

export const Button = forwardRef(({
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
  className = '',
  children,
  ...props
}, ref) => {
  const base = 'inline-flex items-center justify-center gap-2 font-bold transition-colors outline-none disabled:pointer-events-none disabled:opacity-60 focus-visible:ring-2 focus-visible:ring-offset-2'
  const sizes = {
    sm: 'px-3 py-1.5 text-xs rounded-md',
    md: 'px-4 py-2.5 text-sm rounded-lg',
    lg: 'px-6 py-3 text-base rounded-xl',
  }
  const variants = {
    primary: 'bg-[#0f172a] text-white hover:bg-slate-800 focus-visible:ring-[#0f172a]/50',
    secondary: 'bg-slate-100 text-[#0f172a] hover:bg-slate-200 focus-visible:ring-slate-200/50',
    ghost: 'bg-transparent text-[#475569] hover:bg-slate-100 focus-visible:ring-slate-200/50',
    danger: 'bg-[#b91c1c] text-white hover:bg-[#991b1b] focus-visible:ring-[#b91c1c]/50',
    outline: 'border border-[#e2e8f0] bg-white text-[#0f172a] hover:bg-slate-50 focus-visible:ring-[#e2e8f0]/50',
  }
  return (
    <button
      ref={ref}
      type="button"
      disabled={disabled || loading}
      className={`${base} ${sizes[size]} ${variants[variant]} ${className}`}
      {...props}
    >
      {loading && <span className="relative flex items-center justify-center w-full h-full"><span className="absolute inset-0 flex items-center justify-center w-full h-full"><svg className="animate-spin h-4 w-4 text-current" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"/><path className="opacity-75" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/><path className="opacity-75" d="M13 10v3.291l3 2.647c1.865-2.115 3-4.896 3-7.938h-4z"/><path className="opacity-75" d="M20 12c0 1.105-.895 2-2 2h-4l-3 2.647c2.865-2.114 3-4.896 3-7.938z"/></svg></span></span>}
      {children}
    </button>
  )
})

Button.displayName = 'Button'
