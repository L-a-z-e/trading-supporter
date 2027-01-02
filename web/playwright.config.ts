import { defineConfig } from "@playwright/test";

// 실제로 내보낼 빌드 결과를 띄워 시험한다. 개발 서버(15173)가 떠 있어도 함께 돌 수 있다.
const url = "http://127.0.0.1:15174";

export default defineConfig({
  testDir: "e2e",
  forbidOnly: !!process.env.CI,
  use: { baseURL: url },
  webServer: { command: "npm run build && npx vite preview --host 127.0.0.1 --port 15174 --strictPort", url },
});
