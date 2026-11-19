import { useState } from 'react'
import {
  ArrowRight, BarChart3, CalendarClock, Check, Copy, Heart, MessageCircle,
  Printer, RefreshCw, Sparkles, TrendingUp, Users, Verified,
} from 'lucide-react'
import {
  Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis,
} from 'recharts'

const chartColors = ['#9333ea', '#ec4899', '#f97316', '#6366f1', '#14b8a6']
const numberFormat = new Intl.NumberFormat('fa-IR')

function formatNumber(value) {
  return numberFormat.format(Number(value) || 0)
}

function Avatar({ src, name, size = 'large' }) {
  const [failed, setFailed] = useState(false)
  const sizeClass = size === 'small' ? 'h-12 w-12 text-sm' : 'h-24 w-24 text-3xl'
  if (!src || failed) {
    return <span className={`${sizeClass} flex shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-purple-600 via-pink-500 to-orange-400 font-black text-white`}>{name?.trim()?.[0] || '؟'}</span>
  }
  return <img src={src} alt={name || 'تصویر پروفایل'} onError={() => setFailed(true)} className={`${sizeClass} shrink-0 rounded-full bg-slate-100 object-cover ring-4 ring-white`} />
}

function ScoreGauge({ score = 0 }) {
  const safeScore = Math.min(100, Math.max(0, Number(score) || 0))
  const radius = 68
  const circumference = 2 * Math.PI * radius
  return (
    <div className="relative mx-auto h-40 w-40">
      <svg viewBox="0 0 160 160" className="-rotate-90">
        <circle cx="80" cy="80" r={radius} fill="none" stroke="#f1f5f9" strokeWidth="12" />
        <circle cx="80" cy="80" r={radius} fill="none" stroke="url(#score-gradient)" strokeWidth="12" strokeLinecap="round" strokeDasharray={circumference} strokeDashoffset={circumference * (1 - safeScore / 100)} />
        <defs><linearGradient id="score-gradient"><stop stopColor="#9333ea" /><stop offset="1" stopColor="#ec4899" /></linearGradient></defs>
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-4xl font-black text-slate-900">{formatNumber(safeScore)}</span>
        <span className="mt-1 text-xs font-semibold text-slate-500">امتیاز سلامت</span>
      </div>
    </div>
  )
}

function Panel({ children, className = '' }) {
  return <section className={`rounded-3xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6 ${className}`}>{children}</section>
}

export default function Dashboard({ report, onBack, onReanalyze }) {
  const [copied, setCopied] = useState(null)
  const [copyError, setCopyError] = useState('')
  const page = report.page || {}
  const metrics = report.metrics_data || {}
  const insights = report.insights_data || {}
  const contentStats = metrics.content_stats || {}
  const recentPosts = metrics.charts?.recent_posts || []
  const distribution = metrics.charts?.format_distribution || []
  const ideas = (insights.content_ideas || []).slice(0, 3)
  const fallback = report.engine_mode === 'fallback'

  async function copyIdea(idea, index) {
    const text = `${idea.title}\n${idea.hook}\n${idea.description}\n${(idea.hashtags || []).join(' ')}`
    try {
      await navigator.clipboard.writeText(text)
      setCopied(index)
      setCopyError('')
      window.setTimeout(() => setCopied(null), 1800)
    } catch {
      setCopyError('کپی خودکار انجام نشد. لطفاً دسترسی مرورگر به کلیپ‌بورد را بررسی کن.')
    }
  }

  return (
    <main className="mx-auto max-w-7xl px-4 pb-16 pt-7 sm:px-6 lg:px-8">
      <div className="no-print mb-6 flex flex-wrap items-center justify-between gap-3">
        <button type="button" onClick={onBack} className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 hover:bg-slate-50"><ArrowRight size={17} /> تحلیل پیج جدید</button>
        <div className="flex flex-wrap gap-2">
          <button type="button" onClick={onReanalyze} className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 hover:bg-slate-50"><RefreshCw size={16} /> تحلیل مجدد</button>
          <button type="button" onClick={() => window.print()} className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-bold text-white hover:bg-slate-700"><Printer size={16} /> چاپ / PDF</button>
        </div>
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        <Panel className="lg:col-span-2">
          <div className="flex flex-col gap-5 sm:flex-row sm:items-start">
            <Avatar src={page.profile_pic_url} name={page.full_name || page.username} />
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="text-2xl font-black text-slate-900">{page.full_name || page.username || 'پیج اینستاگرام'}</h1>
                {page.is_verified && <Verified size={21} className="fill-sky-500 text-white" aria-label="تأییدشده" />}
                {metrics.detected_niche && <span className="rounded-full bg-purple-50 px-3 py-1 text-xs font-bold text-purple-700">{metrics.detected_niche}</span>}
                {page.data_source === 'demo_snapshot' && <span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-bold text-amber-700">نمونه نمایشی</span>}
              </div>
              <p dir="ltr" className="mt-1 text-right text-sm font-semibold text-slate-500">@{(page.username || '').replace(/^@/, '')}</p>
              <p className="mt-3 whitespace-pre-line leading-7 text-slate-600">{page.bio || 'برای این پیج توضیحی ثبت نشده است.'}</p>
              <div className="mt-5 grid grid-cols-3 gap-3 border-t border-slate-100 pt-4 text-center">
                {[
                  ['تعداد پست', page.posts_count, BarChart3],
                  ['فالوور', page.followers_count, Users],
                  ['فالووینگ', page.following_count, Users],
                ].map(([label, value, Icon]) => (
                  <div key={label}>
                    <Icon size={16} className="mx-auto text-slate-400" />
                    <p className="mt-1 font-extrabold text-slate-900">{formatNumber(value)}</p>
                    <p className="text-xs text-slate-500">{label}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </Panel>

        <Panel className="flex flex-col items-center justify-center text-center">
          <span className={`mb-3 inline-flex items-center gap-2 rounded-full px-3 py-2 text-xs font-extrabold ${fallback ? 'bg-amber-50 text-amber-800' : 'bg-purple-50 text-purple-800'}`}>
            {fallback ? '⚙️ تحلیل با موتور داخلی (Fallback Mode)' : '🤖 تحلیل‌شده با هوش مصنوعی (AI Mode)'}
          </span>
          <ScoreGauge score={report.health_score} />
          <p className="mt-3 text-xs text-slate-500">مدل تحلیل: <span className="font-bold text-slate-700">{report.ai_model_used || 'موتور داخلی'}</span></p>
          {fallback && insights.fallback_reason && <p className="mt-3 rounded-xl bg-amber-50 p-3 text-xs leading-6 text-amber-800">{insights.fallback_reason}</p>}
        </Panel>
      </div>

      <section className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { icon: TrendingUp, label: 'نرخ تعامل', value: `${formatNumber(report.engagement_rate)}٪`, accent: 'text-purple-600 bg-purple-50' },
          { icon: Heart, label: 'میانگین لایک', value: formatNumber(report.avg_likes), accent: 'text-pink-600 bg-pink-50' },
          { icon: MessageCircle, label: 'میانگین کامنت', value: formatNumber(report.avg_comments), accent: 'text-orange-600 bg-orange-50' },
          { icon: CalendarClock, label: 'تواتر انتشار', value: report.posting_frequency || '—', accent: 'text-indigo-600 bg-indigo-50' },
        ].map(({ icon: Icon, label, value, accent }) => (
          <Panel key={label} className="!p-5">
            <span className={`flex h-10 w-10 items-center justify-center rounded-xl ${accent}`}><Icon size={19} /></span>
            <p className="mt-4 text-sm text-slate-500">{label}</p>
            <p className="mt-1 text-xl font-black text-slate-900">{value}</p>
          </Panel>
        ))}
      </section>

      <div className="mt-5 grid gap-5 lg:grid-cols-3">
        <Panel className="lg:col-span-2">
          <h2 className="mb-5 flex items-center gap-2 text-lg font-extrabold text-slate-900"><BarChart3 size={20} className="text-purple-600" /> عملکرد پست‌های اخیر</h2>
          {recentPosts.length ? (
            <div className="h-72 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={recentPosts} margin={{ top: 8, right: 8, left: -16, bottom: 4 }}>
                  <CartesianGrid stroke="#f1f5f9" vertical={false} />
                  <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Bar dataKey="likes" name="لایک" fill="#9333ea" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="comments" name="کامنت" fill="#f97316" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : <p className="py-16 text-center text-sm text-slate-400">داده‌ای برای نمایش نمودار وجود ندارد.</p>}
        </Panel>
        <Panel>
          <h2 className="mb-5 text-lg font-extrabold text-slate-900">ترکیب فرمت محتوا</h2>
          {distribution.length ? (
            <>
              <div className="h-48 w-full" dir="ltr">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={distribution} dataKey="count" nameKey="name" innerRadius={52} outerRadius={78} paddingAngle={3}>
                      {distribution.map((item, index) => <Cell key={item.key || item.name || index} fill={chartColors[index % chartColors.length]} />)}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <ul className="mt-2 space-y-3">
                {distribution.map((item, index) => (
                  <li key={item.key || item.name || index} className="flex items-center justify-between gap-2 text-sm">
                    <span className="flex min-w-0 items-center gap-2 text-slate-600"><i className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ backgroundColor: chartColors[index % chartColors.length] }} />{item.name}</span>
                    <span className="shrink-0 text-left"><b className="text-slate-900">{formatNumber(item.percentage)}٪</b><small className="block text-xs text-slate-400">تعامل {formatNumber(item.avg_engagement)}</small></span>
                  </li>
                ))}
              </ul>
            </>
          ) : <p className="py-16 text-center text-sm text-slate-400">داده‌ای برای نمایش وجود ندارد.</p>}
        </Panel>
      </div>

      <Panel className="mt-5 bg-gradient-to-l from-purple-50 via-white to-pink-50">
        <div className="flex items-start gap-3">
          <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-white text-purple-700 shadow-sm"><Sparkles size={20} /></span>
          <div>
            <h2 className="font-extrabold text-slate-900">خلاصه لحن و محتوا</h2>
            <p className="mt-2 leading-7 text-slate-600">{insights.tone_summary || 'خلاصه‌ای برای این تحلیل ثبت نشده است.'}</p>
          </div>
        </div>
        {!!contentStats.top_hashtags?.length && <div className="mt-5 flex flex-wrap gap-2">{contentStats.top_hashtags.map((tag) => <span key={tag} dir="ltr" className="rounded-full border border-purple-100 bg-white px-3 py-1.5 text-sm font-semibold text-purple-700">{tag.startsWith('#') ? tag : `#${tag}`}</span>)}</div>}
        <div className="mt-5 flex flex-wrap gap-x-6 gap-y-2 border-t border-purple-100 pt-4 text-sm text-slate-600">
          <span>میانگین طول کپشن: <b className="text-slate-900">{formatNumber(contentStats.avg_caption_length)}</b></span>
          <span>نسبت دعوت به اقدام: <b className="text-slate-900">{formatNumber(contentStats.cta_ratio)}٪</b></span>
          <span>میانگین هشتگ: <b className="text-slate-900">{formatNumber(contentStats.avg_hashtags)}</b></span>
        </div>
      </Panel>

      <div className="mt-5 grid gap-5 md:grid-cols-2">
        <Panel>
          <h2 className="flex items-center gap-2 text-lg font-extrabold text-emerald-800"><Check size={20} /> نقاط قوت</h2>
          <ul className="mt-4 space-y-3">{(insights.strengths || []).map((item, index) => <li key={`${item}-${index}`} className="flex gap-2 leading-7 text-slate-600"><Check size={17} className="mt-1 shrink-0 text-emerald-600" />{item}</li>)}</ul>
          {!insights.strengths?.length && <p className="mt-4 text-sm text-slate-400">موردی ثبت نشده است.</p>}
        </Panel>
        <Panel>
          <h2 className="flex items-center gap-2 text-lg font-extrabold text-amber-800"><Sparkles size={19} /> فرصت‌های بهبود</h2>
          <ul className="mt-4 space-y-3">{(insights.weaknesses || []).map((item, index) => <li key={`${item}-${index}`} className="flex gap-2 leading-7 text-slate-600"><span className="mt-0.5 text-amber-500">•</span>{item}</li>)}</ul>
          {!insights.weaknesses?.length && <p className="mt-4 text-sm text-slate-400">موردی ثبت نشده است.</p>}
        </Panel>
      </div>

      <section className="mt-8">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div><h2 className="text-2xl font-black text-slate-900">پیشنهادهای تولید محتوا</h2><p className="mt-1 text-sm text-slate-500">ایده‌هایی متناسب با حال‌وهوای پیجت</p></div>
          <span className="inline-flex items-center gap-2 rounded-full bg-purple-50 px-4 py-2 text-sm font-bold text-purple-800"><CalendarClock size={17} /> بهترین زمان انتشار: {insights.best_posting_time || metrics.best_posting_time || '—'}</span>
        </div>
        {copyError && <p role="alert" className="mb-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-800">{copyError}</p>}
        <div className="grid gap-4 lg:grid-cols-3">
          {ideas.map((idea, index) => (
            <Panel key={`${idea.title}-${index}`} className="flex flex-col">
              <div className="flex items-start justify-between gap-2"><span className="rounded-full bg-pink-50 px-3 py-1 text-xs font-bold text-pink-700">{idea.format}</span><button type="button" onClick={() => copyIdea(idea, index)} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-bold text-slate-600 hover:bg-slate-50">{copied === index ? <Check size={14} /> : <Copy size={14} />}{copied === index ? 'کپی شد!' : 'کپی ایده'}</button></div>
              <h3 className="mt-4 text-lg font-extrabold leading-7 text-slate-900">{idea.title}</h3>
              <div className="mt-3 rounded-2xl bg-slate-50 p-4"><span className="text-xs font-bold text-purple-700">قلاب ۳ ثانیه‌ای</span><p className="mt-1 font-semibold leading-6 text-slate-700">{idea.hook}</p></div>
              <p className="mt-3 flex-1 leading-7 text-slate-600">{idea.description}</p>
              {!!idea.hashtags?.length && <div className="mt-4 flex flex-wrap gap-1.5">{idea.hashtags.map((tag) => <span key={tag} dir="ltr" className="text-xs text-purple-700">{tag.startsWith('#') ? tag : `#${tag}`}</span>)}</div>}
            </Panel>
          ))}
        </div>
        {!ideas.length && <Panel><p className="text-center text-slate-500">برای این گزارش ایده‌ای ثبت نشده است.</p></Panel>}
      </section>
    </main>
  )
}
