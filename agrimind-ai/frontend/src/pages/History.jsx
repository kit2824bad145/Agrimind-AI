import { useState } from 'react'
import { Trash2, History as H } from 'lucide-react'
import { api, useGet } from '../api'
import { Page, Card, Empty, ErrorBox, Pill } from '../ui'
const K = { crop: 'Crop recommendation', yield: 'Yield prediction', soil: 'Soil analysis', disease: 'Disease detection', weather: 'Weather lookup' }
export const summary = (h) => { const o = h.output; switch (h.kind) {
  case 'crop': return `Top crop: ${o.top3?.[0]?.crop} (${(o.top3?.[0]?.probability * 100).toFixed(0)}%)`
  case 'yield': return `${h.inputs.crop}: ${o.yield_t_ha?.toFixed(2)} t/ha, ${o.production_t?.toFixed(1)} t total`
  case 'soil': return `${h.inputs.crop}: soil health ${o.health_score}/100`
  case 'disease': return `${o.crop}: ${o.disease} (${(o.confidence * 100).toFixed(0)}%)`
  case 'weather': return `${o.place}: ${Math.round(o.temp)}°C` ; default: return '' } }
export default function History() {
  const [kind, setKind] = useState(''); const [s, load] = useGet(`/api/history${kind ? '?kind=' + kind : ''}`); const [open, setOpen] = useState(null)
  return (<Page title="Analysis History" sub="Everything you have analysed on this device." right={<select className="input !w-auto" value={kind} onChange={e => setKind(e.target.value)}><option value="">All types</option>{Object.entries(K).map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select>}>
    <ErrorBox msg={s.error} />{s.data?.length === 0 && <Empty icon={H} text="No analyses yet. Use any module and your results will be saved here." />}
    <div className="space-y-3">{s.data?.map(h => <Card key={h.id}><div className="flex flex-wrap items-center justify-between gap-2"><div><Pill>{K[h.kind]}</Pill><span className="ml-2 text-sm font-medium">{summary(h)}</span><div className="mt-1 text-xs text-green-900/50">{new Date(h.created + 'Z').toLocaleString()}</div></div>
      <div className="flex gap-2"><button className="btn-ghost !py-1.5 text-xs" onClick={() => setOpen(open === h.id ? null : h.id)}>{open === h.id ? 'Hide' : 'Inputs'}</button><button className="btn-ghost !py-1.5 text-red-600" aria-label="Delete" onClick={() => api(`/api/history/${h.id}`, { method: 'DELETE' }).then(load)}><Trash2 size={14} /></button></div></div>
      {open === h.id && <pre className="mt-3 overflow-x-auto rounded-xl bg-green-50 p-3 text-xs">{JSON.stringify(h.inputs, null, 2)}</pre>}</Card>)}</div></Page>)
}
