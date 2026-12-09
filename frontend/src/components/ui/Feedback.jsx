import { LoaderCircle } from 'lucide-react'

export function EmptyState({ icon: Icon, title, description, action, className = '' }) {
  return (
    <div className={`flex flex-col items-center justify-center py-20 text-center ${className}`}>
      {Icon && <Icon className="mb-4 h-10 w-10 text-slate-300" />}
      <h3 className="text-lg font-extrabold text-slate-900">{title}</h3>
      {description && <p className="mt-2 text-sm text-slate-600">{description}</p>}
      {action && <div className="mt-6">{action}</div>}
    </div>
  )
}

export function LoadingState({ message = 'در حال بارگذاری...', className = '' }) {
  return (
    <div className={`flex flex-col items-center justify-center gap-3 py-20 text-center ${className}`}>
      <LoaderCircle className="animate-spin h-6 w-6 text-slate-400" />
      <p className="text-sm text-slate-600">{message}</p>
    </div>
  )
}

export function ErrorMessage({ message, onRetry, className = '' }) {
  return (
    <div role="alert" className={`rounded-xl border border-red-200 bg-red-50 px-5 py-4 text-right text-sm font-medium leading-7 text-red-700 ${className}`}>
      {message}
      {onRetry && <button type="button" onClick={onRetry} className="mt-3 inline-flex items-center gap-1 text-xs font-bold underline underline-offset-4 text-red-600 hover:text-red-800">دوباره تلاش کنید</button>}
    </div>
  )
}
