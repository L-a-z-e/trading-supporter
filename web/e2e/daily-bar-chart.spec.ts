import { expect, test } from "@playwright/test";

// 지어낸 값이다. 받은 시세는 커밋하지 않는다.
const dailyBars = {
  name: "시험종목",
  currency: "KRW",
  bars: [
    { tradeDate: "2026-01-05", open: 1000, high: 1100, low: 900, close: 1050, volume: 1000 },
    { tradeDate: "2026-01-06", open: null, high: null, low: null, close: 1050, volume: 0 },
    { tradeDate: "2026-01-07", open: 1060, high: 1250, low: 1040, close: 1234, volume: null },
  ],
};
const url = "**/api/instruments/KOSPI/005930/daily-bars";

test("받는 동안 받는 중이라고 알리고, 받으면 이름과 최근 종가와 차트를 보인다", async ({ page }) => {
  let respond = () => {};
  const held = new Promise<void>((resolve) => (respond = resolve));
  await page.route(url, async (route) => {
    await held;
    await route.fulfill({ json: dailyBars });
  });

  await page.goto("/");
  await expect(page.getByText("일봉을 받는 중")).toBeVisible();

  respond();
  await expect(page.getByRole("heading", { name: "시험종목" })).toBeVisible();
  await expect(page.getByText("2026-01-07 종가 1,234 KRW")).toBeVisible();
  await expect(page.locator("canvas").first()).toBeVisible();
});

test("한 번 더 불러도 실패하면 알리고, 다시 시도를 누르면 받는다", async ({ page }) => {
  let calls = 0;
  let serverIsUp = false;
  await page.route(url, async (route) => {
    calls++;
    // Spring은 500에도 JSON 본문을 준다.
    await route.fulfill(serverIsUp ? { json: dailyBars } : { status: 500, json: { status: 500 } });
  });

  await page.goto("/");
  await expect(page.getByText("일봉을 받지 못했습니다.")).toBeVisible();
  expect(calls).toBe(2);

  serverIsUp = true;
  await page.getByRole("button", { name: "다시 시도" }).click();
  await expect(page.getByRole("heading", { name: "시험종목" })).toBeVisible();
});
