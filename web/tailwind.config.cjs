/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0b0e14",
        panel: "#121722",
        border: "#1f2733",
        text: "#d7dee8",
        muted: "#7b8695",
        green: "#3fb950",
        amber: "#d29922",
        red: "#f85149",
        accent: "#58a6ff",
        success: "#22c55e",
        warning: "#f59e0b",
        error: "#ef4444",
        info: "#3b82f6",
        surface: "#1e2530",
        overlay: "#2a3140",
      },
      fontFamily: {
        sans: ["ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(88,166,255,.15), 0 8px 30px rgba(0,0,0,.35)",
      },
    },
  },
  plugins: [],
};
