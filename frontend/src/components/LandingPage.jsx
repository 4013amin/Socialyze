import { useState } from 'react'
import { ArrowLeft, Bot, Check, Lightbulb, LockKeyhole, Sparkles } from 'lucide-react'

const samples = ['@digikala', '@tech_iran', '@coffee_art']

export default function LandingPage({ onAnalyze, error, initialTarget = '' }) {
  const [target, setTarget] = useState(initialTarget)
  const [simulateFallback, setSimulateFallback] = useState(false)
  const [forceRefresh, setForceRefresh] = useState(false)

  function submit(event) {
    event.preventDefault()
    if (target.trim()) onAnalyze({ target: target.trim(), simulateFallback, forceRefresh })
  }

  return (
    <main className="mx-auto max-w-7xl px-4 pb-20 pt-12 sm:px-6 sm:pt-20 lg:px-8">
      <section className="relative mx-auto max-w-4xl text-center">
        <div className="pointer-events-none absolute -top-14 left-1/2 -z-10 h-64 w-[min(90vw,48rem)] -translate-x-1/2 rounded-full bg-gradient-to-r from-purple-100/70 via-pink-100/70 to-orange-100/70 blur-3xl" />
        <span className="inline-flex items-center gap-2 rounded-full border border-purple-100 bg-white px-4 py-2 text-sm font-bold text-purple-700 shadow-sm">
          <Sparkles size={16} /> تحلیل هوشمند اینستاگرام
        </span>
        <h1 className="mt-7 text-4xl font-black leading-[1.35] tracking-tight text-slate-900 sm:text-5xl lg:text-6xl">
          رشد پیجت رو
          <span className="block bg-gradient-to-l from-purple-600 via-pink-500 to-orange-500 bg-clip-text text-transparent">هوشمندانه تحلیل کن</span>
        </h1>
        <p className="mx-auto mt-5 max-w-2xl text-base leading-8 text-slate-600 sm:text-lg">
          با تحلیل هوش مصنوعی، عملکرد محتوا و فرصت‌های رشد پیجت رو بشناس. اگر AI در دسترس نباشه، موتور داخلی به‌صورت خودکار تحلیل رو ادامه می‌ده.
        </p>

        <form onSubmit={submit} className="mx-auto mt-9 max-w-3xl rounded-3xl border border-slate-200 bg-white p-2.5 shadow-xl shadow-slate-200/60 sm:flex sm:items-center">
          <input
            dir="ltr"
            value={target}
            onChange={(event) => setTarget(event.target.value)}
            placeholder="لینک پیج یا نام کاربری مثل @username"
            aria-label="لینک پیج یا نام کاربری"
            className="h-14 min-w-0 flex-1 rounded-2xl bg-transparent px-4 text-left text-base text-slate-800 outline-none placeholder:text-right placeholder:text-slate-400"
          />
          <button type="submit" disabled={!target.trim()} className="mt-2 inline-flex h-14 w-full items-center justify-center gap-2 rounded-2xl bg-gradient-to-l from-purple-600 via-pink-500 to-orange-500 px-6 font-extrabold text-white shadow-lg shadow-pink-500/20 transition hover:brightness-105 disabled:cursor-not-allowed disabled:opacity-50 sm:mt-0 sm:w-auto">
            شروع تحلیل پیج <ArrowLeft size={18} />
          </button>
        </form>

        <div className="mx-auto mt-4 flex max-w-3xl flex-col items-start gap-3 rounded-2xl bg-white/80 p-4 text-right sm:flex-row sm:items-center sm:justify-center sm:gap-8">
          <label className="flex cursor-pointer items-center gap-2.5 text-sm text-slate-600">
            <input type="checkbox" checked={simulateFallback} onChange={(event) => setSimulateFallback(event.target.checked)} className="h-4 w-4 accent-purple-600" />
            شبیه‌سازی اتمام توکن AI (تست موتور داخلی)
          </label>
          <label className="flex cursor-pointer items-center gap-2.5 text-sm text-slate-600">
            <input type="checkbox" checked={forceRefresh} onChange={(event) => setForceRefresh(event.target.checked)} className="h-4 w-4 accent-purple-600" />
            تحلیل مجدد بدون استفاده از کش
          </label>
        </div>

        {error && (
          <div role="alert" className="mx-auto mt-5 max-w-3xl rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-right text-sm font-medium leading-7 text-red-700">
            {error}
          </div>
        )}

        <div className="mt-7 flex flex-wrap items-center justify-center gap-2.5 text-sm">
          <span className="text-slate-500">برای شروع امتحان کن:</span>
          {samples.map((sample) => (
            <button type="button" key={sample} onClick={() => setTarget(sample)} className="rounded-full border border-slate-200 bg-white px-4 py-2 font-semibold text-slate-700 transition hover:border-purple-200 hover:text-purple-700">
              {sample}
            </button>
          ))}
        </div>
      </section>

      <section className="mt-20 grid gap-5 md:grid-cols-3">
        {[
          { icon: Bot, title: 'تحلیلگر هوشمند AI', text: 'تحلیل دقیق محتوا، نرخ تعامل و روند عملکرد پیج با کمک هوش مصنوعی.' },
          { icon: LockKeyhole, title: 'موتور پشتیبان بدون توکن', text: 'در صورت در دسترس نبودن AI، تحلیل به‌طور خودکار با موتور داخلی ادامه پیدا می‌کند.' },
          { icon: Lightbulb, title: 'پیشنهاد تولید محتوا', text: 'ایده‌های آماده و زمان مناسب انتشار برای قدم بعدی رشد پیجت.' },
        ].map(({ icon: Icon, title, text }) => (
          <article key={title} className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-purple-100 to-pink-100 text-purple-700"><Icon size={22} /></span>
            <h2 className="mt-5 text-lg font-extrabold text-slate-900">{title}</h2>
            <p className="mt-2 leading-7 text-slate-600">{text}</p>
          </article>
        ))}
      </section>
      <p className="mt-10 flex items-center justify-center gap-2 text-center text-xs text-slate-400"><Check size={14} /> بدون نیاز به رمز عبور · تحلیل امن و سریع</p>
    </main>
  )
}
