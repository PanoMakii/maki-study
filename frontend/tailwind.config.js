/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        paper: {
          light: "#FFFDF9",
          DEFAULT: "#FAF6EE",
          dark: "#F4EEE0",
          aged: "#EFE6D5"
        },
        ink: {
          pen: "#1E293B",
          black: "#0F172A",
          blue: "#1E40AF",
          royal: "#2563EB",
          red: "#B91C1C",
          pencil: "#64748B"
        },
        highlight: {
          yellow: "#FEF08A",
          green: "#BBF7D0",
          pink: "#FBCFE8",
          blue: "#BAE6FD"
        },
        ruled: "#E2D9C8",
        marginLine: "#E09891",
        spiral: "#94A3B8"
      },
      fontFamily: {
        handwriting: ['"Caveat"', '"Kalam"', 'cursive'],
        serif: ['"Lora"', '"Merriweather"', 'Georgia', 'serif'],
        sans: ['"Inter"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace']
      },
      boxShadow: {
        notebook: "0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.05), inset 0 0 10px rgba(0, 0, 0, 0.02)",
        page: "2px 2px 8px rgba(0, 0, 0, 0.06), inset 0 0 40px rgba(0, 0, 0, 0.02)"
      }
    },
  },
  plugins: [],
}
