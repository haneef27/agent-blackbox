/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
    "./blackbox/**/*.py",
  ],
  theme: {
    extend: {
      colors: {
        // Agent Blackbox color system — curated for precision + clarity
        bg: "#0b0e14",
        panel: "#121722",
        border: "#1f2733",
        text: "#d7dee8",
        muted: "#7b8695",
        green: "#3fb950",
        amber: "#d29922",
        red: "#f85149",
        accent: "#58a6ff",
        // Semantic/functional colors
        success: "#22c55e",
        warning: "#f59e0b",
        error: "#ef4444",
        info: "#3b82f6",
        // Background variants
        surface: "#1e2530",
        overlay: "#2a3140",
      },
      fontFamily: {
        sans: ["ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
      spacing: {
        1: "0.25rem",
        2: "0.5rem",
        3: "0.75rem",
        4: "1rem",
        5: "1.25rem",
        6: "1.5rem",
        8: "2rem",
        10: "3rem",
        12: "4rem",
        16: "6rem",
      },
      borderRadius: {
        sm: "0.125rem",
        md: "0.375rem",
        lg: "0.5rem",
        full: "9999px",
      },
      keyframes: {
        accordion-down: {
          from: { height: 0 },
          to: { height: var(--radix-accordion-height) },
        },
        accordion-up: {
          from: { height: var(--radix-accordion-height) },
          to: { height: 0 },
        },
      },
      animation: {
        "accordion-down": "accordion-down 0.2s ease-out",
        "accordion-up": "accordion-up 0.2s ease-out",
      },
    },
  },
  plugins: [],
}