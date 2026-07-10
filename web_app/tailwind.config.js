/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: "media",
  theme: {
    extend: {
      colors: {
        era: {
          bg: "#0b1120",
          panel: "#121a2e",
          border: "#233047",
        },
      },
    },
  },
  plugins: [],
};
