/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./App.tsx",
    "./index.tsx",
    "./components/**/*.{js,ts,jsx,tsx}",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        mono: ['Fira Code', 'monospace'],
      },
      colors: {
        'cyan-glow': '#06b6d4',
        'yellow-glow': '#f59e0b',
        'red-glow': '#ef4444',
      },
      boxShadow: {
        cyan: '0 0 15px 2px rgba(6, 182, 212, 0.7)',
        yellow: '0 0 15px 2px rgba(245, 158, 11, 0.7)',
        red: '0 0 20px 5px rgba(239, 68, 68, 0.8)',
      },
      animation: {
        'pulse-glow': 'pulse-glow 2s infinite ease-in-out',
      },
      keyframes: {
        'pulse-glow': {
          '0%, 100%': { opacity: 0.7 },
          '50%': { opacity: 1 },
        },
      },
    },
  },
  plugins: [],
};

