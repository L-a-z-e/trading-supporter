import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: "127.0.0.1", // 내 맥에서만 접속된다
    port: 15173,
    strictPort: true,
    proxy: { "/api": "http://127.0.0.1:18080" },
  },
  test: { include: ["src/**/*.test.ts"] },
});
