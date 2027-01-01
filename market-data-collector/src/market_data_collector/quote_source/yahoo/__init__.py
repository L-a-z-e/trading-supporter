"""야후 어댑터. yfinance는 이 폴더에서만 쓴다."""

import logging
from datetime import date, datetime
from decimal import Decimal

import pandas as pd
import yfinance as yf

from market_data_collector.daily_bar import DailyBar
from market_data_collector.instrument import Instrument
from market_data_collector.quote_source import QuotesNotReceived

logger = logging.getLogger(__name__)

SYMBOL_SUFFIXES = {"KOSPI": ".KS", "KOSDAQ": ".KQ"}

# yfinance는 기본으로 오류를 숨기고 빈 표를 돌려준다. 이유를 알 수 있게 오류를 받는다.
yf.config.debug.hide_exceptions = False


class YahooQuoteSource:
    name = "YAHOO"

    def fetch_daily_bars(self, instrument: Instrument) -> list[DailyBar]:
        symbol = instrument.code + SYMBOL_SUFFIXES[instrument.market_code]
        try:
            # auto_adjust=False의 Close는 분할만 반영하고 배당은 반영하지 않은 가격이다.
            frame = yf.Ticker(symbol).history(period="max", auto_adjust=False, timeout=5)
        except Exception as error:
            raise QuotesNotReceived(f"야후 {symbol}: {error}") from error
        if frame.empty:
            raise QuotesNotReceived(f"야후 {symbol}: 빈 응답")
        bars = to_daily_bars(frame, today=datetime.now(frame.index.tz).date())
        if not bars:
            raise QuotesNotReceived(f"야후 {symbol}: 저장할 수 있는 행이 없다")
        return bars


def to_daily_bars(frame: pd.DataFrame, today: date) -> list[DailyBar]:
    """야후의 표를 일봉으로 바꾼다. 오늘 행과 거래량이 0인 행은 뺀다."""
    bars = []
    zero_volume = 0
    for timestamp, row in frame.iterrows():
        trade_date = timestamp.date()
        if trade_date >= today:  # 장중이면 종가가 아직 움직인다
            continue
        if row["Volume"] == 0:  # 휴장일이나 빠진 날을 대부분 전날 종가로 채운 행이다
            zero_volume += 1
            continue
        bars.append(
            DailyBar(
                trade_date=trade_date,
                open=to_decimal(row["Open"]),
                high=to_decimal(row["High"]),
                low=to_decimal(row["Low"]),
                close=to_decimal(row["Close"]),
                volume=row["Volume"],
            )
        )
    logger.info("야후: %d행 중 거래량이 0인 %d행을 뺐다", len(frame), zero_volume)
    return bars


def to_decimal(price: float) -> Decimal:
    # Decimal(0.1)은 0.1000000000000000055…가 된다. 글자로 바꾼 뒤 만들면 0.1이다.
    return Decimal(str(price))
