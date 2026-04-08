import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#10212b",
        mist: "#eef4ef",
        ember: "#f06c4e",
        pine: "#1f5b50",
        sand: "#f7d8ae",
        slate: "#27414f",
      },
      boxShadow: {
        panel: "0 18px 40px rgba(16, 33, 43, 0.10)",
      },
      borderRadius: {
        panel: "1.5rem",
      },
      fontFamily: {
        sans: ["Space Grotesk", "Segoe UI", "sans-serif"],
        mono: ["IBM Plex Mono", "Consolas", "monospace"],
      },
    },
  },
  plugins: [],
} satisfies Config;

