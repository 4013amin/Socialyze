import { lazy, Suspense, useState } from 'react'
import { analyzePage, getReportById } from './api/client'
import LandingPage from './components/LandingPage'
import LoadingStepper from './components/LoadingStepper'
import Navbar from './components/Navbar'

const Dashboard = lazy(() => import('./components/Dashboard'))
const HistoryPage = lazy(() => import('./components/HistoryPage'))
const SettingsPage = lazy(() => import('./components/SettingsPage'))

function getErrorMessage(error) {
  const detail = error.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((item) => item.msg || String(item)).join('، ')
  return 'در ارتباط با سرویس تحلیل مشکلی پیش آمد. لطفاً اتصال API را بررسی و دوباره تلاش کن.'
}

export default function App() {
  const [page, setPage] = useState('landing')
  const [report, setReport] = useState(null)
  const [error, setError] = useState('')
  const [lastTarget, setLastTarget] = useState('')

  async function handleAnalyze(options) {
    setPage('loading')
    setError('')
    setLastTarget(options.target)
    try {
      const result = await analyzePage(options)
      setReport(result)
      setPage('dashboard')
    } catch (requestError) {
      setError(getErrorMessage(requestError))
      setPage('landing')
    }
  }

  async function handleOpenReport(id) {
    setPage('loading')
    setError('')
    try {
      const result = await getReportById(id)
      setReport(result)
      setPage('dashboard')
    } catch (requestError) {
      setError(getErrorMessage(requestError))
      setPage('history')
    }
  }

  function showLanding() {
    setError('')
    setPage('landing')
  }

  return (
    <div dir="rtl" className="app-shell min-h-screen text-slate-900">
      <Navbar page={page} onNewAnalysis={showLanding} onHistory={() => { setError(''); setPage('history') }} onSettings={() => { setError(''); setPage('settings') }} />
      {page === 'landing' && <LandingPage onAnalyze={handleAnalyze} error={error} initialTarget={lastTarget} />}
      {page === 'loading' && <LoadingStepper />}
      <Suspense fallback={<LoadingStepper />}>
        {page === 'dashboard' && report && <Dashboard report={report} onBack={showLanding} onReanalyze={() => handleAnalyze({ target: lastTarget || `@${(report.page?.username || '').replace(/^@/, '')}`, forceRefresh: true, simulateFallback: false })} />}
        {page === 'history' && <HistoryPage onOpenReport={handleOpenReport} error={error} />}
        {page === 'settings' && <SettingsPage onBack={showLanding} />}
      </Suspense>
    </div>
  )
}
