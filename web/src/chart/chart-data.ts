import type { CandlestickData, HistogramData, WhitespaceData } from "lightweight-charts";
import type { DailyBar } from "./daily-bars";

/** 거래가 없던 날은 날짜만 넘겨 그 자리를 비운다. */
export function toCandle(bar: DailyBar): CandlestickData<string> | WhitespaceData<string> {
  const { tradeDate: time, open, high, low, close } = bar;
  if (open == null || high == null || low == null) return { time };
  return { time, open, high, low, close };
}

/** 거래량 0은 「0주」이고, 빈 값은 「아직 모른다」이다. */
export function toVolume(bar: DailyBar): HistogramData<string> | WhitespaceData<string> {
  const { tradeDate: time, volume } = bar;
  if (volume == null) return { time };
  return { time, value: volume };
}
