const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

function formatDetail(detail) {
  // FastAPI sends a string for our own errors (404, 502...) and a list for validation errors (422)
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((d) => {
        const field = (d.loc ?? []).slice(1).join('.')
        const message = String(d.msg).replace('Value error, ', '')
        return field ? `${field}: ${message}` : message
      })
      .join(' · ')
  }
  return null
}

async function request(path, options) {
  let response
  try {
    response = await fetch(`${API_URL}${path}`, options)
  } catch {
    throw new Error('Cannot reach the server. Is the backend running?')
  }

  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const body = await response.json()
      message = formatDetail(body.detail) ?? message
    } catch {
      // the body was not JSON: keep the default message
    }
    throw new Error(message)
  }

  return response.json()
}

const postJson = (path, payload) =>
  request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })

export const getBills = () => request('/bills/')
export const getAnalytics = (id, reduceKwh = 100) =>
  request(`/analytics/${id}?reduce_kwh=${reduceKwh}`)
export const getInsight = (id, language) => request(`/insights/${id}?language=${language}`)
export const createBill = (payload) => postJson('/bills/', payload)
export const sendChat = (payload) => postJson('/chat/', payload)

export const extractBill = (file) => {
  const body = new FormData()
  body.append('file', file)
  
  return request('/extract/', { method: 'POST', body })
}
export const getChatHistory = (billId) =>
  request(billId ? `/chat/history?bill_id=${billId}` : '/chat/history')

export const clearChatHistory = (billId) =>
  request(billId ? `/chat/history?bill_id=${billId}` : '/chat/history', { method: 'DELETE' })