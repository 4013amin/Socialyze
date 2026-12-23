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
  const aiFailureCode = status?.last_error_status_code

  const statusText = status?.unavailable
    ? 'موتور در دسترس نیست'
    : fallback
      ? 'موتور پشتیبان فعال'
      : aiFailureCode
        ? `هوش مصنوعی نیازمند بررسی · ${aiFailureCode}`
      : ready
        ? `هوش مصنوعی آماده · ${status.provider_name || 'AI'}`
        : 'در حال بررسی وضعیت هوش مصنوعی'

  const statusVariant = status?.unavailable || (!status && !ready) ? 'muted' : fallback || aiFailureCode ? 'warning' : 'success'

  return (
    <header className="no-print sticky top-0 z-30 border-b border-[#e7ece8]/90 bg-[#f9faf7]/90 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-4 py-3 sm:px-6 lg:px-8">
        <button type="button" onClick={onNewAnalysis} aria-label="رفتن به صفحه اصلی Socialyze" className="group flex items-center gap-3 text-right">
          <span className="flex h-10 w-10 items-center justify-center rounded-[0.9rem] bg-[#1d5548] text-white shadow-[0_4px_12px_rgba(29,85,72,0.18)] transition-transform group-hover:-rotate-3 group-hover:scale-105">
            <Activity size={19} />
          </span>
          <span className="flex flex-col text-right">
            <span className="block text-sm font-black tracking-tight text-[#1b3d33] sm:text-base">Socialyze</span>
            <span className="hidden text-xs text-[#87948c] sm:block">همراه رشد پیج اینستاگرام</span>
          </span>
        </button>

        <div className="flex items-center gap-2 sm:gap-3">
          {statusText && (
            <span aria-label={statusText} title={statusText} className={`mr-1.5 inline-flex h-2 w-2 shrink-0 items-center ${statusVariant === 'success' ? 'text-emerald-500' : statusVariant === 'warning' ? 'text-amber-500' : 'text-slate-400'}`}>
              <span className={`h-2 w-2 rounded-full ${statusVariant === 'success' ? 'bg-emerald-500 animate-pulse' : statusVariant === 'warning' ? 'bg-amber-500' : 'bg-slate-400'}`} />
            </span>
          )}
          {statusText && statusText.length > 0 && <span className="hidden text-xs text-[#728078] sm:inline">{statusText}</span>}
          <button
            type="button"
            onClick={onNewAnalysis}
            className={`inline-flex items-center gap-2 rounded-xl px-3.5 py-2.5 text-xs font-extrabold transition-all sm:px-4 sm:text-sm ${page === 'landing' ? 'bg-[#e8f1eb] text-[#285440]' : 'bg-[#1d5548] text-white shadow-sm hover:bg-[#17483d]'}`}
          >
            <Sparkles size={16} />
            <span className="hidden sm:inline">تحلیل جدید</span>
          </button>
          <button
            type="button"
            onClick={onHistory}
            className={`inline-flex items-center gap-2 rounded-xl px-3.5 py-2.5 text-xs font-extrabold transition-colors sm:px-4 sm:text-sm ${page === 'history' ? 'bg-[#e8f1eb] text-[#285440]' : 'text-[#75827b] hover:bg-[#edf1ec] hover:text-[#315344]'}`}
          >
            <Clock3 size={16} />
            <span className="hidden sm:inline">تاریخچه</span>
          </button>
        </div>
      </div>
    </header>
  )
}
