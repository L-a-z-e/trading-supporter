from collections.abc import Sequence

import psycopg

from market_data_collector.daily_bar import DailyBar
from market_data_collector.instrument import Instrument

UPSERT_INSTRUMENT = """
insert into instruments (market_code, code, isin, name, kind, currency)
values (%(market_code)s, %(code)s, %(isin)s, %(name)s, %(kind)s, %(currency)s)
on conflict (market_code, code) do update
set isin = excluded.isin, name = excluded.name, kind = excluded.kind, currency = excluded.currency
returning id
"""

# 확정된 행은 공식 값이다. 임시값으로 덮어쓰지 않는다.
UPSERT_PROVISIONAL_BAR = """
insert into daily_bars (instrument_id, trade_date, open, high, low, close, volume,
                        price_source, volume_source, confirmed, received_at)
values (%(instrument_id)s, %(trade_date)s, %(open)s, %(high)s, %(low)s, %(close)s, %(volume)s,
        %(source)s, %(volume_source)s, false, now())
on conflict (instrument_id, trade_date) do update
set open = excluded.open, high = excluded.high, low = excluded.low, close = excluded.close,
    volume = excluded.volume, price_source = excluded.price_source, volume_source = excluded.volume_source,
    received_at = excluded.received_at
where not daily_bars.confirmed
"""


def save_provisional_bars(
    connection: psycopg.Connection, instrument: Instrument, bars: Sequence[DailyBar], source: str
) -> int:
    """종목과 임시 일봉을 한 트랜잭션으로 저장하고, 넣거나 고친 일봉의 수를 돌려준다."""
    with connection.transaction(), connection.cursor() as cursor:
        row = cursor.execute(UPSERT_INSTRUMENT, vars(instrument)).fetchone()
        assert row is not None  # do update는 항상 한 행을 돌려준다
        cursor.executemany(
            UPSERT_PROVISIONAL_BAR,
            [
                {
                    **bar.model_dump(),
                    "instrument_id": row[0],
                    "source": source,
                    "volume_source": None if bar.volume is None else source,
                }
                for bar in bars
            ],
        )
        return cursor.rowcount
