import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f2f7ff",
          100: "#e3edff",
          500: "#3a6df0",
          600: "#2c56d1",
          700: "#2445ab",
        },
      },
    },
  },
  plugins: [],
};
export default config;
