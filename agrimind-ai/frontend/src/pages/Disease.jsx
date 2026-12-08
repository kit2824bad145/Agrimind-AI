import { useState } from 'react'
import { Bar } from 'react-chartjs-2'
import { ScanSearch, UploadCloud, ShieldCheck, Stethoscope, Info } from 'lucide-react'
import '../charts'
import { G, opts } from '../charts'; import { api, useAnalyze } from '../api'
import { Page, Card, Btn, ErrorBox, Empty, Pill, Meter } from '../ui'
export default function Disease() {
  const [file, setFile] = useState(null); const [url, setUrl] = useState(''); const [s, run] = useAnalyze(); const d = s.data; const b = d?.best
  const pick = f => { if (!f) return; setFile(f); setUrl(URL.createObjectURL(f)) }
  const submit = e => { e.preventDefault(); const fd = new FormData(); fd.append('file', file); run(() => api('/api/disease/detect', { method: 'POST', form: fd })) }
  return (<Page title="AI Crop Disease Detection" sub="Upload a clear photo of a single leaf. The CNN identifies the disease and suggests prevention and treatment. Supports the crops in your trained dataset (PlantVillage: tomato, potato, maize and more).">
    <div className="grid gap-5 lg:grid-cols-3"><Card title="Leaf image"><form onSubmit={submit} className="space-y-4">
      <label onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); pick(e.dataTransfer.files[0]) }} className="grid cursor-pointer place-items-center rounded-2xl border-2 border-dashed border-green-300 bg-green-50/60 p-4 text-center hover:bg-green-50">
        {url ? <img src={url} alt="Leaf preview" className="max-h-64 rounded-xl object-contain" /> : <><UploadCloud size={36} className="mb-2 text-green-600" /><span className="text-sm font-medium">Click or drop a leaf photo</span><span className="text-xs text-green-900/50">JPG / PNG, up to 8 MB</span></>}
        <input type="file" accept="image/*" className="hidden" onChange={e => pick(e.target.files[0])} /></label>
      <Btn loading={s.loading} disabled={!file}><ScanSearch size={16} />Detect disease</Btn></form><ErrorBox msg={s.error} /></Card>
      <div className="space-y-5 lg:col-span-2">{!b ? <Empty icon={ScanSearch} text="Upload a leaf image and press “Detect disease”. The diagnosis, confidence and treatment advice will appear here." /> : <>
        <div className="card fade"><div className="flex flex-wrap items-center justify-between gap-2"><div><div className="text-xs font-semibold uppercase tracking-wider text-green-700">{b.crop}</div><div className="font-display text-3xl font-extrabold">{b.disease}</div></div><Pill tone={b.healthy ? 'green' : 'red'}>{b.healthy ? 'Healthy' : 'Disease detected'}</Pill></div>
          <div className="mt-4 flex items-center justify-between text-sm"><span>Confidence</span><b>{(b.confidence * 100).toFixed(1)}%</b></div><Meter value={b.confidence} tone={b.low_confidence ? '#F59E0B' : '#16A34A'} />
          {d.note && <p className="mt-3 flex gap-2 rounded-xl bg-amber-50 px-3 py-2 text-sm text-amber-900"><Info size={16} className="mt-0.5 shrink-0" />Low confidence. {d.note}</p>}</div>
        <div className="grid gap-5 md:grid-cols-2"><Card title="Possible cause" right={<Info size={16} className="text-green-600" />}><p className="text-sm">{b.cause}</p></Card>
          <Card title="Prevention" right={<ShieldCheck size={16} className="text-green-600" />}><ul className="list-disc space-y-1 pl-5 text-sm">{b.prevention.map(x => <li key={x}>{x}</li>)}</ul></Card></div>
        <Card title="Treatment" right={<Stethoscope size={16} className="text-green-600" />}><ul className="list-disc space-y-1 pl-5 text-sm">{b.treatment.map(x => <li key={x}>{x}</li>)}</ul><p className="mt-3 text-xs text-green-900/60">Always follow the pesticide label and confirm with your local agriculture officer / KVK before using chemicals.</p></Card>
        <Card title="Top 3 predictions"><div className="h-44"><Bar data={{ labels: d.top3.map(x => `${x.crop}: ${x.disease}`), datasets: [{ data: d.top3.map(x => +(x.confidence * 100).toFixed(1)), backgroundColor: G, borderRadius: 8 }] }} options={opts({ indexAxis: 'y', scales: { x: { max: 100, beginAtZero: true }, y: { grid: { display: false } } } })} /></div></Card></>}</div></div></Page>)
}
