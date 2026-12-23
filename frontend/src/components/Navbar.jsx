import { useState } from 'react'
import { ArrowUpRight, BookOpenCheck, Menu, Moon, Sun, X } from 'lucide-react'
import { brand } from '../data'

const links=[['Home','#home'],['How it works','#how-it-works'],['Features','#features'],['Study space','#study'],['About','#about']]
export default function Navbar({dark,setDark,onStart}) {
 const [open,setOpen]=useState(false)
 return <header className="relative z-30 border-b border-slate-200/80 bg-white dark:border-slate-700 dark:bg-slate-950">
  <nav className="mx-auto flex h-20 max-w-7xl items-center justify-between gap-5 px-5 md:h-24 md:px-10" aria-label="Main navigation">
   <a href="#home" className="flex shrink-0 items-center gap-3" aria-label="LumaLearn home"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-navy text-white"><BookOpenCheck size={24}/></span><span className="text-xl font-black tracking-tight text-navy dark:text-white">{brand.name}<span className="ml-2 align-middle text-[9px] font-bold tracking-[.2em] text-slate-400">{brand.suffix}</span></span></a>
   <div className="hidden items-center gap-7 lg:flex">{links.map(([name,href],i)=><a key={name} href={href} className={'text-sm font-semibold transition hover:text-blue-600 '+(i===0?'border-b-2 border-navy pb-2 text-navy dark:border-softblue dark:text-white':'text-slate-500 dark:text-slate-300')}>{name}</a>)}</div>
   <div className="hidden items-center gap-4 sm:flex"><button onClick={onStart} className="text-sm font-semibold text-navy dark:text-white">Login</button><button onClick={onStart} className="inline-flex items-center gap-2 rounded-xl bg-navy px-5 py-3 text-sm font-bold text-white transition hover:bg-blue-900 dark:bg-softblue dark:text-navy">Get Started <ArrowUpRight size={16}/></button><button onClick={()=>setDark(!dark)} className="rounded-lg p-2 text-navy hover:bg-slate-100 dark:text-white dark:hover:bg-slate-800" aria-label={dark?'Switch to light theme':'Switch to dark theme'}>{dark?<Sun size={20}/>:<Moon size={20}/>}</button></div>
   <div className="flex gap-2 sm:hidden"><button onClick={()=>setDark(!dark)} className="rounded-lg p-2 dark:text-white" aria-label="Toggle theme">{dark?<Sun/>:<Moon/>}</button><button onClick={()=>setOpen(!open)} aria-label={open?'Close menu':'Open menu'} aria-expanded={open} className="rounded-lg p-2 dark:text-white">{open?<X/>:<Menu/>}</button></div>
  </nav>
  {open&&<div className="flex flex-col gap-2 border-t px-5 py-4 sm:hidden dark:border-slate-700">{links.map(([name,href])=><a key={name} className="rounded-lg p-3 text-sm font-semibold text-navy dark:text-white" href={href} onClick={()=>setOpen(false)}>{name}</a>)}<button className="rounded-xl bg-navy p-3 font-bold text-white" onClick={()=>{onStart();setOpen(false)}}>Get started</button></div>}
 </header>
}
