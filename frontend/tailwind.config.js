/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'cyber': {
          'black': '#0a0e17',
          'dark': '#111827',
          'darker': '#0d1117',
          'cyan': '#00f0ff',
          'cyan-dim': '#00f0ff40',
          'magenta': '#ff00aa',
          'magenta-dim': '#ff00aa40',
          'green': '#00ff88',
          'green-dim': '#00ff8840',
          'amber': '#ffaa00',
          'amber-dim': '#ffaa0040',
          'red': '#ff3366',
          'red-dim': '#ff336640',
          'purple': '#a855f7',
        }
      },
      fontFamily: {
        'mono': ['JetBrains Mono', 'Fira Code', 'monospace'],
        'sans': ['Inter', 'system-ui', 'sans-serif'],
      },
      backgroundImage: {
        'cyber-grid': 'linear-gradient(rgba(0, 240, 255, 0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0, 240, 255, 0.03) 1px, transparent 1px)',
        'cyber-gradient': 'linear-gradient(180deg, rgba(0, 240, 255, 0.05) 0%, transparent 100%)',
      },
      animation: {
        'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
        'scan-line': 'scan-line 4s linear infinite',
        'data-flow': 'data-flow 1s linear infinite',
      },
      keyframes: {
        'pulse-glow': {
          '0%, 100%': { boxShadow: '0 0 5px rgba(0, 240, 255, 0.3)' },
          '50%': { boxShadow: '0 0 20px rgba(0, 240, 255, 0.6)' },
        },
        'scan-line': {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100%)' },
        },
        'data-flow': {
          '0%': { backgroundPosition: '0% 0%' },
          '100%': { backgroundPosition: '100% 0%' },
        }
      }
    },
  },
  plugins: [],
}