import { useState } from 'react'
import { Routes, Route, NavLink, Link } from 'react-router-dom'
import { LayoutDashboard, ScanSearch, Sprout, LineChart, FlaskConical, CloudSun, MessageCircle, History as Hist, Menu, X, Leaf } from 'lucide-react'
import Dashboard from './pages/Dashboard'; import Disease from './pages/Disease'; import Crop from './pages/Crop'; import Yield from './pages/Yield'
import Soil from './pages/Soil'; import Weather from './pages/Weather'; import Chat from './pages/Chat'; import HistoryPage from './pages/History'
const NAV = [['/', 'Dashboard', LayoutDashboard], ['/disease', 'Disease Detection', ScanSearch], ['/crop', 'Crop Recommendation', Sprout], ['/yield', 'Yield Prediction', LineChart],
  ['/soil', 'Soil Analysis', FlaskConical], ['/weather', 'Weather Assistant', CloudSun], ['/chat', 'AI Chatbot', MessageCircle], ['/history', 'History', Hist]]
export default function App() {
  const [open, setOpen] = useState(false)
  const Side = (<div className="flex h-full flex-col p-5 text-green-50" style={{ background: 'linear-gradient(180deg,#0B3D2E,#14532D 60%,#166534)' }}>
    <Link to="/" className="mb-8 flex items-center gap-3"><div className="grid h-11 w-11 place-items-center rounded-2xl bg-white/15 ring-1 ring-white/25"><Leaf size={22} /></div>
      <div><div className="font-display text-lg font-extrabold leading-none">AgriMind<span className="text-green-300"> AI</span></div><div className="text-[10px] uppercase tracking-widest text-green-200/70">Decision Support</div></div></Link>
    <nav className="flex-1 space-y-1">{NAV.map(([to, l, I]) => <NavLink key={to} to={to} end={to === '/'} onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${isActive ? 'bg-white text-green-900 shadow' : 'text-green-100/80 hover:bg-white/10'}`}><I size={17} />{l}</NavLink>)}</nav>
    <p className="mt-4 text-[11px] leading-relaxed text-green-200/60">Advisory tool. Confirm chemical and fertiliser decisions with your local agriculture officer / KVK.</p></div>)
  return (<div className="flex min-h-screen">
    <aside className="sticky top-0 hidden h-screen w-64 shrink-0 md:block">{Side}</aside>
    {open && <div className="fixed inset-0 z-40 md:hidden"><div className="absolute inset-0 bg-black/40" onClick={() => setOpen(false)} /><div className="absolute left-0 top-0 h-full w-64">{Side}</div></div>}
    <main className="min-w-0 flex-1"><div className="sticky top-0 z-30 flex items-center gap-3 border-b bg-white/80 px-4 py-3 backdrop-blur md:hidden" style={{ borderColor: '#DDEBDF' }}>
      <button onClick={() => setOpen(!open)} aria-label="Menu">{open ? <X /> : <Menu />}</button><span className="font-display font-extrabold text-green-900">AgriMind AI</span></div>
      <div className="mx-auto max-w-6xl p-4 md:p-8"><Routes><Route index element={<Dashboard />} /><Route path="disease" element={<Disease />} /><Route path="crop" element={<Crop />} /><Route path="yield" element={<Yield />} />
        <Route path="soil" element={<Soil />} /><Route path="weather" element={<Weather />} /><Route path="chat" element={<Chat />} /><Route path="history" element={<HistoryPage />} /></Routes></div></main></div>)
}
