import { useState, useEffect } from 'react'
import { Line, Bar } from 'react-chartjs-2'
import { CloudSun, Search, Droplets, Wind, AlertTriangle, Lightbulb } from 'lucide-react'
import '../charts'
import { G, opts } from '../charts'; import { api, useAnalyze } from '../api'
import { Page, Card, Btn, ErrorBox, Empty, Pill } from '../ui'
export default function Weather() {
  const [city, setCity] = useState(localStorage.getItem('agri_city') || ''); const [s, run] = useAnalyze(); const d = s.data
  const go = c => { localStorage.setItem('agri_city', c); run(() => api(`/api/weather?city=${encodeURIComponent(c)}`)) }
  useEffect(() => { if (city) go(city) }, [])
  const lab = d?.daily.map(x => new Date(x.date).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric' }))
  return (<Page title="Weather-Based Farming Assistant" sub="Live forecast (Open-Meteo) with farming advice and alerts for your location.">
    <form className="mb-5 flex gap-2" onSubmit={e => { e.preventDefault(); city.trim() && go(city.trim()) }}><input className="input max-w-md" placeholder="Enter your town / village (e.g. Pollachi)" value={city} onChange={e => setCity(e.target.value)} required minLength={2} /><Btn loading={s.loading}><Search size={16} />Get forecast</Btn></form>
    <ErrorBox msg={s.error} />
    {!d ? (!s.error && <Empty icon={CloudSun} text="Enter your location to see the current weather, 7-day forecast and farming advice." />) : <div className="space-y-5">
      <div className="card fade text-white" style={{ background: 'linear-gradient(135deg,#15803D,#0B3D2E)' }}><div className="text-sm opacity-80">{d.place}</div><div className="mt-1 flex flex-wrap items-end gap-6"><div className="font-display text-6xl font-extrabold">{Math.round(d.current.temp)}°C</div><div className="pb-2 text-sm opacity-90">{d.current.summary}</div>
        <div className="flex gap-6 pb-2 text-sm"><span className="flex items-center gap-1"><Droplets size={15} />{d.current.humidity}%</span><span className="flex items-center gap-1"><Wind size={15} />{d.current.wind} km/h</span><span>Rain now {d.current.rain_mm} mm</span></div></div></div>
      <div className="grid gap-5 lg:grid-cols-2"><Card title="Temperature (°C)"><div className="h-56"><Line data={{ labels: lab, datasets: [{ label: 'Max', data: d.daily.map(x => x.tmax), borderColor: '#F59E0B', backgroundColor: '#F59E0B22', tension: .35, fill: true }, { label: 'Min', data: d.daily.map(x => x.tmin), borderColor: G[0], backgroundColor: '#16A34A22', tension: .35, fill: true }] }} options={opts({ plugins: { legend: { display: true } }, scales: { y: { grid: { color: '#E6F0E8' } }, x: { grid: { display: false } } } })} /></div></Card>
        <Card title="Rainfall (mm)"><div className="h-56"><Bar data={{ labels: lab, datasets: [{ data: d.daily.map(x => x.rain_mm), backgroundColor: '#38BDF8', borderRadius: 8 }] }} options={opts()} /></div></Card></div>
      <div className="grid gap-5 lg:grid-cols-2"><Card title="Alerts" right={<AlertTriangle size={16} className="text-amber-500" />}><ul className="space-y-2 text-sm">{d.alerts.map((a, i) => <li key={i} className="flex items-start gap-2"><Pill tone={a.level === 'high' ? 'red' : a.level === 'medium' ? 'amber' : 'green'}>{a.level}</Pill><span>{a.text}</span></li>)}</ul></Card>
        <Card title="Farming advice" right={<Lightbulb size={16} className="text-green-600" />}><ul className="list-disc space-y-2 pl-5 text-sm">{d.advice.map((a, i) => <li key={i}>{a}</li>)}</ul></Card></div></div>}</Page>)
}
