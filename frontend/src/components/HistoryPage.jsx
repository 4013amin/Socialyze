import { useEffect, useState } from 'react'
import { ArrowUpLeft, Clock3, LoaderCircle, RefreshCw } from 'lucide-react'
import { getHistory } from '../api/client'

const numberFormat = new Intl.NumberFormat('fa-IR')

function HistoryAvatar({ item }) {
  const [failed, setFailed] = useState(false)
  if (!item.profile_pic_url || failed) {
    return (
      <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-[#0f172a] text-white font-bold text-xs">
        {item.full_name?.[0] || item.username?.[0] || '؟'}
      </span>
    )
  }
  return (
    <img
      src={item.profile_pic_url}
      alt=""
      onError={() => setFailed(true)}
      className="h-12 w-12 shrink-0 rounded-full bg-slate-100 object-cover"
    />
  )
}

export default function HistoryPage({ onOpenReport, error: reportError }) {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function loadHistory() {
    setLoading(true)
    setError('')
    try {
      setHistory(await getHistory())
    } catch (err) {
      setError(err.response?.data?.detail || 'دریافت تاریخچه با خطا مواجه شد.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true
    getHistory()
      .then((data) => {
        if (active) setHistory(data)
      })
      .catch((err) => {
        if (active) setError(err.response?.data?.detail || 'دریافت تاریخچه با خطا مواجه شد.')
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => { active = false }
  }, [])

  return (
    <main className="mx-auto max-w-7xl px-4 pb-16 pt-10 sm:px-6 lg:px-8">
      <div className="mb-7 flex flex-wrap items-end justify-between gap-3">
        <div>
          <span className="inline-flex items-center gap-2 rounded-full bg-[#eaf3ed] px-3 py-1.5 text-xs font-extrabold text-[#39694f]">
            <Clock3 size={15} /> گزارش‌های ذخیره‌شده
          </span>
          <h1 className="mt-3 text-2xl font-black text-[#1c3f34] sm:text-3xl">تاریخچه تحلیل‌ها</h1>
          <p className="mt-1 text-sm text-[#829088]">گزارش‌های قبلی را مرور کن و روند پیجت را ببین.</p>
        </div>
        <button
          type="button"
          onClick={loadHistory}
          disabled={loading}
          className="mt-1 inline-flex items-center gap-2 rounded-xl border border-[#e3eae4] bg-white px-4 py-2.5 text-sm font-bold text-[#42604f] shadow-sm transition hover:border-[#cbdacf] hover:bg-[#f7faf7] disabled:opacity-50"
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} /> تازه‌سازی
        </button>
      </div>

      {reportError && (
        <p role="alert" className="mb-4 rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-sm leading-6 text-red-700">
          {reportError}
        </p>
      )}

      <section className="surface-card overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
        {loading ? (
          <div className="flex items-center justify-center gap-3 py-20 text-slate-500">
            <LoaderCircle className="animate-spin text-[#0f172a]" /> در حال دریافت تاریخچه...
          </div>
        ) : error ? (
          <div role="alert" className="p-8 text-center text-red-700">
            {error}
          </div>
        ) : history.length ? (
          <>
          {/* کارت‌های موبایل */}
          <ul className="divide-y divide-slate-100 lg:hidden">
            {history.map((item) => {
              const fallback = item.engine_mode === 'fallback'
              return (
                <li key={item.id} className="p-4">
                  <div className="flex items-start gap-3">
                    <HistoryAvatar item={item} />
                    <div className="min-w-0 flex-1">
                      <div className="flex items-start justify-between gap-2">
                        <div className="min-w-0">
                          <p className="truncate font-bold text-[#26493a]">{item.full_name || item.username}</p>
                          <p dir="ltr" className="text-right text-xs text-slate-500">
                            @{(item.username || '').replace(/^@/, '')}
                          </p>
                        </div>
                        <span className={`shrink-0 rounded-full px-2.5 py-1 text-[11px] font-bold ${fallback ? 'bg-amber-50 text-amber-800' : 'bg-emerald-50 text-emerald-800'}`}>
                          {fallback ? 'موتور داخلی' : 'هوش مصنوعی'}
                        </span>
                      </div>
                      <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-600">
                        <span>
                          امتیاز: <b className="text-[#285643]">
                            {item.data_available ? <>{numberFormat.format(Number(item.health_score) || 0)}<span className="text-slate-400">/۱۰۰</span></> : '—'}
                          </b>
                        </span>
                        <span>
                          تعامل: <b className="text-slate-800">
                            {item.data_available ? `${numberFormat.format(Number(item.engagement_rate) || 0)}٪` : '—'}
                          </b>
                        </span>
                      </div>
                      <div className="mt-1.5 flex items-center justify-between gap-2">
                        <span className="text-[11px] text-slate-400">
                          {item.created_at ? new Date(item.created_at).toLocaleString('fa-IR') : '—'}
                          {!item.data_available && <span className="mr-2 text-amber-700">بدون دادهٔ زنده</span>}
                        </span>
                        <button
                          type="button"
                          onClick={() => onOpenReport(item.id)}
                          className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-[#1d5548] px-3 py-1.5 text-xs font-bold text-white transition-colors hover:bg-[#17483d]"
                        >
                          مشاهده
                          <ArrowUpLeft size={14} />
                        </button>
                      </div>
                    </div>
                  </div>
                </li>
              )
            })}
          </ul>
          {/* جدول دسکتاپ */}
          <div className="hidden overflow-x-auto lg:block">
            <table className="w-full min-w-[720px] text-right">
              <thead className="bg-[#f5f8f5] text-xs font-extrabold text-[#68796e]">
                <tr>
                  <th className="px-6 py-4">پیج</th>
                  <th className="px-6 py-4">امتیاز سلامت</th>
                  <th className="px-6 py-4">نرخ تعامل</th>
                  <th className="px-6 py-4">موتور تحلیل</th>
                  <th className="px-6 py-4">تاریخ تحلیل</th>
                  <th className="px-6 py-4">گزارش</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {history.map((item) => {
                  const fallback = item.engine_mode === 'fallback'
                  return (
                    <tr key={item.id} className="transition-colors hover:bg-[#f8faf8]">
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <HistoryAvatar item={item} />
                          <div>
                            <p className="font-bold text-[#26493a]">{item.full_name || item.username}</p>
                            <p dir="ltr" className="text-right text-xs text-slate-500">
                              @{(item.username || '').replace(/^@/, '')}
                            </p>
                            {!item.data_available && <p className="mt-1 text-[11px] text-amber-700">بدون دادهٔ زنده</p>}
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 font-extrabold text-[#285643]">
                        {item.data_available ? <>{numberFormat.format(Number(item.health_score) || 0)}<span className="text-slate-400">/۱۰۰</span></> : '—'}
                      </td>
                      <td className="px-6 py-4 font-semibold text-slate-700">
                        {item.data_available ? `${numberFormat.format(Number(item.engagement_rate) || 0)}٪` : '—'}
                      </td>
                      <td className="px-6 py-4">
                        <span className={`rounded-full px-3 py-1.5 text-xs font-bold ${fallback ? 'bg-amber-50 text-amber-800' : 'bg-emerald-50 text-emerald-800'}`}>
                          {fallback ? 'موتور داخلی' : 'هوش مصنوعی'}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-sm text-slate-600">
                        {item.created_at ? new Date(item.created_at).toLocaleString('fa-IR') : '—'}
                      </td>
                      <td className="px-6 py-4">
                        <button
                          type="button"
                          onClick={() => onOpenReport(item.id)}
                          className="inline-flex items-center gap-1 rounded-lg bg-[#1d5548] px-3.5 py-2 text-sm font-bold text-white transition-colors hover:bg-[#17483d]"
                        >
                          مشاهده
                          <ArrowUpLeft size={15} />
                        </button>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          </>
        ) : (
          <div className="py-20 text-center">
            <span className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-[#eef4ef]"><Clock3 size={25} className="text-[#6c9378]" /></span>
            <p className="mt-4 font-bold text-[#28483a]">هنوز گزارشی ثبت نشده است</p>
            <p className="mt-1 text-sm text-slate-500">
              بعد از اولین تحلیل، گزارش‌ها اینجا نمایش داده می‌شوند.
            </p>
          </div>
        )}
      </section>
    </main>
  )
}
