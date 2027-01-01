"""실제 표(database/의 SQL)를 만든 임시 PostgreSQL에, 시세 받기 계정으로 저장한다."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path

import psycopg
import pytest
from testcontainers.community.postgres import PostgresContainer

from market_data_collector.daily_bar import DailyBar
from market_data_collector.daily_bar_store import save_provisional_bars
from market_data_collector.instrument import Instrument

MIGRATIONS = Path(__file__).parents[2] / "database/trading-supporter-market"
INSTRUMENT = Instrument("KOSPI", "000000", None, "시험 종목", "STOCK", "KRW")


def migration_number(file: Path) -> int:
    return int(file.name.split("__")[0].removeprefix("V"))


@pytest.fixture(scope="module")
def database() -> Iterator[str]:
    with PostgresContainer("postgres:19.0") as container:
        url = container.get_connection_url(driver=None)
        with psycopg.connect(url) as admin:
            admin.execute("create role market_data_collector")
            admin.execute("create role trading_supporter_api")
            for file in sorted(MIGRATIONS.glob("V*.sql"), key=migration_number):
                admin.execute(file.read_bytes())
        yield url


@pytest.fixture
def admin(database: str) -> Iterator[psycopg.Connection]:
    with psycopg.connect(database, autocommit=True) as connection:
        connection.execute("truncate instruments cascade")
        yield connection


@pytest.fixture
def collector(database: str, admin: psycopg.Connection) -> Iterator[psycopg.Connection]:
    with psycopg.connect(database, autocommit=True) as connection:
        connection.execute("set role market_data_collector")
        yield connection


def bar(day: int, close: int | str) -> DailyBar:
    price = Decimal(close)
    return DailyBar(trade_date=date(2026, 1, day), open=price, high=price, low=price, close=price, volume=10)


def closes(admin: psycopg.Connection) -> list[tuple[int, int]]:
    rows = admin.execute("select trade_date, close from daily_bars order by trade_date").fetchall()
    return [(trade_date.day, int(close)) for trade_date, close in rows]


def test_두_번_받아도_같은_날짜는_한_행이고_새_값으로_바뀐다(
    admin: psycopg.Connection, collector: psycopg.Connection
) -> None:
    assert save_provisional_bars(collector, INSTRUMENT, [bar(5, 100), bar(6, 101)], "YAHOO") == 2
    assert save_provisional_bars(collector, INSTRUMENT, [bar(5, 100), bar(6, 102)], "YAHOO") == 2
    assert closes(admin) == [(5, 100), (6, 102)]


def test_확정된_행은_임시값으로_덮어쓰지_않는다(admin: psycopg.Connection, collector: psycopg.Connection) -> None:
    save_provisional_bars(collector, INSTRUMENT, [bar(5, 100)], "YAHOO")
    admin.execute("update daily_bars set confirmed = true")
    assert save_provisional_bars(collector, INSTRUMENT, [bar(5, 999)], "YAHOO") == 0
    assert closes(admin) == [(5, 100)]


def test_저장하다가_실패하면_한_행도_남지_않는다(admin: psycopg.Connection, collector: psycopg.Connection) -> None:
    too_big = bar(6, "1e15")  # numeric(18, 6)에 들어가지 않는다
    with pytest.raises(psycopg.errors.NumericValueOutOfRange):
        save_provisional_bars(collector, INSTRUMENT, [bar(5, 100), too_big], "YAHOO")
    assert closes(admin) == []
    assert admin.execute("select count(*) from instruments").fetchone() == (0,)
