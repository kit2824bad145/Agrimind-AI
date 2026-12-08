import { useState } from 'react'
import { Bar, Doughnut } from 'react-chartjs-2'
import { FlaskConical } from 'lucide-react'
import '../charts'
import { G, opts } from '../charts'; import { api, useAnalyze, useGet } from '../api'
import { Page, Card, Field, Select, Btn, ErrorBox, Empty, Pill, nums, fmt } from '../ui'
const F = [['n', 'Available Nitrogen', 'kg/ha', '280–560 = medium'], ['p', 'Available Phosphorus', 'kg/ha', '10–25 = medium'], ['k', 'Available Potassium', 'kg/ha', '110–280 = medium'], ['ph', 'Soil pH', '', '6.5–7.5 ideal'], ['oc', 'Organic carbon', '%', '0.5–0.75 = medium'], ['area_ha', 'Area', 'hectares', '']]
const tone = s => (s === 'low' || /strongly/.test(s) ? 'red' : s === 'high' || /moderately|alkaline/.test(s) ? 'amber' : 'green')
export default function Soil() {
  const [meta] = useGet('/api/meta'); const [v, setV] = useState({ crop: '', n: '', p: '', k: '', ph: '', oc: '', area_ha: '' }); const [s, run] = useAnalyze(); const d = s.data
  return (<Page title="Smart Soil Analysis" sub="Enter your soil-test (Soil Health Card) values to find deficiencies and get a fertiliser plan for your crop.">
    <div className="grid gap-5 lg:grid-cols-3"><Card title="Soil test values"><form className="space-y-3" onSubmit={e => { e.preventDefault(); run(() => api('/api/soil/analyze', { method: 'POST', body: nums(v) })) }}>
      <Select label="Crop you will grow" required value={v.crop} onChange={e => setV({ ...v, crop: e.target.value })}><option value="">Select crop…</option>{(meta.data?.soil_crops || []).map(c => <option key={c} value={c}>{c}</option>)}</Select>
      {F.map(([k, l, u, h]) => <Field key={k} label={l} unit={u} hint={h} value={v[k]} onChange={e => setV({ ...v, [k]: e.target.value })} />)}<Btn loading={s.loading}><FlaskConical size={16} />Analyse soil</Btn></form><ErrorBox msg={s.error} /></Card>
      <div className="space-y-5 lg:col-span-2">{!d ? <Empty icon={FlaskConical} text="Enter your soil-test values. Nutrient status, health score and a fertiliser plan will appear here." /> : <>
        <div className="grid gap-4 md:grid-cols-3"><Card title="Soil health index"><div className="relative mx-auto h-40 w-40"><Doughnut data={{ datasets: [{ data: [d.health_score, 100 - d.health_score], backgroundColor: [d.health_score >= 70 ? G[0] : d.health_score >= 50 ? '#F59E0B' : '#EF4444', '#E6F0E8'], borderWidth: 0 }] }} options={{ cutout: '75%', plugins: { legend: { display: false }, tooltip: { enabled: false } } }} />
          <div className="font-display absolute inset-0 grid place-items-center text-3xl font-extrabold">{d.health_score}</div></div><p className="mt-2 text-center text-xs text-green-900/60">Indicative index (0–100)</p></Card>
          <Card title="Nutrient status" className="md:col-span-2"><div className="grid grid-cols-2 gap-3 text-sm">{[['Nitrogen', d.status.N], ['Phosphorus', d.status.P], ['Potassium', d.status.K], ['Soil pH', d.status.pH], ['Organic carbon', d.status.OC]].map(([a, b]) => <div key={a} className="flex items-center justify-between rounded-xl bg-green-50 px-3 py-2"><span>{a}</span><Pill tone={tone(b)}>{b}</Pill></div>)}</div></Card></div>
        <Card title="Recommendations"><ul className="list-disc space-y-1.5 pl-5 text-sm">{d.advice.map(a => <li key={a}>{a}</li>)}</ul></Card>
        <Card title={`Fertiliser plan for ${d.crop} (${d.area_ha} ha)`}><div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-xs uppercase text-green-900/60"><th className="py-2">Fertiliser</th><th>Per hectare</th><th>For your area</th></tr></thead><tbody>
          {d.fertilizers.map(f => <tr key={f.name} className="border-t" style={{ borderColor: '#E6F0E8' }}><td className="py-2.5 font-medium">{f.name}</td><td>{fmt(f.kg_ha, 0)} kg</td><td className="font-semibold">{fmt(f.kg_total, 0)} kg</td></tr>)}</tbody></table></div>
          <div className="mt-4 h-52"><Bar data={{ labels: ['N', 'P₂O₅', 'K₂O'], datasets: [{ label: 'Standard dose', data: Object.values(d.target_dose_kg_ha), backgroundColor: G[2], borderRadius: 8 }, { label: 'Adjusted for your soil', data: Object.values(d.adjusted_dose_kg_ha).map(x => +x.toFixed(1)), backgroundColor: G[0], borderRadius: 8 }] }} options={opts({ plugins: { legend: { display: true } } })} /></div>
          <ul className="mt-3 space-y-1 text-xs text-green-900/60">{d.notes.map(n => <li key={n}>• {n}</li>)}</ul></Card></>}</div></div></Page>)
}
