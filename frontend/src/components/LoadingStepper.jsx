import { useEffect, useState } from 'react'
import { Check, Circle, LoaderCircle, Sparkles } from 'lucide-react'

const steps = ['دریافت اطلاعات پیج', 'تحلیل آمار و تعامل', 'بررسی محتوای منتشرشده', 'آماده‌سازی گزارش هوشمند']

export default function LoadingStepper() {
  const [active, setActive] = useState(0)

  useEffect(() => {
    const timer = window.setInterval(() => setActive((current) => Math.min(current + 1, steps.length - 1)), 2200)
    return () => window.clearInterval(timer)
  }, [])

  return (
    <main className="mx-auto flex min-h-[70vh] max-w-2xl items-center justify-center px-4 py-12">
      <section className="w-full rounded-3xl border border-slate-200 bg-white p-7 shadow-sm sm:p-10">
        <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-purple-600 via-pink-500 to-orange-500 text-white shadow-lg shadow-pink-500/20">
          <Sparkles size={28} className="animate-pulse" />
        </div>
        <h1 className="mt-5 text-center text-2xl font-black text-slate-900">در حال تحلیل پیج...</h1>
        <p className="mt-2 text-center text-slate-500">چند لحظه صبر کن؛ داریم گزارش اختصاصی‌ات رو آماده می‌کنیم.</p>
        <ol className="mt-8 space-y-4">
          {steps.map((step, index) => (
            <li key={step} className={`flex items-center gap-3 rounded-2xl px-4 py-3 ${index === active ? 'bg-purple-50 text-purple-800' : index < active ? 'text-emerald-700' : 'text-slate-400'}`}>
              <span className="flex h-7 w-7 items-center justify-center">{index < active ? <Check size={18} /> : index === active ? <LoaderCircle size={19} className="animate-spin" /> : <Circle size={16} />}</span>
              <span className="font-semibold">{step}</span>
            </li>
          ))}
        </ol>
        <div className="mt-7 rounded-2xl border border-amber-100 bg-amber-50 px-4 py-3 text-sm leading-7 text-amber-800">
          اگر موتور هوش مصنوعی در دسترس نباشد، سیستم به‌صورت خودکار به موتور پشتیبان داخلی تغییر می‌کند.
        </div>
      </section>
    </main>
  )
}
