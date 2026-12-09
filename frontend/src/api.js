// api.js - FastAPI backend ko call karne wala client
export const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export async function analyzeFile(file) {
  const ctrl = new AbortController()
  const timer = setTimeout(() => ctrl.abort(), 300000) // LLM slow hai, 5 min timeout
  const fd = new FormData()
  fd.append('file', file, file.name) // field ka naam 'file' (backend: file: UploadFile)
  try {
    // Content-Type khud mat lagao, browser multipart boundary ke saath set karta hai
    const res = await fetch(`${API_URL}/analyze`, { method: 'POST', body: fd, signal: ctrl.signal })
    const body = await res.json().catch(() => null)
    if (!res.ok) throw new Error(body?.detail || `Server error ${res.status}`)
    return body
  } catch (e) {
    if (e.name === 'AbortError') throw new Error('Request timeout ho gayi. Thodi der baad dobara try karo.')
    if (e instanceof TypeError) throw new Error('Backend se connect nahi hua. Check karo ki uvicorn chal raha hai (port 8000).')
    throw e
  } finally {
    clearTimeout(timer)
  }
}
