export function Card({ children, className = '', ...props }) {
  return (
    <section className={`rounded-xl border border-slate-200 bg-white shadow-sm ${className}`} {...props}>
      {children}
    </section>
  )
}

export function CardHeader({ children, className = '' }) {
  return <div className={`flex flex-col space-y-1.5 px-6 pt-6 ${className}`}>{children}</div>
}

export function CardTitle({ children, className = '' }) {
  return <h3 className={`text-lg font-extrabold text-slate-900 tracking-tight ${className}`}>{children}</h3>
}

export function CardDescription({ children, className = '' }) {
  return <p className={`text-sm text-slate-600 ${className}`}>{children}</p>
}

export function CardContent({ children, className = '' }) {
  return <div className={`px-6 pb-6 ${className}`}>{children}</div>
}

export function CardFooter({ children, className = '' }) {
  return <div className={`flex items-center px-6 pt-4 pb-6 border-t border-slate-100 ${className}`}>{children}</div>
}
