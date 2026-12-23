import voice from './assets/diagrams/voice.svg?no-inline'
import music from './assets/diagrams/music.svg?no-inline'
import soundWaves from './assets/diagrams/sound-waves.svg?no-inline'
import echo from './assets/diagrams/echo.svg?no-inline'
import tuningFork from './assets/diagrams/tuning-fork.svg?no-inline'
import cupPhone from './assets/diagrams/cup-phone.svg?no-inline'

/** Replace sample preview/marketing values in this one place. These are fictional demo values, never actual evaluation. */
export const brand = {name:'LumaLearn',suffix:'AI TUTOR',eyebrow:'YOUR CHAPTER. YOUR CLARITY.',headline:['STUDY SMARTER.','UNDERSTAND DEEPER.'],description:'Upload a chapter. Ask anything. Get clear, source-backed explanations with a diagram whenever it truly helps.',cta:'Start learning'}
export const preview = {label:'SAMPLE DATA',chapter:'The Sound of Science',subtitle:'Class 9 Science • Chapter 11',score:'92%',change:'+12% this week',stats:[{label:'Pages',value:'14'},{label:'Concepts',value:'28'},{label:'Questions',value:'16'}],bars:[{label:'Mon',value:48},{label:'Wed',value:72},{label:'Fri',value:92}],insight:'Complex topics become easier when every answer links back to your own study material.',disclaimer:'Illustrative values only. Not measured user results.'}
export const features=[{number:'01',title:'Upload your chapter',text:'Turn a chapter PDF into organized, searchable learning material.'},{number:'02',title:'Ask with confidence',text:'Get concise answers grounded in relevant passages, with page citations.'},{number:'03',title:'See the explanation',text:'A matching diagram appears when the system is confident it will help.'},{number:'04',title:'Know what’s missing',text:'When the chapter has no answer, your tutor says so instead of guessing.'}]
export const visuals = [
  {title: 'Vibrations', path: tuningFork},
  {title: 'Experiment', path: cupPhone},
  {title: 'Human voice', path: voice},
  {title: 'Music', path: music},
  {title: 'Sound waves', path: soundWaves},
  {title: 'Reflection', path: echo},
]
export const starterQuestions=['How is sound produced?','What are compression and rarefaction?','How is the human voice produced?']
