from dataclasses import dataclass


@dataclass(frozen=True)
class Instrument:
    """시세를 받을 종목 하나."""

    market_code: str  # markets 표의 code. 예: KOSPI
    code: str
    isin: str | None
    name: str
    kind: str
    currency: str
