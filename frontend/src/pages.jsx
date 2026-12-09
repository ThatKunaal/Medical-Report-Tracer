import {useContext,useState,useRef,useEffect} from 'react'
import {Link,useNavigate} from 'react-router-dom'
import {motion} from 'framer-motion'
import {BarChart,Bar,XAxis,YAxis,Tooltip,ResponsiveContainer,CartesianGrid} from 'recharts'
import {UploadCloud,FileText,Send,Search,Trash2,ArrowRight,Languages,BookOpen,ShieldCheck,Sparkles,X} from 'lucide-react'
import {analyzeFile} from './api'
import {Ctx,RealCard,card,btn,btn2,PageHead,TermCard,SourceCard,Empty,ErrorBox,Loading,ModeToggle,Disclaimer} from './ui'
import {TERMS,HISTORY,SUGGESTED,SRC} from './data'
import {Logo} from './App'
export const useApp=()=>useContext(Ctx)

export function Landing(){const{theme,setTheme}=useApp();return(
 <div className="min-h-screen bg-gradient-to-b from-em-50 to-white dark:from-slate-950 dark:to-slate-900">
  <header className="max-w-6xl mx-auto flex items-center justify-between p-5"><Logo/><div className="flex gap-2"><button onClick={()=>setTheme(theme==='dark'?'light':'dark')} className={btn2}>{theme==='dark'?'Light':'Dark'}</button><Link to="/dashboard" className={btn}>Open demo</Link></div></header>
  <section className="max-w-6xl mx-auto px-5 pt-12 pb-16 grid lg:grid-cols-2 gap-10 items-center">
   <div><h1 className="font-display text-5xl lg:text-6xl font-bold text-em-900 dark:text-em-100 leading-[1.05]">Lab reports, in words you already use.</h1>
    <p className="mt-5 text-lg text-slate-600 dark:text-slate-400 max-w-lg">MEDLAB explains the technical terms on a lab report in simple English or Hinglish, and points to MedlinePlus and WHO for further reading. It explains terms. It never diagnoses.</p>
    <div className="mt-7 flex flex-wrap gap-3"><Link to="/upload" className={btn}>Try a sample report <ArrowRight size={16}/></Link><Link to="/about" className={btn2}>About the project</Link></div></div>
   <motion.div initial={{opacity:0,scale:.96}} animate={{opacity:1,scale:1}} className="relative">
    <div className="absolute -inset-6 bg-em-400/20 blur-3xl rounded-full"/>
    <div className="relative rounded-3xl bg-white/70 dark:bg-slate-800/60 backdrop-blur-xl border border-white/60 dark:border-slate-700 p-6 shadow-xl">
     <p className="text-xs text-slate-500 mb-2">Synthetic sample</p><p className="font-display text-2xl font-bold">Hemoglobin <span className="text-em-600">13.5 g/dL</span></p>
     <p className="mt-2">A protein in red blood cells that carries oxygen around the body.</p>
     <p className="mt-3 rounded-xl bg-em-50 dark:bg-em-900/30 p-3 text-sm">Hinglish: Yeh red blood cells ka protein hai jo body mein oxygen pahunchata hai.</p></div></motion.div></section>
  <section className="max-w-6xl mx-auto px-5 pb-12 grid md:grid-cols-3 gap-5">
   {[[Languages,'English or Hinglish','Switch explanation language with one tap.'],[BookOpen,'Cited references','Cards link to MedlinePlus and WHO pages to consult.'],[ShieldCheck,'Terms only','No diagnosis, no treatment or medicine advice.']].map(([I,t,d])=>(<div key={t} className={card+' p-5'}><I className="text-em-600"/><h3 className="font-semibold mt-3">{t}</h3><p className="text-slate-500 text-sm mt-1">{d}</p></div>))}</section>
  <div className="max-w-6xl mx-auto px-5 pb-10"><Disclaimer/></div></div>)}

export function Dashboard(){const data=HISTORY.slice().reverse().map(h=>({name:h.date.slice(5),terms:h.terms}))
 return(<><PageHead title="Dashboard" sub="Demo overview. All figures come from local sample data."><Link to="/upload" className={btn}><UploadCloud size={16}/>Upload report</Link></PageHead>
 <div className="grid sm:grid-cols-3 gap-4 mb-6">{[['Sample reports',HISTORY.length],['Terms in library',TERMS.length],['Trusted source types',2]].map(([l,v])=>(<div key={l} className={card+' p-5'}><p className="text-slate-500 text-sm">{l}</p><p className="text-3xl font-bold text-em-600 mt-1">{v}</p></div>))}</div>
 <div className="grid lg:grid-cols-3 gap-4"><div className={card+' p-5 lg:col-span-2'}><h2 className="font-semibold mb-3">Terms explained per sample report</h2>
  <div className="h-64"><ResponsiveContainer><BarChart data={data}><CartesianGrid strokeDasharray="3 3" opacity={.3}/><XAxis dataKey="name"/><YAxis allowDecimals={false}/><Tooltip/><Bar dataKey="terms" fill="#059669" radius={[8,8,0,0]}/></BarChart></ResponsiveContainer></div></div>
  <div className={card+' p-5'}><h2 className="font-semibold mb-3">Quick links</h2><div className="flex flex-col gap-2">{[['/results','View sample analysis'],['/assistant','Ask the assistant'],['/library','Browse library']].map(([t,l])=>(<Link key={t} to={t} className={btn2+' justify-between'}>{l}<ArrowRight size={15}/></Link>))}</div></div></div></>)}

export function UploadPage(){
 const{setFile}=useApp();const nav=useNavigate();const[f,setF]=useState(null);const[p,setP]=useState(0);const[err,setErr]=useState('');const[drag,setDrag]=useState(false);const ref=useRef()
 const pick=x=>{setErr('');if(!x)return
  if(!/\.(pdf|txt)$/i.test(x.name))return setErr('Unsupported file type. Upload a text-based PDF or a TXT report.')
  if(x.size>5*1024*1024)return setErr('File is larger than 5 MB. Choose a smaller file.')
  setF(x);setP(0);const id=setInterval(()=>setP(v=>{if(v>=100){clearInterval(id);return 100}return v+10}),180)}
 return(<><PageHead title="Upload report" sub="Use synthetic sample reports only. Never upload a real patient record. Your file is sent to the local backend for analysis and is not stored."/>
 <div onDragOver={e=>{e.preventDefault();setDrag(true)}} onDragLeave={()=>setDrag(false)} onDrop={e=>{e.preventDefault();setDrag(false);pick(e.dataTransfer.files[0])}} onClick={()=>ref.current.click()} role="button" tabIndex={0} onKeyDown={e=>e.key==='Enter'&&ref.current.click()}
  className={'cursor-pointer rounded-3xl border-2 border-dashed p-12 text-center transition-colors '+(drag?'border-em-500 bg-em-50 dark:bg-em-900/20':'border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900')}>
  <UploadCloud className="mx-auto text-em-600" size={42}/><p className="font-semibold mt-3">Drag and drop a report here, or click to browse</p><p className="text-sm text-slate-500">Text-based PDF or TXT, up to 5 MB (scanned images are not supported)</p>
  <input ref={ref} type="file" hidden accept=".pdf,.txt" onChange={e=>pick(e.target.files[0])}/></div>
 {err&&<div className="mt-4"><ErrorBox text={err}/></div>}
 {f&&<div className={card+' p-5 mt-4'}><div className="flex items-center gap-3"><FileText className="text-em-600"/><div className="flex-1 min-w-0"><p className="font-semibold truncate">{f.name}</p><p className="text-xs text-slate-500">{(f.size/1024).toFixed(1)} KB</p></div><button aria-label="Remove" onClick={()=>{setF(null);setP(0)}}><X size={18}/></button></div>
  <div className="h-2 rounded-full bg-slate-100 dark:bg-slate-800 mt-4 overflow-hidden"><div className="h-full bg-em-500 transition-all" style={{width:p+'%'}}/></div><p className="text-xs text-slate-500 mt-1">{p<100?`Preparing… ${p}%`:'Ready'}</p>
  <button disabled={p<100} onClick={()=>{setFile(f);nav('/preview')}} className={btn+' mt-4'}>Continue to preview <ArrowRight size={16}/></button></div>}
 <p className="mt-6 text-sm text-slate-500">No file? <button className="text-em-700 dark:text-em-400 font-semibold underline" onClick={()=>{setFile({name:'Sample_CBC_Report.pdf',size:48000,demo:true});nav('/preview')}}>Use the built-in synthetic sample</button></p></>)}

export function Preview(){const{file}=useApp();const[url,setUrl]=useState(null)
 useEffect(()=>{if(file&&file instanceof Blob&&file.type.startsWith('image/')){const u=URL.createObjectURL(file);setUrl(u);return()=>URL.revokeObjectURL(u)}setUrl(null)},[file])
 if(!file)return<><PageHead title="Report preview"/><Empty title="No report selected" text="Upload a file or use the sample report."><Link to="/upload" className={btn}>Go to upload</Link></Empty></>
 return(<><PageHead title="Report preview" sub={file.name}><Link to="/results" className={btn}>Explain terms <Sparkles size={16}/></Link></PageHead>
 <div className="grid lg:grid-cols-2 gap-4"><div className={card+' p-5'}><h2 className="font-semibold mb-3">Your file</h2>{url?<img src={url} alt="Report preview" className="rounded-xl max-h-96 mx-auto"/>:<div className="grid place-items-center h-64 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-500"><FileText size={40}/><p className="text-sm mt-2">{file.name}</p><p className="text-xs">Inline preview available for images</p></div>}</div>
  <div className={card+' p-5'}><h2 className="font-semibold mb-1">Synthetic sample report</h2><p className="text-xs text-slate-500 mb-3">{file instanceof Blob?'Your file is analysed by the backend after you click Explain terms. This table is only a sample layout.':'The built-in sample uses pre-written mock data.'}</p>
   <table className="w-full text-sm"><thead className="text-left text-slate-500"><tr><th>Test</th><th>Value</th><th>Sample range</th></tr></thead><tbody>{TERMS.map(t=>(<tr key={t.id} className="border-t border-slate-100 dark:border-slate-800"><td className="py-1.5">{t.name}</td><td>{t.value} {t.unit}</td><td className="text-slate-500">{t.range}</td></tr>))}</tbody></table></div></div></>)}

export function Results(){const{mode,setMode,file,result,setResult}=useApp();const real=file instanceof Blob;const cached=real&&result&&result.file===file
 const[load,setLoad]=useState(!cached);const[err,setErr]=useState('');const[q,setQ]=useState('')
 const run=()=>{setErr('');setLoad(true);analyzeFile(file).then(d=>setResult({file,data:d})).catch(e=>setErr(e.message)).finally(()=>setLoad(false))}
 useEffect(()=>{if(real){if(!cached)run();return}const t=setTimeout(()=>setLoad(false),900);return()=>clearTimeout(t)},[])
 const data=real&&result&&result.file===file?result.data:null
 const f=x=>x.toLowerCase().includes(q.toLowerCase())
 const list=TERMS.filter(t=>f(t.name));const rl=data?data.results.filter(r=>f(r.term)):[]
 return(<><PageHead title="Analysis results" sub={real?'Explanations generated from MedlinePlus and WHO text by the backend.':'Mock demonstration with pre-written explanations and synthetic values.'}>{!real&&<ModeToggle mode={mode} setMode={setMode}/>}</PageHead>
 <div className="relative mb-4 max-w-sm"><Search size={16} className="absolute left-3 top-3.5 text-slate-400"/><input value={q} onChange={e=>setQ(e.target.value)} placeholder="Filter terms" className="w-full pl-9 pr-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"/></div>
 {err?<div className="space-y-3"><ErrorBox text={err}/><button className={btn} onClick={run}>Try again</button></div>
 :load?<Loading text={real?'Analysing your report… this can take 30-60 seconds.':'Preparing sample explanations…'}/>
 :real&&data?<><div className="grid grid-cols-4 gap-3 mb-4 text-center">{[['Total',data.total_tests],['Low',data.summary.low],['Normal',data.summary.normal],['High',data.summary.high]].map(([l,v])=>(<div key={l} className={card+' p-3'}><p className="text-xs text-slate-500">{l}</p><p className="text-2xl font-bold text-em-600">{v}</p></div>))}</div>
   {rl.length?<div className="grid md:grid-cols-2 gap-4">{rl.map(r=><RealCard key={r.term} r={r}/>)}</div>:<Empty title="No matching term" text="Try a different search."/>}<p className="mt-4 text-sm text-slate-500">{data.disclaimer}</p></>
 :list.length?<div className="grid md:grid-cols-2 gap-4">{list.map(t=><TermCard key={t.id} t={t} mode={mode}/>)}</div>:<Empty title="No matching term" text="Try a different search."/>}</>)}

const reply=(m,mode)=>{const t=TERMS.find(t=>m.toLowerCase().includes(t.name.toLowerCase()));
 return t?{text:(mode==='hi'?t.hi:t.en)+' '+t.why,src:t.src}:{text:'This demo only knows the 8 sample terms (Hemoglobin, WBC, RBC, Platelets, Glucose, Cholesterol, Creatinine, Vitamin D). I can explain what a term means, but I cannot diagnose or advise on treatment.'}}
export function Assistant(){const{mode,setMode}=useApp();const[msgs,setM]=useState([{r:'bot',text:'Hi! I explain lab-report terms. Pick a question or type a term. (Scripted demo assistant, not live AI.)'}]);const[v,setV]=useState('');const[busy,setB]=useState(false);const end=useRef()
 useEffect(()=>end.current?.scrollIntoView({behavior:'smooth'}),[msgs])
 const send=m=>{if(!m.trim()||busy)return;setM(x=>[...x,{r:'me',text:m}]);setV('');setB(true);setTimeout(()=>{setM(x=>[...x,{r:'bot',...reply(m,mode)}]);setB(false)},700)}
 return(<><PageHead title="Explanation assistant" sub="Ask what a term means."><ModeToggle mode={mode} setMode={setMode}/></PageHead>
 <div className={card+' flex flex-col h-[60vh]'}><div className="flex-1 overflow-y-auto p-4 space-y-3">{msgs.map((m,i)=>(<div key={i} className={'max-w-[85%] rounded-2xl px-4 py-2.5 '+(m.r==='me'?'ml-auto bg-em-600 text-white':'bg-slate-100 dark:bg-slate-800')}><p>{m.text}</p>{m.src&&<div className="mt-2 text-slate-800 dark:text-slate-200"><SourceCard k={m.src}/></div>}</div>))}{busy&&<p className="text-sm text-slate-500">Typing…</p>}<div ref={end}/></div>
  <div className="p-3 border-t border-slate-200 dark:border-slate-800"><div className="flex flex-wrap gap-2 mb-2">{SUGGESTED.map(s=>(<button key={s} onClick={()=>send(s)} className="text-xs rounded-full border border-em-200 dark:border-em-900 px-3 py-1.5 hover:bg-em-50 dark:hover:bg-em-900/30">{s}</button>))}</div>
   <form onSubmit={e=>{e.preventDefault();send(v)}} className="flex gap-2"><input value={v} onChange={e=>setV(e.target.value)} placeholder="Ask about a term" className="flex-1 px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"/><button className={btn} aria-label="Send"><Send size={16}/></button></form></div></div></>)}

export function Library(){const{mode}=useApp();const[q,setQ]=useState('')
 const list=TERMS.filter(t=>(t.name+t.en).toLowerCase().includes(q.toLowerCase()))
 return(<><PageHead title="Medical knowledge library" sub="Plain-language term entries and the reference sources to consult."/>
 <div className="grid sm:grid-cols-2 gap-3 mb-6">{Object.keys(SRC).map(k=><SourceCard key={k} k={k}/>)}</div>
 <input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search library" className="mb-4 w-full max-w-sm px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-transparent"/>
 {list.length?<div className="grid md:grid-cols-2 gap-4">{list.map(t=><TermCard key={t.id} t={t} mode={mode}/>)}</div>:<Empty title="Nothing found" text="Try another keyword."/>}</>)}

export function HistoryPage(){const[rows,setRows]=useState(HISTORY);const nav=useNavigate()
 return(<><PageHead title="Report history" sub="Demo entries stored in local state only."/>
 {rows.length?<div className="space-y-3">{rows.map(r=>(<div key={r.id} className={card+' p-4 flex items-center gap-4'}><FileText className="text-em-600"/><div className="flex-1 min-w-0"><p className="font-semibold truncate">{r.name}</p><p className="text-xs text-slate-500">{r.date} · {r.type} · {r.terms} terms</p></div><button className={btn2} onClick={()=>nav('/results')}>Open</button><button aria-label="Delete" onClick={()=>setRows(rows.filter(x=>x.id!==r.id))} className="p-2 text-slate-500 hover:text-red-600"><Trash2 size={18}/></button></div>))}</div>
 :<Empty title="History is empty" text="Analysed sample reports will appear here."><button className={btn} onClick={()=>setRows(HISTORY)}>Restore demo entries</button></Empty>}</>)}

export function SettingsPage(){const{theme,setTheme,mode,setMode}=useApp();const[saved,setS]=useState(false)
 return(<><PageHead title="Settings"/><div className={card+' p-6 space-y-6 max-w-xl'}>
  <div className="flex items-center justify-between"><div><p className="font-semibold">Theme</p><p className="text-sm text-slate-500">Light or dark appearance</p></div><div className="inline-flex rounded-xl bg-slate-100 dark:bg-slate-800 p-1 text-sm font-semibold">{['light','dark'].map(k=>(<button key={k} onClick={()=>{setTheme(k);setS(true)}} className={'px-3 py-1.5 rounded-lg capitalize '+(theme===k?'bg-white dark:bg-slate-700 text-em-700 dark:text-em-400':'text-slate-500')}>{k}</button>))}</div></div>
  <div className="flex items-center justify-between"><div><p className="font-semibold">Explanation language</p><p className="text-sm text-slate-500">Default for all explanations</p></div><ModeToggle mode={mode} setMode={m=>{setMode(m);setS(true)}}/></div>
  {saved&&<p className="text-sm text-em-600" role="status">Preferences updated for this session.</p>}</div></>)}

export function About(){return(<><PageHead title="About MEDLAB" sub="A research and educational project on retrieval-augmented explanations of medical terminology."/>
 <div className="grid md:grid-cols-2 gap-4">{[['The problem','Lab reports are full of technical terms that students and families find hard to follow.'],['The task','A RAG-style tool that explains each term in plain language, with citations from trusted public sources.'],['The data','Synthetic or sample reports only, never real patient records.'],['The rule','It explains terms only. It never diagnoses, and never recommends treatment or medicines.'],['Current status','Uploaded text-based PDF or TXT reports are analysed by a FastAPI backend: parser, FAISS retrieval over MedlinePlus and WHO pages, Gemini explanation, and a safety check. The built-in sample and the Assistant page are still scripted demos.'],['Next step','Connect a backend that indexes public MedlinePlus and WHO pages, retrieves passages, and cites the actual retrieved text.']].map(([t,d])=>(<div key={t} className={card+' p-5'}><h3 className="font-display font-bold text-lg">{t}</h3><p className="text-slate-600 dark:text-slate-400 mt-1">{d}</p></div>))}</div></>)}

export const NotFound=()=><Empty title="Page not found" text="That page doesn’t exist."><Link to="/dashboard" className={btn}>Back to dashboard</Link></Empty>
