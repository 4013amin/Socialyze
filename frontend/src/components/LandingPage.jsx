import { useState } from 'react'
import { ArrowLeft, BarChart3, Bot, Check, ChevronDown, CircleHelp, Lightbulb, LockKeyhole, Sparkles, TrendingUp } from 'lucide-react'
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
    <main className="mx-auto max-w-7xl px-4 pb-20 pt-8 sm:px-6 sm:pt-14 lg:px-8">
      <section className="relative isolate mx-auto max-w-5xl overflow-hidden rounded-[2rem] border border-[#e3ebe4] bg-white px-5 py-12 shadow-[0_18px_65px_rgba(32,72,53,0.07)] sm:px-10 sm:py-16 lg:px-16">
        <div aria-hidden="true" className="soft-grid pointer-events-none absolute inset-x-0 top-0 -z-10 h-64 opacity-70" />
        <div aria-hidden="true" className="pointer-events-none absolute -left-16 -top-20 -z-10 h-60 w-60 rounded-full bg-[#e4f1e8] blur-3xl" />
        <div aria-hidden="true" className="pointer-events-none absolute -right-20 bottom-0 -z-10 h-48 w-48 rounded-full bg-[#faeee4] blur-3xl" />

        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-2 rounded-full border border-[#dce9df] bg-[#f2f7f3] px-4 py-2 text-xs font-extrabold text-[#28624f] sm:text-sm">
            <Sparkles size={15} className="text-[#d28a52]" />
            همراه هوشمند رشد پیج تو
          </span>
          <h1 className="mt-6 text-3xl font-black leading-[1.45] tracking-tight text-[#183c32] sm:text-5xl lg:text-[3.5rem]">
            بهتر دیده شو،<span className="block text-[#bd7650]">هوشمندتر رشد کن</span>
          </h1>
          <p className="mx-auto mt-5 max-w-2xl text-sm leading-8 text-[#66756e] sm:text-lg">
            از آمار پیجت یک تصویر روشن بساز. تعامل، محتوای پربازده و قدم بعدی رشد را در یک گزارش ساده و کاربردی ببین.
          </p>

          <form onSubmit={submit} className="mx-auto mt-9 max-w-3xl rounded-[1.25rem] border border-[#e2e9e3] bg-white p-2 shadow-[0_10px_32px_rgba(28,60,46,0.09)] transition focus-within:border-[#9ab9a5] focus-within:shadow-[0_12px_36px_rgba(28,80,57,0.14)] sm:flex sm:items-center">
            <div className="min-w-0 flex-1 px-2 pt-1 text-right">
              <label htmlFor="analyze-target" className="mb-1 block text-xs font-bold text-[#536a5e]">آدرس یا نام کاربری پیج</label>
              <Input
                id="analyze-target"
                dir="ltr"
                value={target}
                onChange={(event) => setTarget(event.target.value)}
                placeholder="مثلاً @digikala"
                aria-label="لینک پیج یا نام کاربری"
                className="h-10 rounded-none border-0 bg-transparent px-0 text-left text-base font-medium text-[#263a33] shadow-none placeholder:text-[#a4afa8] hover:border-transparent focus-visible:ring-0 sm:text-lg"
              />
            </div>
            <button
              type="submit"
              disabled={!target.trim()}
              className="mt-2 inline-flex h-12 w-full items-center justify-center gap-2 rounded-xl bg-[#1d5548] px-6 text-sm font-extrabold text-white shadow-[0_5px_13px_rgba(28,77,62,0.2)] transition hover:-translate-y-0.5 hover:bg-[#17483d] disabled:cursor-not-allowed disabled:opacity-50 sm:mt-0 sm:w-auto sm:min-w-40"
            >
              شروع تحلیل <ArrowLeft size={17} />
            </button>
          </form>

          <div className="mt-4 flex flex-wrap items-center justify-center gap-x-2 gap-y-2 text-xs sm:text-sm">
            <span className="text-[#85918a]">برای شروع، یکی را امتحان کن:</span>
            {samples.map((sample) => (
              <button
                type="button"
                key={sample}
                onClick={() => setTarget(sample)}
                className="rounded-full border border-[#e4eae5] bg-white px-3 py-1.5 font-bold text-[#527062] transition hover:border-[#bfd4c5] hover:bg-[#f3f8f4] hover:text-[#1d5548]"
              >
                <span dir="ltr">{sample}</span>
              </button>
            ))}
          </div>

          {error && (
            <div role="alert" className="mx-auto mt-6 max-w-3xl rounded-xl border border-red-200 bg-red-50 px-5 py-4 text-right text-sm font-medium leading-7 text-red-700">
              {error}
            </div>
          )}

          <details className="group mx-auto mt-6 max-w-3xl text-right">
            <summary className="mx-auto flex w-fit cursor-pointer list-none items-center gap-2 rounded-full px-3 py-2 text-xs font-semibold text-[#87938c] transition hover:bg-[#f5f7f4] hover:text-[#52675b] [&::-webkit-details-marker]:hidden">
              <CircleHelp size={14} /> تنظیمات پیشرفته <ChevronDown size={14} className="transition group-open:rotate-180" />
            </summary>
            <div className="mt-2 flex flex-col gap-3 rounded-2xl border border-[#e8ede9] bg-[#fafbf9] p-4 sm:flex-row sm:justify-center sm:gap-7">
              <label className="flex cursor-pointer items-center gap-2 text-xs text-[#68766f] sm:text-sm">
                <input type="checkbox" checked={simulateFallback} onChange={(event) => setSimulateFallback(event.target.checked)} className="h-4 w-4 rounded accent-[#1d5548]" />
                شبیه‌سازی موتور داخلی (تست)
              </label>
              <label className="flex cursor-pointer items-center gap-2 text-xs text-[#68766f] sm:text-sm">
                <input type="checkbox" checked={forceRefresh} onChange={(event) => setForceRefresh(event.target.checked)} className="h-4 w-4 rounded accent-[#1d5548]" />
                تحلیل دوباره بدون کش
              </label>
            </div>
          </details>
        </div>

        <div className="mx-auto mt-10 grid max-w-3xl grid-cols-3 divide-x divide-x-reverse divide-[#e7ece8] border-t border-[#e7ece8] pt-6 text-center sm:mt-12">
          {[
            { icon: BarChart3, value: 'شفاف', label: 'آمار قابل فهم' },
            { icon: TrendingUp, value: 'کاربردی', label: 'قدم بعدی رشد' },
            { icon: LockKeyhole, value: 'امن', label: 'بدون رمز عبور' },
          ].map(({ icon: Icon, value, label }) => (
            <div key={label} className="px-2 sm:px-4">
              <Icon size={17} className="mx-auto text-[#669078]" />
              <p className="mt-2 text-xs font-extrabold text-[#315847] sm:text-sm">{value}</p>
              <p className="mt-0.5 text-[10px] text-[#89958e] sm:text-xs">{label}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mx-auto mt-10 grid max-w-5xl gap-4 sm:grid-cols-3 sm:gap-5">
        {[
          { icon: Bot, eyebrow: 'شناخت بهتر', title: 'تحلیل هوشمند', text: 'تعامل و عملکرد محتوایت را یک‌جا ببین و بفهم چه چیزی بهتر جواب می‌دهد.', tint: 'bg-[#eaf4ee] text-[#39765a]' },
          { icon: Lightbulb, eyebrow: 'ایده برای ادامه', title: 'پیشنهادهای تازه', text: 'ایده‌های محتوایی متناسب با حال‌وهوای پیجت برای قدم بعدی داشته باش.', tint: 'bg-[#fbf0e7] text-[#bd7951]' },
          { icon: Check, eyebrow: 'همیشه در دسترس', title: 'گزارش قابل اتکا', text: 'اگر سرویس هوش مصنوعی در دسترس نباشد، تحلیل با موتور داخلی ادامه پیدا می‌کند.', tint: 'bg-[#edf1f6] text-[#5a7790]' },
        ].map(({ icon: Icon, eyebrow, title, text, tint }) => (
          <Card key={title} className="surface-card p-5 sm:p-6">
            <div className="flex items-center gap-3">
              <span className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl ${tint}`}><Icon size={20} /></span>
              <div>
                <p className="text-[11px] font-bold text-[#919c95]">{eyebrow}</p>
                <h2 className="mt-0.5 text-base font-extrabold text-[#214238]">{title}</h2>
              </div>
            </div>
            <p className="mt-4 text-sm leading-7 text-[#718078]">{text}</p>
          </Card>
        ))}
      </section>
      <p className="mt-7 flex items-center justify-center gap-2 text-center text-xs text-[#9aa59e]">
        <LockKeyhole size={13} /> برای تحلیل، نیازی به وارد کردن رمز عبورت نیست.
      </p>
    </main>
  )
}
