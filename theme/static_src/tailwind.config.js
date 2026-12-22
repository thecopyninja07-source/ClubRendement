/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    // main templates folder
    "../../templates/**/*.html",

    // accounts app templates
    "../../accounts/templates/**/*.html",

    // dashboard app templates
    "../../dashboard/templates/**/*.html",

    // theme templates
    "./templates/**/*.html"
  ],

  theme: {
    extend: {
      colors: {
        'cr-black': '#000000',
        'cr-white': '#FFFFFF',
        'cr-red': '#E30613',
        'cr-dark': '#111111',
        'cr-gray': '#494941',
      },
      fontFamily: {
        'sans': ['Inter', 'Poppins', 'sans-serif'],
      },
    },
  },

  plugins: [],
};
