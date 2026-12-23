/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] },
      colors: {
        primary: '#7254A6',
        navy: '#111827',
        lavender: '#EBE5F2',
        sage: '#6f9f86',
      },
      boxShadow: { soft: '0 8px 32px rgba(40, 28, 65, .07)' },
      animation: { appear: 'appear .65s ease-out both' },
      keyframes: {
        appear: {
          from: { opacity: 0, transform: 'translateY(14px)' },
          to: { opacity: 1, transform: 'translateY(0)' },
        },
      },
    },
  },
  plugins: [],
}
