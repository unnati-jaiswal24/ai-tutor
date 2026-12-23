import { useState } from 'react'
import { BookOpenCheck, Menu, Moon, Sun, X } from 'lucide-react'
import { brand } from '../data'

const links = [['Features', '#features'], ['How it works', '#how-it-works'], ['About', '#about']]

export default function Navbar({ dark, setDark, onStart }) {
  const [open, setOpen] = useState(false)
  return (
    <header className="sticky top-0 z-40 border-b border-purple-100 bg-white/95 backdrop-blur dark:border-slate-700 dark:bg-slate-950/95">
      <nav className="site-container flex h-[76px] items-center justify-between gap-4" aria-label="Main navigation">
        <a href="#home" onClick={() => setOpen(false)} className="flex shrink-0 items-center gap-2.5 text-primary dark:text-[#cbb8ed]" aria-label="LumaLearn home">
          <BookOpenCheck size={29} strokeWidth={2.3}/>
          <span className="text-xl font-extrabold tracking-tight">{brand.name}<span className="ml-2 hidden align-middle text-[10px] font-bold tracking-widest sm:inline">{brand.suffix}</span></span>
        </a>
        <div className="hidden items-center gap-9 md:flex">
          {links.map(([name, href]) => <a key={href} href={href} className="nav-link">{name}</a>)}
        </div>
        <div className="flex items-center gap-3">
          <button onClick={() => setDark(!dark)} className="theme-toggle" aria-label={dark ? 'Switch to light theme' : 'Switch to dark theme'}>{dark ? <Sun size={19}/> : <Moon size={19}/>}</button>
          <button onClick={onStart} className="button-primary hidden min-w-[102px] sm:inline-flex">Login</button>
          <button onClick={() => setOpen(!open)} className="theme-toggle md:hidden" aria-label={open ? 'Close menu' : 'Open menu'} aria-expanded={open} aria-controls="mobile-links">{open ? <X size={20}/> : <Menu size={20}/>}</button>
        </div>
      </nav>
      {open && <div id="mobile-links" className="site-container flex flex-col gap-3 border-t border-purple-100 py-4 md:hidden dark:border-slate-700">
        {links.map(([name, href]) => <a key={href} href={href} className="nav-link py-2" onClick={() => setOpen(false)}>{name}</a>)}
        <button className="button-primary" onClick={() => { onStart(); setOpen(false) }}>Login</button>
      </div>}
    </header>
  )
}
