import { CandlestickSeries, createChart } from "lightweight-charts";
import { createFakeBars } from "./fake-bars";
import { PriceZones, type PriceZone } from "./price-zones";

const bars = createFakeBars(500);
const chart = createChart(document.querySelector<HTMLElement>("#chart")!, {
  autoSize: true,
  layout: { attributionLogo: false },
});
const candles = chart.addSeries(CandlestickSeries, {
  upColor: "#d32f2f",
  wickUpColor: "#d32f2f",
  downColor: "#1976d2",
  wickDownColor: "#1976d2",
  borderVisible: false,
  priceFormat: { type: "price", precision: 0, minMove: 1 },
});
candles.setData(bars);

// 띠의 위아래와 시작 날짜를 봉 하나에 맞춘다.
// 띠가 그 봉의 고가, 저가, 가운데에서 벗어나면 위치가 틀린 것이다.
function zoneFromBar(index: number, id: string, label: string, color: string): PriceZone {
  const bar = bars[index];
  return { id, label, top: bar.high, bottom: bar.low, from: bar.time, color };
}

const zones = [
  zoneFromBar(380, "volume", "매물대", "rgba(255, 152, 0, 0.3)"),
  zoneFromBar(410, "support", "지지", "rgba(76, 175, 80, 0.3)"),
  zoneFromBar(460, "resistance", "저항", "rgba(156, 39, 176, 0.3)"),
];
candles.attachPrimitive(new PriceZones(zones));

const lastClose = bars[bars.length - 1].close;
candles.createPriceLine({ price: lastClose * 1.03, title: "익절가", color: "#d32f2f" });
candles.createPriceLine({ price: lastClose * 0.98, title: "평단", color: "#424242" });
candles.createPriceLine({ price: lastClose * 0.92, title: "손절가", color: "#1976d2" });

const info = document.querySelector<HTMLElement>("#info")!;
chart.subscribeClick((event) => {
  const zone = zones.find((candidate) => candidate.id === event.hoveredInfo?.objectId);
  info.textContent = zone
    ? `${zone.label}: ${zone.bottom.toLocaleString()}~${zone.top.toLocaleString()}원, ${zone.from}부터`
    : "띠를 누르면 이름과 가격이 나온다";
});

chart.timeScale().setVisibleLogicalRange({ from: 360, to: 505 });
