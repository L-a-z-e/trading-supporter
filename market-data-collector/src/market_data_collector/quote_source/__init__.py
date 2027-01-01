"""시세 출처의 포트. 출처마다 어댑터를 하나씩 만든다."""

from typing import Protocol

from market_data_collector.daily_bar import DailyBar
from market_data_collector.instrument import Instrument


class QuotesNotReceived(Exception):
    """출처에서 쓸 수 있는 시세를 받지 못했다. 「데이터 없음」과 구분한다."""


class QuoteSource(Protocol):
    name: str  # daily_bars의 price_source와 volume_source에 적는 이름

    def fetch_daily_bars(self, instrument: Instrument) -> list[DailyBar]:
        """받을 수 있는 전체 기간의 일봉. 하나도 받지 못하면 QuotesNotReceived를 던진다."""
        ...
