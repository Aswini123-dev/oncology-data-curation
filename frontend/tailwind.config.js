/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        clinical: {
          50: "#f0f9f9",
          100: "#d9f0ef",
          600: "#0d7377",
          700: "#0a5a5d",
          800: "#084547",
        },
      },
    },
  },
  plugins: [],
};
