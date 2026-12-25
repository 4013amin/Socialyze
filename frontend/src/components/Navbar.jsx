import { useEffect, useState } from 'react'
import { Activity, Clock3, Sparkles } from 'lucide-react'
import { getAIStatus } from '../api/client'

export default function Navbar({ page, onNewAnalysis, onHistory }) {
  const [status, setStatus] = useState(null)

  useEffect(() => {
    let active = true
    getAIStatus()
      .then((data) => {
        if (active) setStatus(data)
      })
      .catch(() => {
        if (active) setStatus({ configured: false, unavailable: true })
      })
    return () => {
      active = false
    }
  }, [])

  const fallback = status?.force_fallback_mode || (status && !status.configured && !status.unavailable)
  const ready = status?.configured && !fallback && !status?.unavailable

  const statusText = status?.unavailable
    ? 'موتور در دسترس نیست'
    : fallback
      ? 'موتور پشتیبان فعال'
      : ready
        ? `هوش مصنوعی آماده · ${status.provider_name || 'AI'}`
        : 'در حال بررسی Motor'

  const statusVariant = status?.unavailable || (!status && !ready) ? 'muted' : fallback ? 'warning' : 'success'

  return (
    <header className="no-print sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur-md supports-[backdrop-blur]:bg-white/80">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3 sm:px-6 lg:px-8">
        <button type="button" onClick={onNewAnalysis} className="flex items-center gap-3 text-right">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#0f172a] text-white shadow-sm">
            <Activity size={20} />
          </span>
          <span className="flex flex-col text-right">
            <span className="block text-sm font-extrabold text-slate-900 sm:text-base">Socialyze</span>
            <span className="hidden text-xs text-slate-500 sm:block">تحلیل عمیق پیج اینستاگرام</span>
          </span>
        </button>

        <div className="flex items-center gap-2 sm:gap-3">
          {statusText && (
            <span aria-label={statusText} title={statusText} className={`mr-1.5 inline-flex h-1.5 w-1.5 shrink-0 items-center ${statusVariant === 'success' ? 'text-emerald-500' : statusVariant === 'warning' ? 'text-amber-500' : 'text-slate-400'}`}>
              <span className={`h-1.5 w-1.5 rounded-full ${statusVariant === 'success' ? 'bg-emerald-500 animate-pulse' : statusVariant === 'warning' ? 'bg-amber-500' : 'bg-slate-400'}`} />
            </span>
          )}
          {statusText && statusText.length > 0 && <span className="hidden text-sm text-slate-600 capitalize sm:inline">{statusText}</span>}
          <button
            type="button"
            onClick={onNewAnalysis}
            className={`inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-bold transition-colors ${page === 'landing' ? 'bg-slate-100 text-[#0f172a]' : 'bg-[#0f172a] text-white hover:bg-slate-800'}`}
          >
            <Sparkles size={16} />
            <span className="hidden sm:inline">تحلیل جدید</span>
          </button>
          <button
            type="button"
            onClick={onHistory}
            className={`inline-flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-bold transition-colors ${page === 'history' ? 'bg-slate-100 text-[#0f172a]' : 'text-slate-600 hover:bg-slate-100'}`}
          >
            <Clock3 size={16} />
            <span className="hidden sm:inline">تاریخچه</span>
          </button>
        </div>
      </div>
    </header>
  )
}
