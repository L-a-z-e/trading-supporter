from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from pydantic import ValidationError

from market_data_collector.daily_bar import DailyBar

VALID: dict[str, Any] = {
    "trade_date": date(2026, 1, 5),
    "open": Decimal(100),
    "high": Decimal(110),
    "low": Decimal(90),
    "close": Decimal(105),
    "volume": 1000,
}


def test_거래가_없던_날은_시가_고가_저가를_함께_비운다() -> None:
    no_trade: dict[str, Any] = {"open": None, "high": None, "low": None}
    bar = DailyBar(**VALID | no_trade)
    assert bar.close == 105


@pytest.mark.parametrize(
    "wrong",
    [
        {"open": None},
        {"close": None},
        {"close": Decimal(-1)},
        {"low": Decimal(0)},
        {"close": Decimal("NaN")},
        {"volume": -1},
    ],
)
def test_틀린_값은_거절한다(wrong: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        DailyBar(**VALID | wrong)
