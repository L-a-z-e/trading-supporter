export interface Bar {
  time: string; // 예: "2026-12-24"
  open: number;
  high: number;
  low: number;
  close: number;
}

// 0 이상 1 미만의 수를 만든다. 시작 값이 같으면 항상 같은 순서로 나온다.
function createRandom(seed: number): () => number {
  let state = seed;
  return () => {
    state = (state * 48271) % 2147483647;
    return state / 2147483647;
  };
}

// 주말을 뺀 가짜 일봉을 만든다. 실행할 때마다 같은 값이다.
export function createFakeBars(count: number): Bar[] {
  const random = createRandom(7);
  const bars: Bar[] = [];
  const day = new Date("2025-01-02T00:00:00Z");
  let previousClose = 40000;

  while (bars.length < count) {
    const weekday = day.getUTCDay();
    if (weekday !== 0 && weekday !== 6) {
      const open = previousClose;
      const close = Math.round(open * (1 + (random() - 0.5) * 0.04));
      bars.push({
        time: day.toISOString().slice(0, 10),
        open,
        high: Math.round(Math.max(open, close) * (1 + random() * 0.01)),
        low: Math.round(Math.min(open, close) * (1 - random() * 0.01)),
        close,
      });
      previousClose = close;
    }
    day.setUTCDate(day.getUTCDate() + 1);
  }
  return bars;
}
