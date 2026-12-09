import { useState } from 'react'
import { ArrowRight, Bot, LockKeyhole, Lightbulb, Sparkles } from 'lucide-react'
import { Input } from './ui/Input'
import { Card } from './ui/Card'

const samples = ['@digikala', '@tech_iran', '@coffee_art']

export default function LandingPage({ onAnalyze, error: errorProp, initialTarget = '' }) {
  const [target, setTarget] = useState(initialTarget)
  const [simulateFallback, setSimulateFallback] = useState(false)
  const [forceRefresh, setForceRefresh] = useState(false)
  const [error, setError] = useState(errorProp || '')

  function submit(event) {
    event.preventDefault()
    if (!target.trim()) return
    setError('')
    onAnalyze({ target: target.trim(), simulateFallback, forceRefresh })
  }

  return (
    <main className="mx-auto max-w-7xl px-4 pb-20 pt-12 sm:px-6 sm:pt-20 lg:px-8">
      <section className="relative mx-auto max-w-4xl text-center">
        <span className="inline-flex items-center gap-2 rounded-full border border-[#0f172a]/10 bg-[#0f172a]/5 px-4 py-2 text-xs font-bold tracking-wider uppercase text-slate-600 shadow-sm">
          <Sparkles size={14} /> تحلیل هوشمند اینستاگرام
        </span>
        <h1 className="mt-6 text-4xl font-black leading-[1.25] tracking-tight text-[#0f172a] sm:text-5xl lg:text-6xl">
          تحلیل پیج اینستاگرام
          <span className="block text-[#b45309]">هوشمندانه وعمیق</span>
        </h1>
        <p className="mx-auto mt-5 max-w-2xl text-base leading-7 text-slate-600 sm:text-lg">
          با تحلیل هوش مصنوعی، عملکرد محتوا و فرصت‌های رشد پیجت رو بشناس. اگر AI در دسترس نباشد، موتور داخلی به‌صورت خودکار تحلیل را ادامه می‌دهد.
        </p>

        <form onSubmit={submit} className="mx-auto mt-10 max-w-3xl rounded-2xl border border-slate-200 bg-white shadow-sm sm:flex sm:items-center">
          <Input
            id="analyze-target"
            dir="ltr"
            value={target}
            onChange={(event) => setTarget(event.target.value)}
            placeholder="لینک پیج یا نام کاربری مثل @digikala"
            aria-label="لینک پیج یا نام کاربری"
            className="h-11 min-w-0 flex-1 rounded-l-none bg-transparent px-4 text-left text-base text-slate-800 outline-none placeholder:text-slate-400"
          />
          <button
            type="submit"
            disabled={!target.trim()}
            className="mt-2 inline-flex h-11 w-full items-center justify-center gap-2 rounded-r-none bg-[#0f172a] px-6 font-extrabold text-white shadow-sm hover:bg-slate-800 transition-colors disabled:opacity-60 disabled:cursor-not-allowed sm:mt-0 sm:w-auto sm:rounded-r-lg"
          >
            شروع تحلیل <ArrowRight size={18} />
          </button>
        </form>

        <div className="mx-auto mt-6 flex max-w-3xl flex-col items-start gap-3 rounded-xl bg-[#f8fafc]/60 p-4 sm:flex-row sm:items-center sm:justify-center sm:gap-6">
          <label className="flex cursor-pointer items-center gap-2 text-sm text-slate-600">
            <input type="checkbox" checked={simulateFallback} onChange={(event) => setSimulateFallback(event.target.checked)} className="h-4 w-4 rounded border-slate-300 text-[#0f172a] focus:ring-[#0f172a]" />
            شبیه‌سازی اتمام توکن AI (تست موتور داخلی)
          </label>
          <label className="flex cursor-pointer items-center gap-2 text-sm text-slate-600">
            <input type="checkbox" checked={forceRefresh} onChange={(event) => setForceRefresh(event.target.checked)} className="h-4 w-4 rounded border-slate-300 text-[#0f172a] focus:ring-[#0f172a]" />
            تحلیل مجدد بدون استفاده از کش
          </label>
        </div>

        {error && (
          <div role="alert" className="mx-auto mt-6 max-w-3xl rounded-xl border border-red-200 bg-red-50 px-5 py-4 text-right text-sm font-medium leading-7 text-red-700">
            {error}
          </div>
        )}

        <div className="mt-8 flex flex-wrap items-center justify-center gap-2 text-sm">
          <span className="text-slate-500">نمونه‌های امتحانی:</span>
          {samples.map((sample) => (
            <button
              type="button"
              key={sample}
              onClick={() => setTarget(sample)}
              className="rounded-lg border border-slate-200 bg-white px-4 py-2 font-semibold text-slate-700 shadow-sm:hover:border-slate-300:hover:bg-slate-50 transition-colors"
            >
              {sample}
            </button>
          ))}
        </div>
      </section>

      <section className="mt-16 grid gap-6 md:grid-cols-3">
        {[
          { icon: Bot, title: 'تحلیلگر هوشمند AI', text: 'تحلیل دقیق محتوا، نرخ تعامل و روند عملکرد پیج با کمک هوش مصنوعی.' },
          { icon: LockKeyhole, title: 'موتور پشتیبان بدون توکن', text: 'در صورت در دسترس نبودن AI، تحلیل به‌صورت خودکار با موتور داخلی ادامه پیدا می‌کند.' },
          { icon: Lightbulb, title: 'پیشنهاد تولید محتوا', text: 'ایده‌های آماده و زمان مناسب انتشار برای قدم بعدی رشد پیجت.' },
        ].map(({ icon: Icon, title, text }) => (
          <Card key={title} className="p-6 hover:shadow-md transition-shadow">
            <span className="flex h-11 w-11 items-center justify-center rounded-lg bg-[#0f172a]/5 text-[#0f172a]"><Icon size={20} /></span>
            <h2 className="mt-5 text-lg font-extrabold text-[#0f172a]">{title}</h2>
            <p className="mt-2 leading-7 text-slate-600">{text}</p>
          </Card>
        ))}
      </section>
      <p className="mt-12 flex items-center justify-center gap-2 text-center text-xs text-slate-400">
        <span className="h-3 w-3 rounded-full bg-slate-400" /> بدون نیاز به رمز عبور · تحلیل امن و سریع
      </p>
    </main>
  )
}
