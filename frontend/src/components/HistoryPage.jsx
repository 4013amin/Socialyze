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
      <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
        <div>
          <span className="inline-flex items-center gap-2 text-sm font-bold text-[#0f172a]">
            <Clock3 size={17} /> گزارش‌های ذخیره‌شده
          </span>
          <h1 className="mt-2 text-3xl font-black text-[#0f172a]">تاریخچه تحلیل‌ها</h1>
        </div>
        <button
          type="button"
          onClick={loadHistory}
          disabled={loading}
          className="mt-1 inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-bold text-[#0f172a] hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} /> تازه‌سازی
        </button>
      </div>

      {reportError && (
        <p role="alert" className="mb-4 rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-sm leading-6 text-red-700">
          {reportError}
        </p>
      )}

      <section className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
        {loading ? (
          <div className="flex items-center justify-center gap-3 py-20 text-slate-500">
            <LoaderCircle className="animate-spin text-[#0f172a]" /> در حال دریافت تاریخچه...
          </div>
        ) : error ? (
          <div role="alert" className="p-8 text-center text-red-700">
            {error}
          </div>
        ) : history.length ? (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-right">
              <thead className="bg-slate-50 text-xs font-bold text-slate-600">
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
                    <tr key={item.id} className="transition hover:bg-slate-50">
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <HistoryAvatar item={item} />
                          <div>
                            <p className="font-bold text-[#0f172a]">{item.full_name || item.username}</p>
                            <p dir="ltr" className="text-right text-xs text-slate-500">
                              @{(item.username || '').replace(/^@/, '')}
                            </p>
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 font-extrabold text-[#0f172a]">
                        {numberFormat.format(Number(item.health_score) || 0)}<span className="text-slate-400">/۱۰۰</span>
                      </td>
                      <td className="px-6 py-4 font-semibold text-slate-700">
                        {numberFormat.format(Number(item.engagement_rate) || 0)}٪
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
                          className="inline-flex items-center gap-1 rounded-lg bg-[#0f172a] px-3.5 py-2 text-sm font-bold text-white hover:bg-slate-800 transition-colors"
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
        ) : (
          <div className="py-20 text-center">
            <LoaderCircle size={32} className="mx-auto text-slate-300" />
            <p className="mt-3 font-bold text-[#0f172a]">هنوز گزارشی ثبت نشده است</p>
            <p className="mt-1 text-sm text-slate-500">
              بعد از اولین تحلیل، گزارش‌ها اینجا نمایش داده می‌شوند.
            </p>
          </div>
        )}
      </section>
    </main>
  )
}
