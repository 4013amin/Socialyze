import { useEffect, useState } from 'react'
import { motion } from 'motion/react'
import { Activity, Check, CheckCircle, CirclePlus, LoaderCircle, PlugZap, RefreshCw, Save, Settings, XCircle } from 'lucide-react'
import { createAIConfig, getAIConfigs, testAIConfig, updateAIConfig } from '../api/client'
import { Card } from './ui/Card'
import { Badge } from './ui/Badge'

const PROVIDERS = {
  openai: {
    name: 'OpenAI API',
    base_url: 'https://api.openai.com/v1',
    model_name: 'gpt-6-luna',
    price: 'حدود $0.10 ورودی و $0.50 خروجی برای هر یک‌میلیون توکن',
    keyPlaceholder: 'sk-proj-…',
  },
  openrouter: {
    name: 'OpenRouter',
    base_url: 'https://openrouter.ai/api/v1',
    model_name: 'openrouter/free',
    price: 'مدل رایگان (دسترسی و محدودیت وابسته به OpenRouter)',
    keyPlaceholder: 'sk-or-v1-…',
  },
  custom: {
    name: 'سرویس سازگار با OpenAI',
    base_url: '',
    model_name: '',
    price: 'هزینه را از ارائه‌دهندهٔ سرویس بررسی کن.',
    keyPlaceholder: 'کلید API',
  },
}

function providerFor(config) {
  if (config?.base_url?.includes('api.openai.com')) return 'openai'
  if (config?.base_url?.includes('openrouter.ai')) return 'openrouter'
  return 'custom'
}

export default function SettingsPage({ onBack }) {
  const [configs, setConfigs] = useState([])
  const [activeConfig, setActiveConfig] = useState(null)
  const [editingId, setEditingId] = useState(null)
  const [provider, setProvider] = useState('openai')
  const [name, setName] = useState(PROVIDERS.openai.name)
  const [baseUrl, setBaseUrl] = useState(PROVIDERS.openai.base_url)
  const [model, setModel] = useState(PROVIDERS.openai.model_name)
  const [apiKey, setApiKey] = useState('')
  const [keyConfigured, setKeyConfigured] = useState(false)
  const [forceFallback, setForceFallback] = useState(false)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [testing, setTesting] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  function fillForm(config, isActive = false) {
    const configProvider = providerFor(config)
    setEditingId(config?.id ?? null)
    setProvider(configProvider)
    setName(config?.name || PROVIDERS[configProvider].name)
    setBaseUrl(config?.base_url || PROVIDERS[configProvider].base_url)
    setModel(config?.model_name || PROVIDERS[configProvider].model_name)
    setApiKey('')
    setKeyConfigured(Boolean(config?.api_key_configured))
    setForceFallback(Boolean(config?.force_fallback_mode))
    if (isActive) setActiveConfig(config)
  }

  async function loadConfigs(selectedId = null) {
    setLoading(true)
    setError('')
    try {
      const data = await getAIConfigs()
      setConfigs(data)
      const active = data.find((config) => config.is_active) || null
      const selected = data.find((config) => config.id === selectedId) || active || data[0]
      setActiveConfig(active)
      if (selected) fillForm(selected)
      else fillForm(null)
    } catch (err) {
      setError(err.response?.data?.detail || 'دریافت اتصال‌ها با خطا مواجه شد.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { loadConfigs() }, [])

  function startNewConnection() {
    setError('')
    setNotice('')
    setEditingId(null)
    setProvider('openai')
    setName(PROVIDERS.openai.name)
    setBaseUrl(PROVIDERS.openai.base_url)
    setModel(PROVIDERS.openai.model_name)
    setApiKey('')
    setKeyConfigured(false)
    setForceFallback(false)
  }

  function changeProvider(nextProvider) {
    const preset = PROVIDERS[nextProvider]
    setProvider(nextProvider)
    setName(preset.name)
    setBaseUrl(preset.base_url)
    setModel(preset.model_name)
    setApiKey('')
    setKeyConfigured(false)
  }

  async function saveConfig(activate = false) {
    if (!editingId && !apiKey.trim()) {
      setError('برای ساخت اتصال جدید، کلید API همان سرویس را وارد کن.')
      setNotice('')
      return
    }
    setSaving(true)
    setError('')
    setNotice('')
    const willActivate = activate || (!editingId && configs.length === 0) || Boolean(activeConfig?.id === editingId && activeConfig?.is_active)
    const payload = {
      ...(editingId ? { id: editingId } : {}),
      name: name.trim(),
      base_url: baseUrl.trim(),
      model_name: model.trim(),
      ...(apiKey.trim() ? { api_key: apiKey.trim() } : {}),
      is_active: willActivate,
      force_fallback_mode: forceFallback,
    }
    try {
      const saved = editingId ? await updateAIConfig(payload) : await createAIConfig(payload)
      setNotice(willActivate ? 'اتصال ذخیره و فعال شد.' : 'اتصال ذخیره شد.')
      await loadConfigs(saved.id)
      fillForm(saved, saved.is_active)
    } catch (err) {
      setError(err.response?.data?.detail || 'ذخیرهٔ اتصال با خطا مواجه شد.')
    } finally {
      setSaving(false)
    }
  }

  async function activateConfig(config) {
    setSaving(true)
    setError('')
    setNotice('')
    try {
      await updateAIConfig({ id: config.id, is_active: true })
      await loadConfigs(config.id)
      setNotice('این اتصال برای تحلیل‌های بعدی فعال شد.')
    } catch (err) {
      setError(err.response?.data?.detail || 'فعال‌سازی اتصال انجام نشد.')
    } finally {
      setSaving(false)
    }
  }

  async function runConnectionTest() {
    if (!editingId) {
      setError('اول اتصال را ذخیره کن، بعد تست اتصال را بزن.')
      return
    }
    setTesting(true)
    setError('')
    setNotice('')
    try {
      const result = await testAIConfig(editingId)
      if (result.success) setNotice(result.detail)
      else setError(result.detail)
      await loadConfigs(editingId)
    } catch (err) {
      setError(err.response?.data?.detail || 'تست اتصال با خطا مواجه شد.')
    } finally {
      setTesting(false)
    }
  }

  const selectedPreset = PROVIDERS[provider]

  return (
    <main className="mx-auto max-w-7xl px-4 pb-20 pt-10 sm:px-6 lg:px-8">
      <div className="mb-7 flex flex-wrap items-end justify-between gap-3">
        <div>
          <span className="inline-flex items-center gap-2 rounded-full bg-[#eaf3ed] px-3 py-1.5 text-xs font-extrabold text-[#39694f]"><Settings size={15} /> تنظیمات هوشمند</span>
          <h1 className="mt-3 text-2xl font-black text-[#1c3f34] sm:text-3xl">مدیریت اتصال‌های هوش مصنوعی</h1>
          <p className="mt-1 text-sm text-[#829088]">اتصال بساز، مدل را انتخاب کن و قبل از تحلیل، دسترسی را تست کن.</p>
        </div>
        <button type="button" onClick={loadConfigs} disabled={loading} className="inline-flex items-center gap-2 rounded-xl border border-[#e3eae4] bg-white px-4 py-2.5 text-sm font-bold text-[#42604f] disabled:opacity-50">
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} /> تازه‌سازی
        </button>
      </div>

      {error && <div role="alert" className="mb-4 rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-sm leading-6 text-red-700">{error}</div>}
      {notice && <div role="status" className="mb-4 rounded-2xl border border-emerald-200 bg-emerald-50 px-5 py-4 text-sm leading-6 text-emerald-800">{notice}</div>}

      {loading ? (
        <div className="flex items-center justify-center gap-3 py-20 text-slate-500"><LoaderCircle className="animate-spin" /> در حال دریافت اتصال‌ها...</div>
      ) : (
        <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.65fr)]">
          <Card className="h-fit p-5 sm:p-6">
            <div className="flex items-center justify-between gap-3">
              <div><h2 className="text-lg font-extrabold text-slate-900">اتصال‌های ذخیره‌شده</h2><p className="mt-1 text-xs text-slate-500">هر بار یکی از اتصال‌ها فعال است.</p></div>
              <button type="button" onClick={startNewConnection} className="inline-flex items-center gap-1.5 rounded-lg bg-[#1d5548] px-3 py-2 text-xs font-bold text-white"><CirclePlus size={15} /> افزودن</button>
            </div>
            <div className="mt-4 space-y-2">
              {configs.map((config) => (
                <div key={config.id} className={`rounded-xl border p-3 ${editingId === config.id ? 'border-[#7ca58c] bg-[#f3f8f4]' : 'border-slate-200 bg-white'}`}>
                  <button type="button" onClick={() => { fillForm(config); setError(''); setNotice('') }} className="flex w-full items-center gap-3 text-right">
                    <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-slate-600"><Activity size={17} /></span>
                    <span className="min-w-0 flex-1"><span className="block truncate text-sm font-bold text-slate-800">{config.name}</span><span className="block truncate text-xs text-slate-500" dir="ltr">{config.model_name}</span></span>
                    {config.is_active && <Badge variant="success">فعال</Badge>}
                  </button>
                  {!config.is_active && <button type="button" disabled={saving} onClick={() => activateConfig(config)} className="mt-3 mr-12 rounded-md border border-slate-200 px-2.5 py-1 text-xs font-bold text-slate-600 hover:bg-slate-50 disabled:opacity-50">فعال‌سازی</button>}
                </div>
              ))}
              {!configs.length && <p className="rounded-xl bg-slate-50 p-4 text-sm leading-6 text-slate-600">هنوز اتصالی ثبت نشده. برای شروع OpenAI API را اضافه کن.</p>}
            </div>
            <div className="mt-5 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs leading-6 text-amber-900">
              اشتراک ChatGPT با API یکی نیست. اتصال OpenAI به کلید API و اعتبار جداگانه در پلتفرم OpenAI نیاز دارد.
            </div>
          </Card>

          <Card className="p-5 sm:p-6">
            <div className="mb-5 flex items-start justify-between gap-3">
              <div><h2 className="text-lg font-extrabold text-slate-900">{editingId ? 'ویرایش اتصال' : 'اتصال جدید'}</h2><p className="mt-1 text-sm text-slate-600">ارائه‌دهنده و مدل را برای تحلیل انتخاب کن.</p></div>
              {editingId && activeConfig?.id === editingId && activeConfig?.is_active && <Badge variant="success">اتصال فعال</Badge>}
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block text-sm font-semibold text-slate-700">نوع سرویس
                <select value={provider} onChange={(event) => changeProvider(event.target.value)} className="mt-1.5 h-11 w-full rounded-lg border border-slate-200 bg-white px-3 text-sm">
                  <option value="openai">OpenAI API</option><option value="openrouter">OpenRouter</option><option value="custom">سرویس سازگار با OpenAI</option>
                </select>
              </label>
              <label className="block text-sm font-semibold text-slate-700">نام اتصال
                <input value={name} onChange={(event) => setName(event.target.value)} className="mt-1.5 h-11 w-full rounded-lg border border-slate-200 px-3 text-sm" placeholder="مثلاً OpenAI کم‌هزینه" />
              </label>
              <label className="block text-sm font-semibold text-slate-700 sm:col-span-2">آدرس API
                <input dir="ltr" value={baseUrl} onChange={(event) => setBaseUrl(event.target.value)} className="mt-1.5 h-11 w-full rounded-lg border border-slate-200 px-3 text-left text-sm" placeholder="https://api.openai.com/v1" />
              </label>
              <label className="block text-sm font-semibold text-slate-700 sm:col-span-2">مدل
                <input dir="ltr" value={model} onChange={(event) => setModel(event.target.value)} className="mt-1.5 h-11 w-full rounded-lg border border-slate-200 px-3 text-left text-sm" placeholder="gpt-6-luna" />
              </label>
              <div className="rounded-lg border border-[#dce9df] bg-[#f4f8f4] px-3 py-2 text-xs leading-5 text-[#315847] sm:col-span-2">{selectedPreset.price}</div>
              <label className="block text-sm font-semibold text-slate-700 sm:col-span-2">کلید API
                <input type="password" autoComplete="new-password" value={apiKey} onChange={(event) => setApiKey(event.target.value)} className="mt-1.5 h-11 w-full rounded-lg border border-slate-200 px-3 text-left text-sm" placeholder={keyConfigured ? 'برای نگه‌داشتن کلید فعلی خالی بگذار' : selectedPreset.keyPlaceholder} />
                <span className="mt-1 block text-xs font-normal text-slate-500">{keyConfigured ? 'کلید فعلی در سرور ذخیره است و نمایش داده نمی‌شود.' : 'کلید فقط در بک‌اند ذخیره می‌شود و به مرورگر برگردانده نمی‌شود.'}</span>
              </label>
            </div>

            <label className="mt-5 flex cursor-pointer items-start gap-3 rounded-xl border border-slate-200 bg-slate-50 p-4">
              <input type="checkbox" checked={forceFallback} onChange={(event) => setForceFallback(event.target.checked)} className="mt-0.5 h-4 w-4 accent-[#1d5548]" />
              <span><span className="block text-sm font-bold text-slate-800">اجبار به موتور داخلی</span><span className="mt-1 block text-xs text-slate-500">برای استفاده از مدل انتخاب‌شده خاموش باشد.</span></span>
            </label>

            <div className="mt-5 flex flex-wrap gap-2">
              <motion.button type="button" onClick={() => saveConfig(false)} disabled={saving || !name.trim() || !baseUrl.trim() || !model.trim()} whileTap={{ scale: 0.98 }} className="inline-flex items-center gap-2 rounded-xl bg-[#1d5548] px-4 py-2.5 text-sm font-bold text-white disabled:opacity-50"><Save size={16} />{saving ? 'در حال ذخیره...' : 'ذخیره اتصال'}</motion.button>
              <motion.button type="button" onClick={() => saveConfig(true)} disabled={saving || !name.trim() || !baseUrl.trim() || !model.trim()} whileTap={{ scale: 0.98 }} className="inline-flex items-center gap-2 rounded-xl border border-[#1d5548] px-4 py-2.5 text-sm font-bold text-[#1d5548] disabled:opacity-50"><Check size={16} />ذخیره و فعال‌سازی</motion.button>
              <button type="button" onClick={runConnectionTest} disabled={testing || !editingId} className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-bold text-slate-700 disabled:opacity-50"><PlugZap size={16} />{testing ? 'در حال تست...' : 'تست اتصال'}</button>
              <button type="button" onClick={onBack} className="mr-auto rounded-xl px-4 py-2.5 text-sm font-bold text-slate-500">بازگشت</button>
            </div>
            <p className="mt-2 text-xs text-slate-500">تست اتصال یک درخواست کوتاه به مدل می‌فرستد و ممکن است هزینهٔ بسیار کمی داشته باشد.</p>

            {editingId && <div className="mt-5 grid gap-3 rounded-xl border border-slate-100 bg-slate-50 p-4 text-xs text-slate-600 sm:grid-cols-3">
              <span>درخواست‌ها: <b className="text-slate-800">{configs.find((item) => item.id === editingId)?.total_requests ?? 0}</b></span>
              <span>خطاها: <b className="text-slate-800">{configs.find((item) => item.id === editingId)?.failed_requests ?? 0}</b></span>
              <span>کلید: <b className="text-slate-800">{keyConfigured ? 'ثبت‌شده' : 'ثبت‌نشده'}</b></span>
              {configs.find((item) => item.id === editingId)?.last_error && <p className="leading-6 text-amber-800 sm:col-span-3">آخرین خطا: {configs.find((item) => item.id === editingId).last_error}</p>}
            </div>}
          </Card>
        </div>
      )}
    </main>
  )
}
