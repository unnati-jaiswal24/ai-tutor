import { useEffect, useState } from 'react'
import { ArrowRight, BookOpenCheck, FileSearch, Image as ImageIcon, ShieldCheck } from 'lucide-react'
import Navbar from './components/Navbar'
import PreviewCard from './components/PreviewCard'
import StudySpace from './components/StudySpace'
import { brand, features, visuals } from './data'

function Hero({ onStart }) {
  return <section id="home" className="hero-section overflow-hidden">
    <div className="site-container grid min-h-[min(690px,calc(100svh-76px))] items-center gap-8 pt-14 lg:grid-cols-[.95fr_1.05fr] lg:pt-0">
      <div className="animate-appear pb-4 lg:py-20">
        <h1 className="hero-title">Study smarter.<span>Understand deeper.</span></h1>
        <p className="mt-6 max-w-[510px] text-lg leading-[1.8] text-gray-700 dark:text-slate-300">{brand.description}</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <button onClick={onStart} className="button-primary">Get started <ArrowRight size={18}/></button>
          <a href="#how-it-works" className="button-outline">How it works</a>
        </div>
      </div>
      <div className="hero-photo animate-appear self-end" style={{animationDelay: '.13s'}}>
        <img src="/media/study-hero.webp" alt="Two students studying together with a book and laptop" width="1100" height="900" fetchPriority="high"/>
      </div>
    </div>
  </section>
}

function Features() {
  const icons = [FileSearch, BookOpenCheck, ImageIcon, ShieldCheck]
  return <section id="features" className="section-space bg-white dark:bg-slate-950">
    <div className="site-container">
      <div className="section-heading text-center">
        <p className="eyebrow">Our features</p>
        <h2>From reading pages to<br className="hidden sm:block"/> real understanding.</h2>
        <div className="heading-line mx-auto"/>
      </div>
      <div className="mt-12 grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-4">
        {features.map((feature, i) => {
          const Icon = icons[i]
          return <article key={feature.title} className="feature-card group">
            <span className="icon-box mx-auto"><Icon size={27} strokeWidth={1.8}/></span>
            <h3 className="mt-6 text-lg font-extrabold tracking-tight text-navy dark:text-white">{feature.title}</h3>
            <p className="mt-3 text-sm leading-7 text-gray-600 dark:text-slate-300">{feature.text}</p>
          </article>
        })}
      </div>
    </div>
  </section>
}

function About() {
  return <section id="about" className="section-space lavender-section">
    <div className="site-container grid items-center gap-12 lg:grid-cols-2 lg:gap-20">
      <div className="about-collage">
        <img src="/media/study-collage.webp" alt="Students learning independently, collaborating on a laptop and taking handwritten notes" width="1100" height="820" loading="lazy"/>
      </div>
      <div className="section-heading">
        <p className="eyebrow">About us</p>
        <h2>Your textbook,<br/>now a conversation.</h2>
        <div className="heading-line"/>
        <p className="mt-7 leading-8 text-gray-700 dark:text-slate-300">LumaLearn is a friendly AI tutor for curious students who want to understand their study material, not just memorize it. Upload your own chapter and ask questions in a space built for learning.</p>
        <p className="mt-4 leading-8 text-gray-700 dark:text-slate-300">Our tutor searches your document before answering, connects explanations to source pages, and shows a relevant science diagram when it helps. It runs with local Ollama models and requires no paid API.</p>
      </div>
    </div>
  </section>
}

function Process() {
  const steps = [['Upload your PDF', 'We extract the text and make it searchable.'], ['Ask a question', 'We retrieve the most relevant passages.'], ['Get a grounded answer', 'See an explanation, page sources and one relevant diagram when available.']]
  return <section id="how-it-works" className="section-space bg-white dark:bg-slate-950">
    <div className="site-container">
      <div className="section-heading text-center"><p className="eyebrow">How it works</p><h2>Three steps to clarity.</h2><div className="heading-line mx-auto"/></div>
      <div className="mt-12 grid items-center gap-10 lg:grid-cols-2 lg:gap-20">
        <div className="space-y-4">
          {steps.map(([title, description], i) => <div key={title} className="surface-card flex items-center gap-5 p-5"><span className="icon-box shrink-0 text-lg font-bold">{i + 1}</span><div><h3 className="font-extrabold text-navy dark:text-white">{title}</h3><p className="mt-1 text-sm leading-6 text-gray-600 dark:text-slate-300">{description}</p></div></div>)}
          <a href="#study" className="button-primary mt-4">Try the study space <ArrowRight size={18}/></a>
        </div>
        <PreviewCard/>
      </div>
    </div>
  </section>
}
function GalleryImage({ item }) {
  const [failed, setFailed] = useState(false)
  return <div className="flex h-32 w-full items-center justify-center bg-[#f6f2fb]">
    {failed ? (
      <div role="img" aria-label={item.title + ' diagram unavailable'} className="flex flex-col items-center gap-2 px-3 text-center text-sm font-semibold text-[#7254a6]">
        <ImageIcon size={26} aria-hidden="true"/>
        <span>Diagram unavailable</span>
      </div>
    ) : (
      <img src={item.path} alt={item.title} onError={() => setFailed(true)} className="block h-full w-full object-contain"/>
    )}
  </div>
}

function DiagramGallery() {
  const [paused, setPaused] = useState(false)
  return <section aria-label="Science illustrations" className="overflow-hidden border-y border-purple-100 bg-white py-6 dark:border-slate-800 dark:bg-slate-950">
    <div className="site-container mb-4 flex items-center justify-between gap-4"><div className="flex items-center gap-2 text-sm font-semibold text-gray-600 dark:text-slate-300"><ImageIcon size={17}/> Science diagrams</div><button onClick={() => setPaused(!paused)} className="text-sm font-semibold text-primary dark:text-[#cbb8ed]" aria-pressed={paused}>{paused ? "Play gallery" : "Pause gallery"}</button></div>
    <div className="overflow-hidden"><div className="gallery-track flex w-max gap-4 pb-2" style={{animationPlayState: paused ? "paused" : undefined}}>
      {[...visuals, ...visuals].map((item, i) => <figure key={item.path + i} aria-hidden={i >= visuals.length ? true : undefined} className="surface-card w-56 shrink-0 overflow-hidden sm:w-64"><GalleryImage item={item}/><figcaption className="px-4 py-3 text-sm font-semibold text-navy dark:text-white">{item.title}</figcaption></figure>)}
    </div></div>
  </section>
}

export default function App() {
  const [dark, setDark] = useState(() => window.localStorage.getItem('lumalearn-theme') === 'dark')
  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
    window.localStorage.setItem('lumalearn-theme', dark ? 'dark' : 'light')
  }, [dark])
  const onStart = () => document.getElementById('study')?.scrollIntoView({behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'})
  return <>
    <Navbar dark={dark} setDark={setDark} onStart={onStart}/>
    <main>
      <Hero onStart={onStart}/>
      <Features/>
      <About/>
      <Process/>
      <DiagramGallery/>
      <StudySpace/>
    </main>
    <footer className="border-t border-purple-100 bg-white py-8 text-center text-sm text-gray-600 dark:border-slate-800 dark:bg-slate-950 dark:text-slate-300">© 2026 LumaLearn AI Tutor · Built for learning, powered by your own chapter.</footer>
  </>
}
