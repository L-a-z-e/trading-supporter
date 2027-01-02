import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { DailyBarChartPage } from "./chart/DailyBarChartPage";
import "./index.css";

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1 } } });

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <DailyBarChartPage marketCode="KOSPI" code="005930" />
    </QueryClientProvider>
  </StrictMode>,
);
