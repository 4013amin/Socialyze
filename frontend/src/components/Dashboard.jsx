import { useState } from 'react'
import {
  ArrowRight, BarChart3, CalendarClock, Check, Copy, Heart, MessageCircle,
  Printer, RefreshCw, Sparkles, TrendingUp, Users, Verified,
} from 'lucide-react'
import {
  Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis,
} from 'recharts'
import { Card } from './ui/Card'
import { Badge } from './ui/Badge'
import { SectionHeader } from './ui/SectionHeader'
import { EmptyState } from './ui/Feedback'

const chartColors = ['#0f172a', '#b45309', '#f97316', '#6366f1', '#14b8a6']
const numberFormat = new Intl.NumberFormat('fa-IR')

function formatNumber(value) {
  return numberFormat.format(Number(value) || 0)
}

function Avatar({ src, name, size = 'large' }) {
  const [failed, setFailed] = useState(false)
  const sizeClass = size === 'small' ? 'h-12 w-12 text-sm' : 'h-24 w-24 text-3xl'
  if (!src || failed) {
    return (
      <span className={`${sizeClass} flex shrink-0 items-center justify-center rounded-full bg-[#0f172a] text-white font-black`}>
        {name?.trim()?.[0] || '؟'}
      </span>
    )
  }
  return (
    <img
      src={src}
      alt={name || 'تصویر پروفایل'}
      onError={() => setFailed(true)}
      className={`${sizeClass} shrink-0 rounded-full bg-slate-100 object-cover ring-4 ring-white`}
    />
  )
}

function ScoreGauge({ score = 0 }) {
  const safeScore = Math.min(100, Math.max(0, Number(score) || 0))
  const radius = 68
  const circumference = 2 * Math.PI * radius
  const color = safeScore >= 70 ? '#34d399' : safeScore >= 40 ? '#fbbf24' : '#fb7185'
  return (
    <div className="flex flex-col items-center justify-center gap-3">
      <div className="relative h-40 w-40">
        <svg viewBox="0 0 160 160" className="-rotate-90">
          <circle cx="80" cy="80" r={radius} fill="none" stroke="#334155" strokeWidth="12" />
          <circle
            cx="80"
            cy="80"
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth="12"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={circumference * (1 - safeScore / 100)}
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-4xl font-black text-white">{formatNumber(safeScore)}</span>
          <span className="mt-1 text-xs font-semibold text-slate-300">امتیاز سلامت /۱۰۰</span>
        </div>
      </div>
    </div>
  )
}

const StatCard = ({ icon: Icon, label, value, accent, subtitle }) => (
  <Card className="min-h-36 p-4 sm:p-5">
    <div className="flex h-full flex-col items-start">
      <div className="flex w-full items-center gap-3">
        <span className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg ${accent}`}>
          <Icon size={18} strokeWidth={2} />
        </span>
        <p className="text-sm font-semibold text-slate-600">{label}</p>
      </div>
      <p className="mt-4 max-w-full break-words text-2xl font-black leading-tight text-[#0f172a]">{value}</p>
      {subtitle && <p className="mt-2 text-xs leading-5 text-slate-400">{subtitle}</p>}
    </div>
  </Card>
)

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
  const dataAvailable = metrics.data_available !== false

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
    <main className="mx-auto max-w-7xl px-4 pb-20 pt-7 sm:px-6 lg:px-8">
      <div className="no-print mb-7 flex flex-wrap items-center justify-between gap-3">
        <button type="button" onClick={onBack} className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 transition-colors hover:border-slate-300 hover:bg-slate-50">
          <ArrowRight size={17} /> تحلیل پیج جدید
        </button>
        <div className="flex flex-wrap gap-2">
          <button type="button" onClick={onReanalyze} className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 transition-colors hover:border-slate-300 hover:bg-slate-50">
            <RefreshCw size={16} /> تحلیل مجدد
          </button>
          <button type="button" onClick={() => window.print()} className="inline-flex items-center gap-2 rounded-lg bg-[#0f172a] px-4 py-2.5 text-sm font-bold text-white shadow-sm transition-colors hover:bg-slate-800">
            <Printer size={16} /> چاپ / ذخیره PDF
          </button>
        </div>
      </div>

      {!dataAvailable && (
        <div role="status" className="mb-5 flex gap-3 rounded-2xl border border-amber-200 bg-amber-50 px-4 py-4 text-sm leading-7 text-amber-900 sm:px-5">
          <Sparkles size={19} className="mt-1 shrink-0 text-amber-700" />
          <p>{insights.data_warning || 'به اطلاعات زنده پیج دسترسی نداشتیم. آمار و امتیاز سلامت محاسبه نشده‌اند؛ ایده‌ها بر پایهٔ اطلاعات محدود هستند.'}</p>
        </div>
      )}

      <div className="grid gap-4 lg:grid-cols-[minmax(0,1.7fr)_minmax(280px,0.8fr)]">
        <Card className="overflow-hidden">
          <div className="h-1 bg-[#d97706]" />
          <div className="p-5 sm:p-7">
            <div className="flex flex-col gap-5 sm:flex-row sm:items-start">
              <Avatar src={dataAvailable ? page.profile_pic_url : ''} name={dataAvailable ? page.full_name || page.username : page.username} />
              <div className="min-w-0 flex-1 text-center sm:text-right">
                <div className="flex flex-wrap items-center justify-center gap-2 sm:justify-start">
                  <h1 className="max-w-full break-words text-2xl font-black text-[#0f172a]">
                    {dataAvailable ? page.full_name || page.username || 'پیج اینستاگرام' : `@${page.username || ''}`}
                  </h1>
                  {dataAvailable && page.is_verified && <Verified size={19} className="shrink-0 text-sky-600" aria-label="تأییدشده" />}
                </div>
                <a
                  href={`https://www.instagram.com/${(page.username || '').replace(/^@/, '')}/`}
                  target="_blank"
                  rel="noreferrer"
                  dir="ltr"
                  className="mt-1 inline-block text-sm font-semibold text-slate-500 transition-colors hover:text-[#b45309]"
                >
                  @{(page.username || '').replace(/^@/, '')}
                </a>
                <div className="mt-3 flex flex-wrap justify-center gap-2 sm:justify-start">
                  {dataAvailable && metrics.detected_niche && <Badge variant="outline">{metrics.detected_niche}</Badge>}
                  {page.data_source === 'demo_snapshot' && <Badge variant="warning">نمونه نمایشی</Badge>}
                  {!dataAvailable && <Badge variant="warning">دادهٔ زنده در دسترس نیست</Badge>}
                </div>
                <p className="mx-auto mt-4 max-w-2xl whitespace-pre-line text-sm leading-7 text-slate-600 sm:mx-0">
                  {dataAvailable ? page.bio || 'برای این پیج توضیحی ثبت نشده است.' : 'اطلاعات بیو و محتوای این پیج دریافت نشد.'}
                </p>
              </div>
            </div>

            {dataAvailable && <div className="mt-6 grid grid-cols-3 divide-x divide-x-reverse divide-slate-200 border-t border-slate-200 pt-5 text-center">
              {[
                ['پست', page.posts_count, BarChart3],
                ['دنبال‌کننده', page.followers_count, Users],
                ['دنبال‌شونده', page.following_count, Users],
              ].map(([label, value, Icon]) => (
                <div key={label} className="min-w-0 px-2">
                  <Icon size={16} className="mx-auto text-slate-400" />
                  <p className="mt-1.5 font-extrabold text-[#0f172a]">{formatNumber(value)}</p>
                  <p className="mt-0.5 text-xs text-slate-500">{label}</p>
                </div>
              ))}
            </div>}
          </div>
        </Card>

        <Card className="overflow-hidden border-slate-800 !bg-[#102321] p-5 text-white sm:p-6">
          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="text-sm font-bold text-white">امتیاز سلامت پیج</p>
              <p className="mt-1 text-xs text-slate-300">جمع‌بندی عملکرد محتوای اخیر</p>
            </div>
            <span className={`inline-flex shrink-0 items-center gap-1.5 rounded-full px-2.5 py-1.5 text-[11px] font-bold ${fallback ? 'bg-amber-100 text-amber-900' : 'bg-emerald-100 text-emerald-900'}`}>
              <Sparkles size={13} /> {fallback ? 'موتور داخلی' : 'هوش مصنوعی'}
            </span>
          </div>
          {dataAvailable ? (
            <>
              <div className="mt-3 flex justify-center"><ScoreGauge score={report.health_score} /></div>
              <p className="mt-1 text-center text-xs text-slate-300">مدل: <span className="font-bold text-white">{report.ai_model_used || 'موتور داخلی'}</span></p>
            </>
          ) : (
            <div className="my-10 text-center">
              <p className="text-sm font-bold text-white">امتیاز محاسبه نشد</p>
              <p className="mt-2 text-xs leading-6 text-slate-300">برای امتیاز واقعی، آمار و پست‌های پیج لازم است.</p>
              <p className="mt-4 text-xs text-slate-300">موتور پیشنهاددهنده: <span className="font-bold text-white">{report.ai_model_used || 'موتور داخلی'}</span></p>
            </div>
          )}
          {fallback && insights.fallback_reason && (
            <p className="mt-4 rounded-lg border border-amber-200/20 bg-amber-100/10 p-3 text-xs leading-6 text-amber-100">
              {insights.fallback_reason}
            </p>
          )}
        </Card>
      </div>

      {/* Stat cards */}
      {dataAvailable && <>
      <SectionHeader className="mt-9" title="آمار کلی پیج" description="خلاصه‌ی عملکرد پست‌های اخیر" />
      <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          icon={TrendingUp}
          label="نرخ تعامل"
          value={`${formatNumber(report.engagement_rate)}٪`}
          accent="bg-teal-50 text-teal-700"
          subtitle="لایک + کامنت به دنبال‌کننده"
        />
        <StatCard
          icon={Heart}
          label="میانگین لایک"
          value={formatNumber(report.avg_likes)}
          accent="bg-rose-50 text-rose-600"
          subtitle="میانگین لایک در پست‌های اخیر"
        />
        <StatCard
          icon={MessageCircle}
          label="میانگین کامنت"
          value={formatNumber(report.avg_comments)}
          accent="bg-orange-50 text-orange-700"
          subtitle="میانگین کامنت در پست‌های اخیر"
        />
        <StatCard
          icon={CalendarClock}
          label="تواتر انتشار"
          value={report.posting_frequency || '—'}
          accent="bg-sky-50 text-sky-700"
          subtitle="تعداد پست در هفته"
        />
      </div>

      {/* Charts */}
      <div className="mt-8 grid gap-4 lg:grid-cols-[minmax(0,1.5fr)_minmax(280px,0.85fr)]">
        <Card className="min-w-0 p-5 sm:p-6">
          <SectionHeader title="عملکرد پست‌های اخیر" description="مقایسه لایک و کامنت در ۱۰ تا ۱۲ پست اخیر." />
          {recentPosts.length ? (
            <div className="h-72 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={recentPosts} margin={{ top: 8, right: 8, left: -16, bottom: 4 }}>
                  <CartesianGrid stroke="#f1f5f9" vertical={false} />
                  <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} axisLine={false} tickLine={false} />
                  <Tooltip
                    content={({ active, payload }) => {
                      if (active && payload && payload.length) {
                        const item = payload[0].payload
                        return (
                          <div className="p-3 text-right">
                            <p className="text-xs font-bold text-slate-900">{item.label}</p>
                            <p className="text-xs text-slate-600">
                              لایک: {formatNumber(item.likes)} · کامنت: {formatNumber(item.comments)}
                            </p>
                            <p className="text-[10px] text-slate-400 dir-ltr">{item.date}</p>
                          </div>
                        )
                      }
                      return null
                    }}
                  />
                  <Bar dataKey="likes" name="لایک" fill="#0f172a" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="comments" name="کامنت" fill="#f97316" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <EmptyState title="داده‌ای برای نمایش وجود ندارد" description="نمودار پست‌های اخیر در گزارش موجود نیست." />
          )}
        </Card>
        <Card className="min-w-0 p-5 sm:p-6">
          <SectionHeader title="ترکیب فرمت محتوا" description="سهم ریز، اسلایدی و تک‌عکس در پست‌های اخیر." />
          {distribution.length ? (
            <>
              <div className="h-56 w-full" dir="ltr">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={distribution}
                      dataKey="count"
                      nameKey="name"
                      innerRadius={52}
                      outerRadius={78}
                      paddingAngle={3}
                    >
                      {distribution.map((item, index) => (
                        <Cell key={item.key || item.name || index} fill={chartColors[index % chartColors.length]} />
                      ))}
                    </Pie>
                    <Tooltip
                      content={({ active, payload }) => {
                        if (active && payload && payload.length) {
                          const item = payload[0].payload
                          return (
                            <div className="p-3 text-right">
                              <p className="text-xs font-bold text-slate-900">{item.name}</p>
                              <p className="text-xs text-slate-600">
                                تعداد: {formatNumber(item.count)} ({item.percentage}٪) ·
                                تعامل: {formatNumber(item.avg_engagement)}
                              </p>
                            </div>
                          )
                        }
                        return null
                      }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <ul className="mt-3 space-y-2">
                {distribution.map((item, index) => (
                  <li key={item.key || item.name || index} className="flex items-center justify-between gap-2 text-sm">
                    <span className="flex min-w-0 items-center gap-2 text-slate-600">
                      <i className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ backgroundColor: chartColors[index % chartColors.length] }} />
                      {item.name}
                    </span>
                    <span className="shrink-0 text-left text-right">
                      <b className="text-slate-900">{formatNumber(item.percentage)}٪</b>
                      <small className="block text-xs text-slate-400">تعامل {formatNumber(item.avg_engagement)}</small>
                    </span>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <EmptyState title="داده‌ای برای نمایش وجود ندارد" description="ترکیب فرمت محتوا در گزارش موجود نیست." />
          )}
        </Card>
      </div>
      </>}

      {/* Content summary */}
      <Card className="mt-8 p-5 sm:p-6">
        <div className="flex items-start gap-3">
          <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-[#0f172a]/5 text-[#0f172a] shadow-sm">
            <Sparkles size={20} />
          </span>
          <div>
            <h2 className="font-extrabold text-[#0f172a]">خلاصه لحن و محتوا</h2>
            <p className="mt-2 leading-7 text-slate-600">{insights.tone_summary || 'خلاصه‌ای برای این تحلیل ثبت نشده است.'}</p>
          </div>
        </div>
        {!!contentStats.top_hashtags?.length && (
          <div className="mt-6 flex flex-wrap gap-2">
            {contentStats.top_hashtags.map((tag) => (
              <span key={tag} dir="ltr" className="rounded-full border border-[#0f172a]/10 bg-white px-3 py-1.5 text-sm font-semibold text-[#0f172a] shadow-sm">
                {tag.startsWith('#') ? tag : `#${tag}`}
              </span>
            ))}
          </div>
        )}
        {dataAvailable && <div className="mt-6 flex flex-wrap gap-x-6 gap-y-3 border-t border-slate-200 pt-4 text-sm text-slate-600">
          <span>میانگین طول کپشن: <b className="text-[#0f172a]">{formatNumber(contentStats.avg_caption_length)}</b></span>
          <span>نسبت دعوت به اقدام: <b className="text-[#0f172a]">{formatNumber(contentStats.cta_ratio)}٪</b></span>
          <span>میانگین هشتگ: <b className="text-[#0f172a]">{formatNumber(contentStats.avg_hashtags)}</b></span>
        </div>}
      </Card>

      {/* Strengths & weaknesses */}
      <div className="mt-8 grid gap-4 md:grid-cols-2">
        <Card className="p-5 sm:p-6">
          <SectionHeader title="نقاط قوت" description="مواردی که پیج در آن‌ها خوب عمل می‌کند." className="mb-4" />
          <ul className="space-y-3">
            {(insights.strengths || []).map((item, index) => (
              <li key={`${item}-${index}`} className="flex gap-2 leading-7 text-slate-600">
                <Check size={17} className="mt-0.5 shrink-0 text-emerald-600" /> {item}
              </li>
            ))}
            {!insights.strengths?.length && <p className="mt-4 text-sm text-slate-400">موردی ثبت نشده است.</p>}
          </ul>
        </Card>
        <Card className="p-5 sm:p-6">
          <SectionHeader title="فرصت‌های بهبود" description="توصیه‌های قابل اجرا برای رشد پیج." className="mb-4" />
          <ul className="space-y-3">
            {(insights.weaknesses || []).map((item, index) => (
              <li key={`${item}-${index}`} className="flex gap-2 leading-7 text-slate-600">
                <span className="mt-0.5 text-amber-500">•</span> {item}
              </li>
            ))}
            {!insights.weaknesses?.length && <p className="mt-4 text-sm text-slate-400">موردی ثبت نشده است.</p>}
          </ul>
        </Card>
      </div>

      {/* Content ideas */}
      <section className="mt-9">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-black text-[#0f172a]">پیشنهادهای تولید محتوا</h2>
            <p className="mt-1 text-sm text-slate-600">{dataAvailable ? 'ایده‌هایی متناسب با حال‌وهوای پیجت' : 'ایده‌های عمومی تا زمان دسترسی به اطلاعات پیج'}</p>
          </div>
          <span className="inline-flex max-w-full items-center gap-2 rounded-lg border border-teal-200 bg-teal-50 px-3 py-2 text-sm font-bold leading-6 text-teal-900">
            <CalendarClock size={17} className="shrink-0" /> بهترین زمان انتشار: {insights.best_posting_time || metrics.best_posting_time || '—'}
          </span>
        </div>
        {copyError && (
          <div role="alert" className="mb-4 rounded-xl border border-amber-100 bg-amber-50 p-3 text-sm text-amber-800">
            {copyError}
          </div>
        )}
        <div className="grid gap-4 lg:grid-cols-3">
          {ideas.map((idea, index) => (
            <Card key={`${idea.title}-${index}`} className="flex min-w-0 flex-col transition-shadow hover:shadow-md">
              <div className="flex items-start justify-between gap-2 px-6 pt-5">
                <span className="rounded-full bg-pink-50 px-3 py-1 text-xs font-bold text-pink-700">{idea.format}</span>
                <button
                  type="button"
                  onClick={() => copyIdea(idea, index)}
                  aria-label={copied === index ? 'ایده کپی شد' : 'کپی ایده'}
                  className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-bold text-slate-600 transition-colors hover:bg-slate-50"
                >
                  {copied === index ? <Check size={14} className="text-emerald-600" /> : <Copy size={14} />}
                  {copied === index ? 'کپی شد!' : 'کپی ایده'}
                </button>
              </div>
              <div className="px-6 pt-4">
                <h3 className="text-lg font-extrabold leading-7 text-[#0f172a]">{idea.title}</h3>
                <div className="mt-3 rounded-lg border-r-2 border-amber-500 bg-amber-50/70 p-4">
                  <span className="text-xs font-bold text-amber-800">قلاب پیشنهادی</span>
                  <p className="mt-1 font-semibold leading-6 text-slate-700">{idea.hook}</p>
                </div>
                <p className="mt-3 leading-7 text-slate-600">{idea.description}</p>
                {!!idea.hashtags?.length && (
                  <div className="mt-4 flex flex-wrap gap-1.5">
                    {idea.hashtags.map((tag) => (
                      <span key={tag} dir="ltr" className="text-xs text-slate-600">
                        {tag.startsWith('#') ? tag : `#${tag}`}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </Card>
          ))}
          {!ideas.length && (
            <Card><EmptyState title="ایده‌ای ثبت نشده است" description="برای این گزارش پیشنهاد محتوایی وجود ندارد." /></Card>
          )}
        </div>
      </section>
    </main>
  )
}
