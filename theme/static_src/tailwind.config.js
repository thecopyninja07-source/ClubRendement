/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    '../../templates/**/*.html',
    '../../**/templates/**/*.html',
  ],
  theme: {
    extend: {
      colors: {
        'cr-black': '#000000',
        'cr-white': '#FFFFFF',
        'cr-red': '#E30613',
        'cr-dark': '#111111',
        'cr-gray': '#222222',
      },
      fontFamily: {
        'sans': ['Inter', 'Poppins', 'sans-serif'],
      },
    },
  },
  plugins: [],
}