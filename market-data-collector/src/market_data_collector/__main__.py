"""삼성전자의 전체 일봉을 받아 개발용 시세 DB에 저장한다.

실행: uv run python -m market_data_collector
"""

import logging
import sys
from pathlib import Path

import psycopg

from market_data_collector.daily_bar_store import save_provisional_bars
from market_data_collector.instrument import Instrument
from market_data_collector.quote_source import QuotesNotReceived, QuoteSource
from market_data_collector.quote_source.yahoo import YahooQuoteSource

PASSWORD_FILE = Path.home() / ".config/trading-supporter/dev/market-data-collector-password"

# 종목 목록 받기(시세-1)를 만들면 instruments 표에서 읽는다.
SAMSUNG_ELECTRONICS = Instrument(
    market_code="KOSPI", code="005930", isin="KR7005930003", name="삼성전자", kind="STOCK", currency="KRW"
)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    source: QuoteSource = YahooQuoteSource()
    try:
        bars = source.fetch_daily_bars(SAMSUNG_ELECTRONICS)
    except QuotesNotReceived as error:
        sys.exit(f"못 받음: {error}")
    with psycopg.connect(
        host="127.0.0.1",
        port=15432,
        dbname="trading_supporter_market",
        user="market_data_collector",
        password=PASSWORD_FILE.read_text().strip(),
        connect_timeout=5,
    ) as connection:
        saved = save_provisional_bars(connection, SAMSUNG_ELECTRONICS, bars, source.name)
    print(f"{SAMSUNG_ELECTRONICS.name}: {bars[0].trade_date}~{bars[-1].trade_date} {saved}행 저장")


if __name__ == "__main__":
    main()
