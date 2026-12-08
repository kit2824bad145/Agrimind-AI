import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User } from 'lucide-react'
import { api, useGet } from '../api'
import { Page, Card, Pill } from '../ui'
const EX = { en: ['How often should I irrigate paddy?', 'How do I treat tomato blight?', 'What fertiliser should I use?', 'Soil pH is low, what to do?'], ta: ['நெல்லுக்கு எத்தனை முறை நீர் பாய்ச்ச வேண்டும்?', 'தக்காளி கருகல் நோயை எப்படி கட்டுப்படுத்துவது?', 'என்ன உரம் இட வேண்டும்?', 'மண் அமிலத்தன்மை அதிகம், என்ன செய்வது?'] }
export default function Chat() {
  const [lang, setLang] = useState('en'); const [msgs, setMsgs] = useState([]); const [q, setQ] = useState(''); const [busy, setBusy] = useState(false); const [meta] = useGet('/api/meta'); const end = useRef()
  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }) }, [msgs, busy])
  const send = async text => { if (!text.trim() || busy) return; const hist = msgs.map(m => ({ role: m.role, content: m.content })); setMsgs(m => [...m, { role: 'user', content: text }]); setQ(''); setBusy(true)
    try { const r = await api('/api/chat', { method: 'POST', body: { message: text, language: lang, history: hist } }); setMsgs(m => [...m, { role: 'assistant', content: r.answer, mode: r.mode }]) }
    catch (e) { setMsgs(m => [...m, { role: 'assistant', content: 'Error: ' + e.message }]) } finally { setBusy(false) } }
  return (<Page title="AI Agricultural Chatbot" sub="Ask farming questions in simple English or Tamil." right={<div className="flex items-center gap-2">{meta.data && <Pill tone={meta.data.llm_configured ? 'green' : 'amber'}>{meta.data.llm_configured ? 'AI model connected' : 'Offline mode (limited)'}</Pill>}
    <div className="flex rounded-xl border bg-white p-1" style={{ borderColor: '#CFE3D3' }}>{[['en', 'English'], ['ta', 'தமிழ்']].map(([k, l]) => <button key={k} onClick={() => setLang(k)} className={`rounded-lg px-3 py-1 text-sm font-semibold ${lang === k ? 'bg-green-600 text-white' : 'text-green-800'}`}>{l}</button>)}</div></div>}>
    <Card><div className="mb-4 flex flex-wrap gap-2">{EX[lang].map(e => <button key={e} className="btn-ghost !px-3 !py-1.5 text-xs" onClick={() => send(e)}>{e}</button>)}</div>
      <div className="max-h-[52vh] min-h-[200px] space-y-4 overflow-y-auto pr-1">{msgs.length === 0 && <p className="py-8 text-center text-sm text-green-900/60">{lang === 'ta' ? 'உங்கள் விவசாயக் கேள்வியைக் கேளுங்கள்.' : 'Ask your farming question to get started.'}</p>}
        {msgs.map((m, i) => <div key={i} className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : ''}`}>{m.role === 'assistant' && <div className="grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-green-100 text-green-700"><Bot size={17} /></div>}
          <div className={`max-w-[80%] whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-sm ${m.role === 'user' ? 'bg-green-600 text-white' : 'border bg-green-50/50'}`} style={m.role === 'user' ? {} : { borderColor: '#DDEBDF' }}>{m.content}</div>
          {m.role === 'user' && <div className="grid h-8 w-8 shrink-0 place-items-center rounded-xl bg-green-600 text-white"><User size={17} /></div>}</div>)}
        {busy && <div className="text-sm text-green-900/60">…</div>}<div ref={end} /></div>
      <form className="mt-4 flex gap-2" onSubmit={e => { e.preventDefault(); send(q) }}><input className="input" value={q} onChange={e => setQ(e.target.value)} maxLength={1000} placeholder={lang === 'ta' ? 'உங்கள் கேள்வியை இங்கே தட்டச்சு செய்யவும்…' : 'Type your question…'} /><button className="btn-primary" disabled={busy}><Send size={16} /></button></form></Card></Page>)
}
