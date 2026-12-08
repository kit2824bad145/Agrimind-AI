import { useState } from 'react'
import { Bar } from 'react-chartjs-2'
import { LineChart as LC } from 'lucide-react'
import '../charts'
import { G, opts } from '../charts'; import { api, useAnalyze, useGet } from '../api'
import { Page, Card, Field, Select, Btn, ErrorBox, ModelNote, Empty, nums, fmt } from '../ui'
const F = [['rainfall', 'Season rainfall', 'mm'], ['temperature', 'Average temperature', '°C'], ['n', 'Nitrogen (N)', 'kg/ha'], ['p', 'Phosphorus (P)', 'kg/ha'], ['k', 'Potassium (K)', 'kg/ha'], ['ph', 'Soil pH', ''], ['area_ha', 'Cultivation area', 'hectares']]
export default function Yield() {
  const [meta] = useGet('/api/meta'); const [v, setV] = useState({ crop: '', rainfall: '', temperature: '', n: '', p: '', k: '', ph: '', area_ha: '' }); const [s, run] = useAnalyze(); const d = s.data
  const crops = meta.data?.yield_crops || []
  return (<Page title="Crop Yield Prediction" sub="Estimate yield per hectare and total production from your crop, soil, weather and area.">
    <div className="grid gap-5 lg:grid-cols-3"><Card title="Your farm data"><form className="space-y-3" onSubmit={e => { e.preventDefault(); run(() => api('/api/yield/predict', { method: 'POST', body: nums(v) })) }}>
      <Select label="Crop" required value={v.crop} onChange={e => setV({ ...v, crop: e.target.value })}><option value="">Select crop…</option>{crops.map(c => <option key={c} value={c}>{c}</option>)}</Select>
      {F.map(([k, l, u]) => <Field key={k} label={l} unit={u} value={v[k]} onChange={e => setV({ ...v, [k]: e.target.value })} />)}<Btn loading={s.loading}><LC size={16} />Predict yield</Btn></form><ErrorBox msg={s.error || meta.error} />
      <p className="mt-3 text-[11px] text-green-900/50">Rainfall = total rainfall during the crop season. N, P, K as in the Crop Recommendation page.</p></Card>
      <div className="space-y-5 lg:col-span-2">{!d ? <Empty icon={LC} text="Enter your farm details and press “Predict yield”. The estimate, likely range and production appear here." /> : <>
        <div className="grid gap-4 md:grid-cols-3">{[['Expected yield', `${fmt(d.yield_t_ha, 2)} t/ha`, `Likely ${fmt(d.range_t_ha[0], 2)}–${fmt(d.range_t_ha[1], 2)}`], ['Total production', `${fmt(d.production_t, 2)} t`, `For ${d.area_ha} ha · ${fmt(d.production_range_t[0], 1)}–${fmt(d.production_range_t[1], 1)} t`],
          ['Reference average', d.reference_avg_t_ha ? `${fmt(d.reference_avg_t_ha, 2)} t/ha` : '—', `Typical ${d.crop} yield in training data`]].map(([a, b, c]) => <div key={a} className="card fade"><div className="text-xs font-semibold uppercase tracking-wider text-green-700">{a}</div><div className="font-display mt-1 text-3xl font-extrabold">{b}</div><div className="mt-1 text-xs text-green-900/60">{c}</div></div>)}</div>
        <Card title="Your estimate vs reference average (t/ha)"><div className="h-52"><Bar data={{ labels: ['Your estimate', 'Reference average'], datasets: [{ data: [d.yield_t_ha, d.reference_avg_t_ha || 0], backgroundColor: [G[0], G[2]], borderRadius: 10 }] }} options={opts()} /></div></Card>
        <Card title="What-if: effect of changing each factor on yield (t/ha)"><div className="h-64"><Bar data={{ labels: d.sensitivity.map(x => `${x.factor} (${x.change})`), datasets: [{ label: 'Decrease', data: d.sensitivity.map(x => +x.minus.toFixed(3)), backgroundColor: '#F59E0B', borderRadius: 6 }, { label: 'Increase', data: d.sensitivity.map(x => +x.plus.toFixed(3)), backgroundColor: G[0], borderRadius: 6 }] }}
          options={opts({ plugins: { legend: { display: true } }, scales: { y: { grid: { color: '#E6F0E8' } }, x: { grid: { display: false } } } })} /></div><p className="mt-2 text-xs text-green-900/60">Computed by re-running the model with each input changed by the amount shown.</p></Card>
        <ModelNote m={d.model} /><p className="text-xs text-green-900/60">The range comes from the model's errors on held-out data. Area scales production; it does not change yield per hectare.</p></>}</div></div></Page>)
}
