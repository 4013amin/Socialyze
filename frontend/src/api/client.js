import axios from 'axios'

const client = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  headers: { 'Content-Type': 'application/json' },
})

export async function analyzePage({ target, forceRefresh = false, simulateFallback = false }) {
  const { data } = await client.post('/analyze/', {
    target,
    force_refresh: forceRefresh,
    simulate_fallback: simulateFallback,
  })
  return data
}

export async function getHistory() {
  const { data } = await client.get('/history/')
  return data
}

export async function getReportById(id) {
  const { data } = await client.get(`/reports/${id}/`)
  return data
}

export async function getAIStatus() {
  const { data } = await client.get('/status/')
  return data
}
