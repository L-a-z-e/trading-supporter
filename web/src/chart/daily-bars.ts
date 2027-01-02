import type { components } from "../api/api-types";

export type DailyBar = components["schemas"]["DailyBar"];
export type DailyBarsResponse = components["schemas"]["DailyBarsResponse"];

export async function fetchDailyBars(marketCode: string, code: string): Promise<DailyBarsResponse> {
  const response = await fetch(`/api/instruments/${marketCode}/${code}/daily-bars`);
  // fetch는 404나 500이 와도 예외를 내지 않는다.
  if (!response.ok) throw new Error(`일봉 조회 실패: ${response.status}`);
  return response.json();
}
