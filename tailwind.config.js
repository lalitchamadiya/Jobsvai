/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./web/shared-ui/templates/**/*.html",
    "./web/public-website/**/templates/**/*.html",
    "./web/candidate-panel/**/templates/**/*.html",
    "./web/employer-panel/**/templates/**/*.html",
    "./web/web-admin/**/templates/**/*.html",
    "./web/shared-ui/static/js/**/*.js",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          navy: "#1E3A8A",
          "navy-dark": "#172554",
          teal: "#0D9488",
          "teal-dark": "#0F766E",
          amber: "#D97706",
          "amber-dark": "#B45309",
        },
      },
      fontFamily: {
        sans: [
          "Inter",
          "ui-sans-serif",
          "system-ui",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "Roboto",
          "sans-serif",
        ],
      },
    },
  },
  plugins: [],
};

