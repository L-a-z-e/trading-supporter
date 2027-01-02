import { expect, test } from "vitest";
import { toCandle, toVolume } from "./chart-data";

const bar = { tradeDate: "2026-01-05", open: 100, high: 110, low: 90, close: 105.5, volume: 1000 };

test("일봉의 네 가격을 캔들로 바꾼다", () => {
  expect(toCandle(bar)).toEqual({ time: "2026-01-05", open: 100, high: 110, low: 90, close: 105.5 });
});

test("거래가 없던 날은 캔들 자리를 비운다", () => {
  expect(toCandle({ ...bar, open: null, high: null, low: null, volume: 0 })).toEqual({ time: "2026-01-05" });
});

test("거래량 0은 0으로, 모르는 거래량은 빈 자리로 바꾼다", () => {
  expect(toVolume(bar)).toEqual({ time: "2026-01-05", value: 1000 });
  expect(toVolume({ ...bar, volume: 0 })).toEqual({ time: "2026-01-05", value: 0 });
  expect(toVolume({ ...bar, volume: null })).toEqual({ time: "2026-01-05" });
});
