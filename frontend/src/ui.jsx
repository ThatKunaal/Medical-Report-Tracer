import {createContext,useState} from 'react'
import {motion,AnimatePresence} from 'framer-motion'
import {ChevronDown,ExternalLink,ShieldAlert,Inbox,AlertTriangle,Loader2} from 'lucide-react'
import {SRC} from './data'
export const Ctx=createContext()
export const card='rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/70 dark:border-slate-800 shadow-sm shadow-emerald-900/5'
export const btn='inline-flex items-center justify-center gap-2 rounded-xl bg-em-600 hover:bg-em-700 text-white font-semibold px-4 py-2.5 transition-colors disabled:opacity-50'
export const btn2='inline-flex items-center justify-center gap-2 rounded-xl border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 font-semibold px-4 py-2.5 transition-colors'
export const Disclaimer=()=>(
 <div role="note" className="flex gap-3 items-start rounded-xl border border-amber-300/60 bg-amber-50 dark:bg-amber-950/30 dark:border-amber-700/50 text-amber-900 dark:text-amber-200 p-3 text-sm">
  <ShieldAlert className="shrink-0 mt-0.5" size={18}/><p><b>Educational research demo.</b> MEDLAB only explains medical terms in plain language. It does not diagnose, recommend treatment or medicines, and uses synthetic sample data. Explanations for uploaded reports are generated only from retrieved MedlinePlus and WHO text; the built-in sample uses pre-written data. Ask a qualified doctor about any real report.</p></div>)
export const PageHead=({title,sub,children})=>(
 <div className="flex flex-wrap items-end justify-between gap-3 mb-6"><div><h1 className="font-display text-3xl font-bold text-em-900 dark:text-em-100">{title}</h1>{sub&&<p className="text-slate-500 mt-1 max-w-xl">{sub}</p>}</div>{children}</div>)
export const SourceCard=({k})=>{const s=SRC[k];return(
 <a href={s.url} target="_blank" rel="noreferrer" className="flex items-center gap-3 rounded-xl border border-em-200 dark:border-em-900 bg-em-50/70 dark:bg-em-900/20 p-3 hover:border-em-500 transition-colors">
  <div className="h-9 w-9 rounded-lg bg-em-600 text-white grid place-items-center font-bold text-xs">{k==='WHO'?'WHO':'ML+'}</div>
  <div className="min-w-0 flex-1"><p className="text-sm font-semibold truncate">{s.name}</p><p className="text-xs text-slate-500">Suggested reference to consult. Not retrieved by this demo.</p></div><ExternalLink size={15} className="text-em-600"/></a>)}
export const TermCard=({t,mode})=>{const[open,setOpen]=useState(false);return(
 <div className={card+' p-5'}>
  <div className="flex justify-between gap-3"><div><h3 className="font-display text-xl font-bold">{t.name}</h3><span className="text-xs rounded-full bg-slate-100 dark:bg-slate-800 px-2 py-0.5">Synthetic sample</span></div>
   <div className="text-right"><p className="text-2xl font-bold text-em-600">{t.value} <span className="text-sm font-medium text-slate-500">{t.unit}</span></p><p className="text-xs text-slate-500">Sample range: {t.range}</p></div></div>
  <p className="mt-3">{mode==='hi'?t.hi:t.en}</p>
  <p className="mt-2 text-sm text-slate-500"><b>Why it’s tested:</b> {t.why}</p>
  <button onClick={()=>setOpen(!open)} aria-expanded={open} className="mt-3 flex items-center gap-1 text-sm font-semibold text-em-700 dark:text-em-400">{open?'Hide':'Show'} detailed explanation<ChevronDown size={16} className={'transition-transform '+(open?'rotate-180':'')}/></button>
  <AnimatePresence initial={false}>{open&&<motion.div initial={{height:0,opacity:0}} animate={{height:'auto',opacity:1}} exit={{height:0,opacity:0}} className="overflow-hidden"><p className="text-sm mt-2 mb-1">{t.detail}</p></motion.div>}</AnimatePresence>
  <div className="mt-3"><SourceCard k={t.src}/></div></div>)}
export const Empty=({title,text,children})=>(<div className={card+' p-10 text-center'}><Inbox className="mx-auto text-em-500" size={36}/><h3 className="font-semibold mt-3">{title}</h3><p className="text-slate-500 mt-1 mb-4">{text}</p>{children}</div>)
export const ErrorBox=({text})=>(<div role="alert" className="flex gap-2 items-start rounded-xl bg-red-50 dark:bg-red-950/30 text-red-700 dark:text-red-300 p-3 text-sm"><AlertTriangle size={18} className="shrink-0"/>{text}</div>)
export const Loading=({text='Loading…'})=>(<div className="grid place-items-center py-16 text-slate-500"><Loader2 className="animate-spin text-em-600" size={32}/><p className="mt-3">{text}</p></div>)
export const ModeToggle=({mode,setMode})=>(<div className="inline-flex rounded-xl bg-slate-100 dark:bg-slate-800 p-1 text-sm font-semibold">{[['en','English'],['hi','Hinglish']].map(([k,l])=>(<button key={k} onClick={()=>setMode(k)} className={'px-3 py-1.5 rounded-lg transition-colors '+(mode===k?'bg-white dark:bg-slate-700 text-em-700 dark:text-em-400 shadow-sm':'text-slate-500')}>{l}</button>))}</div>)

const STATUS={low:['LOW','bg-sky-100 text-sky-800 dark:bg-sky-900/40 dark:text-sky-200'],normal:['NORMAL','bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200'],high:['HIGH','bg-red-100 text-red-800 dark:bg-red-900/40 dark:text-red-200'],unknown:['UNKNOWN','bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300']}
export const RealCard=({r})=>{const[l,c]=STATUS[r.status]||STATUS.unknown;const blocked=r.safety_passed===false;const nf=r.explanation==='Not found in sources.';return(
 <div className={card+' p-5'}>
  <div className="flex justify-between gap-3"><div><h3 className="font-display text-xl font-bold">{r.term}</h3><span className={'text-xs font-semibold rounded-full px-2 py-0.5 '+c}>{l}</span></div>
   <div className="text-right"><p className="text-2xl font-bold text-em-600">{r.value} <span className="text-sm font-medium text-slate-500">{r.unit}</span></p><p className="text-xs text-slate-500">Report range: {r.reference_range}</p></div></div>
  <p className={'mt-3 '+(blocked||nf?'rounded-xl bg-amber-50 dark:bg-amber-950/30 p-3 text-sm':'')}>{r.explanation}</p>
  {r.citation_url&&<a href={r.citation_url} target="_blank" rel="noreferrer" className="mt-3 flex items-center gap-3 rounded-xl border border-em-200 dark:border-em-900 bg-em-50/70 dark:bg-em-900/20 p-3 hover:border-em-500 transition-colors"><div className="min-w-0 flex-1"><p className="text-sm font-semibold">Source</p><p className="text-xs text-slate-500 truncate">{r.citation_url}</p></div><ExternalLink size={15} className="text-em-600"/></a>}
 </div>)}
