from datetime import date
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Price = Annotated[Decimal, Field(gt=0)]


class DailyBar(BaseModel):
    """한 종목의 하루치 시세. 거래가 없던 날은 시가, 고가, 저가가 함께 비어 있다."""

    model_config = ConfigDict(frozen=True)

    trade_date: date
    open: Price | None
    high: Price | None
    low: Price | None
    close: Price
    volume: Annotated[int, Field(ge=0)] | None  # 아직 받지 않았으면 비어 있다

    @model_validator(mode="after")
    def check_missing_prices(self) -> Self:
        missing = [self.open, self.high, self.low].count(None)
        if missing not in (0, 3):
            raise ValueError(f"시가, 고가, 저가는 함께 있거나 함께 비어야 한다: {self.trade_date}")
        return self
