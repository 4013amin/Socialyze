import { useEffect, useState } from 'react'
import { Sparkles } from 'lucide-react'

const steps = ['دریافت اطلاعات پیج', 'تحلیل آمار و تعامل', 'بررسی محتوای منتشرشده', 'آماده‌سازی گزارش هوشمند']

export default function LoadingStepper() {
  const [active, setActive] = useState(0)

  useEffect(() => {
    const timer = window.setInterval(() => setActive((current) => Math.min(current + 1, steps.length - 1)), 2200)
    return () => window.clearInterval(timer)
  }, [])

  const stepStatus = (index) => {
    if (index < 0) return '∘'
    if (index === active) return index === 0 ? '◉' : '⟳'
    if (index < active) return '✓'
    return '◌'
  }

  return (
    <main className="mx-auto flex min-h-[70vh] max-w-2xl items-center justify-center px-4 py-12">
      <section className="w-full rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-10">
        <div className="flex flex-col items-center justify-center gap-6">
          <div className="flex h-16 w-16 items-center justify-center rounded-xl bg-[#0f172a] text-white shadow-sm">
            <Sparkles size={28} className="animate-pulse" />
          </div>
          <h1 className="mt-5 text-center text-2xl font-black text-[#0f172a]">در حال تحلیل پیج...</h1>
          <p className="mt-2 text-center text-slate-600">چند لحظه صبر کن؛ داریم گزارش اختصاصی‌ات رو آماده می‌کنیم.</p>

          <ol className="mt-8 space-y-4 w-full max-w-md">
            {steps.map((step, index) => (
              <li key={step} className={`flex items-center gap-3 rounded-lg px-4 py-3 flex-1 ${index === active ? 'bg-[#0f172a]/20 text-[#0f172a]' : 'transition-colors text-slate-400'}`}>
                <span className={`flex h-7 w-7 items-center justify-center rounded-lg text-sm text-sm ${stepStatus(index) === '✓' ? 'text-emerald-500' : stepStatus(index) === '⟳' ? 'text-amber-500' : 'text-slate-400'}`}>
                  {stepStatus(index)}
                </span>
                <span className="font-semibold capitalize">{step}</span>
              </li>
            ))}
          </ol>

          <div className="mt-7 rounded-2xl border border-amber-200 bg-amber-50/20 px-4 py-3 text-sm text-amber-800 text-center">
            اگر موتور هوش مصنوعی در دسترس نباشد، سیستم به‌صورت خودکار به موتور پشتیبان داخلی تغییر می‌کند.
          </div>
        </div>
      </section>
    </main>
  )
}
