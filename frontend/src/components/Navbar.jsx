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

  return (
    <header className="no-print sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3 sm:px-6 lg:px-8">
        <button type="button" onClick={onNewAnalysis} className="flex items-center gap-3 text-right">
          <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-purple-600 via-pink-500 to-orange-500 text-white shadow-lg shadow-pink-500/20">
            <Activity size={22} />
          </span>
          <span>
            <span className="block text-sm font-extrabold text-slate-900 sm:text-base">اینستاآنالیز هوشمند</span>
            <span className="hidden text-xs text-slate-500 sm:block">تحلیل عمیق، تصمیم‌های بهتر</span>
          </span>
        </button>

        <div className="flex items-center gap-2 sm:gap-3">
          <span className={`hidden items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-bold sm:inline-flex ${fallback ? 'bg-amber-50 text-amber-700' : 'bg-purple-50 text-purple-700'}`}>
            <span className={`h-1.5 w-1.5 rounded-full ${fallback ? 'bg-amber-500' : 'bg-purple-500'}`} />
            {status?.unavailable ? 'وضعیت موتور در دسترس نیست' : status ? (fallback ? 'موتور پشتیبان فعال' : `هوش مصنوعی آماده · ${status.provider_name || 'AI'}`) : 'در حال بررسی موتور'}
          </span>
          <button type="button" onClick={onNewAnalysis} className={`inline-flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-bold transition sm:px-4 ${page === 'landing' ? 'bg-slate-100 text-slate-700' : 'bg-gradient-to-l from-purple-600 via-pink-500 to-orange-500 text-white shadow-md shadow-pink-500/20'}`}>
            <Sparkles size={16} />
            <span className="hidden sm:inline">تحلیل جدید</span>
          </button>
          <button type="button" onClick={onHistory} className={`inline-flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-bold transition sm:px-4 ${page === 'history' ? 'bg-slate-100 text-slate-700' : 'text-slate-600 hover:bg-slate-100'}`}>
            <Clock3 size={16} />
            <span className="hidden sm:inline">تاریخچه</span>
          </button>
        </div>
      </div>
    </header>
  )
}
