"""야후의 응답과 모양이 같은 지어낸 값으로 시험한다. 야후를 부르지 않는다."""

from datetime import date
from decimal import Decimal
from typing import Any

import pandas as pd
import pytest
import yfinance as yf

from market_data_collector.instrument import Instrument
from market_data_collector.quote_source import QuotesNotReceived
from market_data_collector.quote_source.yahoo import YahooQuoteSource, to_daily_bars

INSTRUMENT = Instrument("KOSPI", "000000", None, "시험 종목", "STOCK", "KRW")


def yahoo_frame(rows: dict[str, tuple[float, float, float, float, int]]) -> pd.DataFrame:
    return pd.DataFrame(
        list(rows.values()),
        columns=["Open", "High", "Low", "Close", "Volume"],
        index=pd.DatetimeIndex(list(rows), tz="Asia/Seoul"),
    )


def answer(monkeypatch: pytest.MonkeyPatch, result: Any) -> None:
    def history(*_: object, **__: object) -> Any:
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(yf.Ticker, "history", history)


def test_가격을_십진수로_바꾼다() -> None:
    [bar] = to_daily_bars(yahoo_frame({"2026-01-05": (0.1, 0.3, 0.1, 0.2, 7)}), today=date(2026, 1, 6))
    assert (bar.trade_date, bar.open, bar.close, bar.volume) == (date(2026, 1, 5), Decimal("0.1"), Decimal("0.2"), 7)


def test_오늘_행과_거래량이_0인_행은_뺀다() -> None:
    frame = yahoo_frame(
        {
            "2026-01-05": (100, 110, 90, 105, 1000),
            "2026-01-06": (105, 105, 105, 105, 0),
            "2026-01-07": (106, 108, 104, 107, 500),
        }
    )
    assert [bar.trade_date for bar in to_daily_bars(frame, today=date(2026, 1, 7))] == [date(2026, 1, 5)]


def test_열이_없으면_실패한다() -> None:
    frame = yahoo_frame({"2026-01-05": (100, 110, 90, 105, 1000)}).drop(columns="Close")
    with pytest.raises(KeyError):
        to_daily_bars(frame, today=date(2026, 1, 6))


@pytest.mark.parametrize(
    "result", [yahoo_frame({}), yahoo_frame({"2026-01-05": (1, 1, 1, 1, 0)}), TimeoutError("5초 지남")]
)
def test_쓸_수_있는_행이_없으면_못_받음이다(monkeypatch: pytest.MonkeyPatch, result: Any) -> None:
    answer(monkeypatch, result)
    with pytest.raises(QuotesNotReceived):
        YahooQuoteSource().fetch_daily_bars(INSTRUMENT)
