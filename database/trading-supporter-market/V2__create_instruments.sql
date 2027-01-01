create table instruments (
    id          integer generated always as identity primary key,
    market_code text    not null references markets (code),
    code        text    not null,
    isin        char(12), -- 미국 종목은 출처가 주지 않아 비어 있을 수 있다
    name        text    not null,
    kind        text    not null check (kind in ('STOCK', 'ETF', 'INDEX')),
    currency    char(3) not null, -- ISO 4217 통화 코드
    unique (market_code, code)
);

grant select, insert, update on instruments to market_data_collector;
grant select on instruments to trading_supporter_api;
