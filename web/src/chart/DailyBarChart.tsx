import { CandlestickSeries, createChart, HistogramSeries } from "lightweight-charts";
import { useEffect, useRef } from "react";
import { toCandle, toVolume } from "./chart-data";
import type { DailyBar } from "./daily-bars";

const BARS_PER_YEAR = 245; // 국내의 1년 거래일 수(어림)
const UP = "#d32f2f";
const DOWN = "#1976d2";

export function DailyBarChart({ bars }: { bars: DailyBar[] }) {
  const chartDiv = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const chart = createChart(chartDiv.current!, {
      autoSize: true,
      // 로고를 끄는 대신 고지문과 링크를 설정 화면에 넣는다(작업 20).
      layout: { attributionLogo: false },
    });

    const candles = chart.addSeries(CandlestickSeries, {
      upColor: UP,
      wickUpColor: UP,
      downColor: DOWN,
      wickDownColor: DOWN,
      borderVisible: false,
      priceFormat: { type: "price", precision: 0, minMove: 1 },
    });
    candles.setData(bars.map(toCandle));

    // 마지막 인자 1은 캔들 아래의 두 번째 칸이다.
    const volumes = chart.addSeries(HistogramSeries, { color: "#9e9e9e", priceFormat: { type: "volume" } }, 1);
    volumes.setData(bars.map(toVolume));

    chart.timeScale().setVisibleLogicalRange({ from: bars.length - BARS_PER_YEAR, to: bars.length });

    return () => chart.remove();
  }, [bars]);

  return <div ref={chartDiv} className="h-[70vh]" />;
}
