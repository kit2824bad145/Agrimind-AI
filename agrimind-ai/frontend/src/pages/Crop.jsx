import { useState } from 'react'
import { Bar } from 'react-chartjs-2'
import { CheckCircle2, AlertTriangle, XCircle, Sprout } from 'lucide-react'
import '../charts'
import { G, opts } from '../charts'; import { api, useAnalyze } from '../api'
import { Page, Card, Field, Btn, ErrorBox, Meter, ModelNote, Empty, nums } from '../ui'
const F = [['n', 'Nitrogen (N)', 'kg/ha', '0–140'], ['p', 'Phosphorus (P)', 'kg/ha', '5–145'], ['k', 'Potassium (K)', 'kg/ha', '5–205'], ['temperature', 'Temperature', '°C', '8–44'], ['humidity', 'Humidity', '%', '14–100'], ['ph', 'Soil pH', '', '3.5–9.5'], ['rainfall', 'Rainfall', 'mm', '20–300']]
const SAMPLE = { n: 90, p: 42, k: 43, temperature: 21, humidity: 82, ph: 6.5, rainfall: 203 }
const ICON = { ideal: <CheckCircle2 size={16} className="text-green-600" />, acceptable: <AlertTriangle size={16} className="text-amber-500" />, outside: <XCircle size={16} className="text-red-500" /> }
export default function Crop() {
  const [v, setV] = useState(Object.fromEntries(F.map(f => [f[0], '']))); const [s, run] = useAnalyze(); const d = s.data
  return (<Page title="Intelligent Crop Recommendation" sub="Enter your soil and climate values. The ML model ranks the most suitable crops and explains each choice.">
    <div className="grid gap-5 lg:grid-cols-3">
      <Card title="Your field data" right={<button type="button" className="text-xs font-semibold text-green-700 hover:underline" onClick={() => setV(SAMPLE)}>Fill example values</button>}>
        <form className="space-y-3" onSubmit={e => { e.preventDefault(); run(() => api('/api/crop/recommend', { method: 'POST', body: nums(v) })) }}>
          {F.map(([k, l, u, h]) => <Field key={k} label={l} unit={u} hint={h} value={v[k]} onChange={e => setV({ ...v, [k]: e.target.value })} />)}
          <Btn loading={s.loading}><Sprout size={16} />Recommend crops</Btn></form><ErrorBox msg={s.error} />
        <p className="mt-3 text-[11px] text-green-900/50">N, P, K use the scale of the public Crop Recommendation dataset (not lab soil-test kg/ha).</p></Card>
      <div className="space-y-5 lg:col-span-2">{!d ? <Empty icon={Sprout} text="Enter your values and press “Recommend crops”. Your top 3 crops and the reasons will appear here." /> : <>
        <div className="grid gap-4 md:grid-cols-3">{d.top3.map((c, i) => <div key={c.crop} className={`card fade ${i === 0 ? 'ring-2 ring-green-500' : ''}`}><div className="text-xs font-semibold text-green-700">#{i + 1} {i === 0 ? 'BEST MATCH' : ''}</div>
          <div className="font-display mt-1 text-2xl font-extrabold capitalize">{c.crop}</div><div className="mb-2 text-sm text-green-900/70">{(c.probability * 100).toFixed(1)}% model confidence</div><Meter value={c.probability} /></div>)}</div>
        <Card title="Model confidence"><div className="h-52"><Bar data={{ labels: d.top3.map(c => c.crop), datasets: [{ data: d.top3.map(c => +(c.probability * 100).toFixed(1)), backgroundColor: G, borderRadius: 10 }] }} options={opts({ scales: { y: { max: 100, beginAtZero: true, title: { display: true, text: '%' } } } })} /></div></Card>
        {d.top3.map((c, i) => <Card key={c.crop} title={`Why ${c.crop} ${i === 0 ? 'is the best match' : 'is suitable'}`}><ul className="space-y-2 text-sm">{c.reasons.map(r => <li key={r.feature} className="flex gap-2">{ICON[r.status]}<span>{r.message}</span></li>)}</ul></Card>)}
        <ModelNote m={d.model} /></>}</div></div></Page>)
}
