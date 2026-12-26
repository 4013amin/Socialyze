import { useEffect, useState } from 'react'
import { BarChart3, Check, FileText, ScanSearch, ShieldCheck, Sparkles } from 'lucide-react'

const steps = [
  { label: 'دریافت اطلاعات پیج', hint: 'خواندن پروفایل و پست‌های اخیر از اینستاگرام', icon: ScanSearch },
  { label: 'تحلیل آمار و تعامل', hint: 'محاسبه نرخ تعامل، نظم انتشار و توزیع فرمت‌ها', icon: BarChart3 },
  { label: 'بررسی محتوای منتشرشده', hint: 'بررسی کپشن‌ها، هشتگ‌ها و لحن پیج', icon: FileText },
  { label: 'آماده‌سازی گزارش هوشمند', hint: 'نوشتن نقاط قوت، ضعف و ایده‌های محتوا', icon: Sparkles },
]

const STEP_PROGRESS = [14, 40, 66, 92]
const STEP_DELAYS = [1700, 2300, 2700]

const RING_RADIUS = 70
const RING_CIRCUMFERENCE = 2 * Math.PI * RING_RADIUS

function formatPercent(value) {
  return `${value.toLocaleString('fa-IR')}٪`
}

export default function LoadingStepper() {
  const [active, setActive] = useState(0)

  useEffect(() => {
    const timers = []
    let elapsed = 0
    STEP_DELAYS.forEach((delay, index) => {
      elapsed += delay
      timers.push(window.setTimeout(() => setActive(index + 1), elapsed))
    })
    return () => timers.forEach((timer) => window.clearTimeout(timer))
  }, [])

  const progress = STEP_PROGRESS[active] ?? STEP_PROGRESS[STEP_PROGRESS.length - 1]
  const dashOffset = RING_CIRCUMFERENCE * (1 - progress / 100)

  return (
    <main className="mx-auto flex min-h-[74vh] max-w-2xl items-center justify-center px-4 py-10" role="status" aria-live="polite">
      <section className="relative isolate w-full overflow-hidden rounded-[2rem] border border-[#e3ebe4] bg-white px-5 py-10 text-center shadow-[0_22px_60px_rgba(28,55,46,0.09)] sm:px-10 sm:py-12">
        <div aria-hidden="true" className="soft-grid pointer-events-none absolute inset-x-0 top-0 -z-10 h-56 opacity-60" />
        <div aria-hidden="true" className="loading-blob pointer-events-none absolute -right-16 -top-16 -z-10 h-56 w-56 rounded-full bg-[#dcefe3] blur-3xl" />
        <div aria-hidden="true" className="loading-blob loading-blob-slow pointer-events-none absolute -bottom-20 -left-16 -z-10 h-52 w-52 rounded-full bg-[#fbeadc] blur-3xl" />

        <div className="relative mx-auto flex h-40 w-40 items-center justify-center">
          <span aria-hidden="true" className="loading-breathe absolute inset-0 rounded-full bg-[#2b7a63]/15 blur-2xl" />
          <span aria-hidden="true" className="loading-ring-pulse absolute inset-4 rounded-full border border-[#7fb39c]" />
          <span aria-hidden="true" className="loading-orbit absolute -inset-2 rounded-full border border-dashed border-[#cddfd4]" />

          <svg aria-hidden="true" viewBox="0 0 160 160" className="absolute inset-0 -rotate-90">
            <defs>
              <linearGradient id="loading-ring-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#2f8a6e" />
                <stop offset="100%" stopColor="#d99a63" />
              </linearGradient>
            </defs>
            <circle cx="80" cy="80" r={RING_RADIUS} fill="none" stroke="#e8f0ea" strokeWidth="6" />
            <circle
              cx="80"
              cy="80"
              r={RING_RADIUS}
              fill="none"
              stroke="url(#loading-ring-gradient)"
              strokeWidth="6"
              strokeLinecap="round"
              strokeDasharray={RING_CIRCUMFERENCE}
              strokeDashoffset={dashOffset}
              className="transition-[stroke-dashoffset] duration-1000 ease-out"
            />
          </svg>

          <span aria-hidden="true" className="absolute inset-0 transition-transform duration-1000 ease-out" style={{ transform: `rotate(${progress * 3.6}deg)` }}>
            <span className="absolute left-1/2 top-[3px] h-3.5 w-3.5 -translate-x-1/2 rounded-full bg-[#2f8a6e] shadow-[0_0_0_4px_rgba(47,138,110,0.18),0_0_16px_rgba(47,138,110,0.65)]" />
          </span>

          <span className="loading-float relative flex h-24 w-24 items-center justify-center rounded-[1.75rem] bg-gradient-to-br from-[#143d35] via-[#1d5548] to-[#2f7a63] text-white shadow-[0_18px_38px_-12px_rgba(23,76,67,0.65)] ring-1 ring-white/15">
            <Sparkles size={38} className="animate-pulse" />
            <span aria-hidden="true" className="absolute inset-x-3 top-1.5 h-8 rounded-full bg-white/10 blur-md" />
          </span>
        </div>

        <h1 className="loading-title mt-7 text-2xl font-black sm:text-[1.85rem]">در حال تحلیل پیج...</h1>
        <p className="mx-auto mt-2 max-w-md text-sm leading-7 text-[#64736e]">چند لحظه صبر کن؛ داریم گزارش اختصاصی‌ات رو آماده می‌کنیم.</p>

        <div className="mx-auto mt-8 w-full max-w-md">
          <div className="mb-2 flex items-center justify-between text-xs font-bold text-[#7d8b85]">
            <span>مرحله {(active + 1).toLocaleString('fa-IR')} از {steps.length.toLocaleString('fa-IR')}</span>
            <span>{formatPercent(progress)}</span>
          </div>
          <div className="relative h-1.5 overflow-hidden rounded-full bg-[#e8f0ea]">
            <div
              className="absolute inset-y-0 right-0 rounded-full bg-gradient-to-l from-[#1d5548] to-[#4aa384] transition-[width] duration-1000 ease-out"
              style={{ width: `${progress}%` }}
            />
            <div aria-hidden="true" className="loading-bar-shine absolute inset-y-0 w-1/3 bg-gradient-to-r from-transparent via-white/60 to-transparent" />
          </div>
        </div>

        <ol className="mx-auto mt-8 w-full max-w-md space-y-2.5">
          {steps.map((step, index) => {
            const StepIcon = step.icon
            const state = index < active ? 'done' : index === active ? 'active' : 'upcoming'
            return (
              <li
                key={step.label}
                className={`flex items-center gap-3 rounded-2xl border px-4 py-3 text-right transition-all duration-500 ${
                  state === 'active'
                    ? 'border-[#cfe4d9] bg-[#f2f8f4] shadow-[0_8px_20px_rgba(29,85,72,0.08)]'
                    : state === 'done'
                      ? 'border-[#e2ece5] bg-white'
                      : 'border-transparent opacity-55'
                }`}
              >
                <span
                  className={`relative flex h-9 w-9 shrink-0 items-center justify-center rounded-xl transition-colors duration-500 ${
                    state === 'done'
                      ? 'bg-[#e3f3ec] text-[#1d7a5f]'
                      : state === 'active'
                        ? 'bg-[#1d5548] text-white'
                        : 'bg-[#eef3ef] text-[#95a49d]'
                  }`}
                >
                  {state === 'done' ? (
                    <Check size={18} strokeWidth={3} className="loading-check-pop" />
                  ) : state === 'active' ? (
                    <>
                      <StepIcon size={17} />
                      <span aria-hidden="true" className="loading-spin-ring absolute -inset-1 rounded-xl border-2 border-transparent border-t-[#d99a63]" />
                    </>
                  ) : (
                    <StepIcon size={17} />
                  )}
                </span>
                <span
                  className={`flex-1 text-sm font-bold transition-colors duration-500 ${
                    state === 'done' ? 'text-[#4c6459]' : state === 'active' ? 'text-[#173c33]' : 'text-[#89968f]'
                  }`}
                >
                  {step.label}
                </span>
                {state === 'active' ? (
                  <span aria-hidden="true" className="flex items-center gap-1">
                    <span className="loading-dot h-1.5 w-1.5 rounded-full bg-[#2f8a6e]" />
                    <span className="loading-dot h-1.5 w-1.5 rounded-full bg-[#2f8a6e] [animation-delay:150ms]" />
                    <span className="loading-dot h-1.5 w-1.5 rounded-full bg-[#2f8a6e] [animation-delay:300ms]" />
                  </span>
                ) : state === 'done' ? (
                  <span className="text-[11px] font-bold text-[#7d968a]">انجام شد</span>
                ) : null}
              </li>
            )
          })}
        </ol>

        <p className="mx-auto mt-7 flex max-w-md items-start justify-center gap-2 rounded-2xl border border-amber-200/70 bg-amber-50/60 px-4 py-3 text-xs leading-6 text-[#8a6230]">
          <ShieldCheck size={16} className="mt-0.5 shrink-0 text-[#b97732]" />
          اگر موتور هوش مصنوعی در دسترس نباشد، سیستم به‌صورت خودکار به موتور پشتیبان داخلی تغییر می‌کند.
        </p>
      </section>
    </main>
  )
}
