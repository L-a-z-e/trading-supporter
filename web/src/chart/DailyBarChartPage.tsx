import { useQuery } from "@tanstack/react-query";
import { DailyBarChart } from "./DailyBarChart";
import { fetchDailyBars } from "./daily-bars";

export function DailyBarChartPage({ marketCode, code }: { marketCode: string; code: string }) {
  const { data, isPending, isError, refetch } = useQuery({
    queryKey: ["daily-bars", marketCode, code],
    queryFn: () => fetchDailyBars(marketCode, code),
  });

  if (isPending) return <p className="p-4">일봉을 받는 중</p>;
  if (isError) {
    return (
      <p className="p-4">
        일봉을 받지 못했습니다.{" "}
        <button className="cursor-pointer underline" onClick={() => refetch()}>
          다시 시도
        </button>
      </p>
    );
  }

  const last = data.bars.at(-1);
  return (
    <main className="p-4">
      <h1 className="text-xl font-bold">{data.name}</h1>
      {last && (
        <p>
          {last.tradeDate} 종가 {last.close.toLocaleString()} {data.currency}
        </p>
      )}
      <DailyBarChart bars={data.bars} />
    </main>
  );
}
