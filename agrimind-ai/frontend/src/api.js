import { useState, useEffect, useCallback } from 'react'
const clientId = () => { let c = localStorage.getItem('agri_client'); if (!c) { c = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random()); localStorage.setItem('agri_client', c) } return c }
export async function api(path, { method = 'GET', body, form } = {}) {
  const headers = { 'X-Client-Id': clientId() }; if (body) headers['Content-Type'] = 'application/json'
  let r; try { r = await fetch(path, { method, headers, body: form || (body ? JSON.stringify(body) : undefined) }) } catch { throw new Error('Cannot reach the AgriMind backend. Is it running on port 8000?') }
  if (!r.ok) { let m = r.statusText; try { const j = await r.json(); m = typeof j.detail === 'string' ? j.detail : (j.detail || []).map(d => `${(d.loc || []).slice(-1)[0]}: ${d.msg}`).join('; ') } catch {} throw new Error(m) }
  return r.json()
}
export function useAnalyze() {   // run(fn) executes an API call and tracks loading / error / data
  const [s, set] = useState({ loading: false, error: '', data: null })
  const run = useCallback(async fn => { set({ loading: true, error: '', data: null }); try { set({ loading: false, error: '', data: await fn() }) } catch (e) { set({ loading: false, error: e.message, data: null }) } }, [])
  return [s, run]
}
export function useGet(path) {
  const [s, set] = useState({ loading: true, error: '', data: null })
  const load = useCallback(() => api(path).then(d => set({ loading: false, error: '', data: d })).catch(e => set({ loading: false, error: e.message, data: null })), [path])
  useEffect(() => { load() }, [load]); return [s, load]
}
