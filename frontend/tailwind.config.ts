// frontend/tailwind.config.ts
import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: { sans: ["Inter", "Arial", "sans-serif"] },
      boxShadow: {
        neo: "4px 4px 0 #000",
        "neo-lg": "6px 6px 0 #000",
        "neo-xl": "8px 8px 0 #000",
      },
    },
  },
  plugins: [],
} satisfies Config;