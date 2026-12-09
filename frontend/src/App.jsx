import {useState,useEffect} from 'react'
import {Routes,Route,NavLink,useLocation,Link} from 'react-router-dom'
import {AnimatePresence,motion} from 'framer-motion'
import {LayoutDashboard,Upload,FileText,Activity,MessageSquare,BookOpen,History,Settings,Info,Menu,Sun,Moon,Cross,X} from 'lucide-react'
import {Ctx,Disclaimer} from './ui'
import * as P from './pages'
const NAV=[['/dashboard','Dashboard',LayoutDashboard],['/upload','Upload report',Upload],['/preview','Report preview',FileText],['/results','Analysis results',Activity],['/assistant','Explain assistant',MessageSquare],['/library','Knowledge library',BookOpen],['/history','History',History],['/settings','Settings',Settings],['/about','About project',Info]]
export const Logo=()=>(<span className="flex items-center gap-2 font-display text-xl font-bold text-em-900 dark:text-em-100"><span className="h-8 w-8 rounded-xl bg-em-600 grid place-items-center text-white"><Cross size={18}/></span>MEDLAB</span>)
function Shell(){
 const[open,setOpen]=useState(false);const{theme,setTheme}=P.useApp();const loc=useLocation()
 useEffect(()=>setOpen(false),[loc.pathname])
 const side=(<nav className="flex flex-col gap-1 p-4 h-full"><Link to="/" className="mb-6 px-2"><Logo/></Link>
  {NAV.map(([to,l,I])=>(<NavLink key={to} to={to} className={({isActive})=>'flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold transition-colors '+(isActive?'bg-em-600 text-white shadow-md shadow-em-600/30':'text-slate-600 dark:text-slate-400 hover:bg-em-50 dark:hover:bg-slate-800')}><I size={18}/>{l}</NavLink>))}
  <p className="mt-auto text-xs text-slate-500 px-2">Synthetic data only. Research &amp; education.</p></nav>)
 return(<div className="min-h-screen lg:pl-64">
  <aside className="hidden lg:block fixed inset-y-0 left-0 w-64 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800">{side}</aside>
  {open&&<div className="lg:hidden fixed inset-0 z-40 bg-black/40" onClick={()=>setOpen(false)}><aside className="w-64 h-full bg-white dark:bg-slate-900" onClick={e=>e.stopPropagation()}>{side}</aside></div>}
  <header className="sticky top-0 z-30 flex items-center justify-between px-4 lg:px-8 h-14 bg-white/70 dark:bg-slate-950/70 backdrop-blur-md border-b border-slate-200/70 dark:border-slate-800">
   <button className="lg:hidden p-2" aria-label="Menu" onClick={()=>setOpen(!open)}>{open?<X/>:<Menu/>}</button><span className="hidden lg:block text-sm text-slate-500">Medical term explainer · demo</span>
   <button aria-label="Toggle theme" className="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800" onClick={()=>setTheme(theme==='dark'?'light':'dark')}>{theme==='dark'?<Sun size={18}/>:<Moon size={18}/>}</button></header>
  <main className="p-4 lg:p-8 max-w-6xl mx-auto"><div className="mb-6"><Disclaimer/></div>
   <AnimatePresence mode="wait"><motion.div key={loc.pathname} initial={{opacity:0,y:8}} animate={{opacity:1,y:0}} exit={{opacity:0}} transition={{duration:.2}}>
    <Routes location={loc}><Route path="dashboard" element={<P.Dashboard/>}/><Route path="upload" element={<P.UploadPage/>}/><Route path="preview" element={<P.Preview/>}/><Route path="results" element={<P.Results/>}/><Route path="assistant" element={<P.Assistant/>}/><Route path="library" element={<P.Library/>}/><Route path="history" element={<P.HistoryPage/>}/><Route path="settings" element={<P.SettingsPage/>}/><Route path="about" element={<P.About/>}/><Route path="*" element={<P.NotFound/>}/></Routes>
   </motion.div></AnimatePresence></main></div>)}
export default function App(){
 const[theme,setTheme]=useState('light');const[mode,setMode]=useState('en');const[file,setFile]=useState(null);const[result,setResult]=useState(null)
 useEffect(()=>{document.documentElement.classList.toggle('dark',theme==='dark')},[theme])
 return(<Ctx.Provider value={{theme,setTheme,mode,setMode,file,setFile,result,setResult}}><Routes><Route path="/" element={<P.Landing/>}/><Route path="/*" element={<Shell/>}/></Routes></Ctx.Provider>)}
