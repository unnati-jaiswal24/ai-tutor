/** @type {import('tailwindcss').Config} */
export default { darkMode:'class', content:['./index.html','./src/**/*.{js,jsx}'], theme:{extend:{fontFamily:{sans:['Inter','sans-serif']},colors:{navy:'#0F1E38',softblue:'#98B8E4',sage:'#6f9f86'},boxShadow:{soft:'0 16px 60px rgba(15,30,56,.09)'},animation:{marquee:'marquee 38s linear infinite',appear:'appear .7s ease-out both'},keyframes:{marquee:{'0%':{transform:'translateX(0)'},'100%':{transform:'translateX(-50%)'}},appear:{from:{opacity:0,transform:'translateY(18px)'},to:{opacity:1,transform:'translateY(0)'}}}}},
  plugins:[] }
