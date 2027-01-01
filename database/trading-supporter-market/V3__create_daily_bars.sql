-- 정규장 가격이고 분할만 반영한다. 배당과 유상증자는 반영하지 않는다.
create table daily_bars (
    instrument_id integer        not null references instruments (id),
    trade_date    date           not null, -- 거래소의 현지 날짜
    open          numeric(18, 6) check (open > 0),
    high          numeric(18, 6) check (high > 0),
    low           numeric(18, 6) check (low > 0),
    close         numeric(18, 6) not null check (close > 0),
    volume        bigint         check (volume >= 0), -- 아직 받지 않았으면 비어 있다
    price_source  text           not null,
    volume_source text,
    confirmed     boolean        not null,
    received_at   timestamptz    not null,
    primary key (instrument_id, trade_date),
    -- 거래가 없던 날은 시가, 고가, 저가가 함께 비어 있다.
    check (num_nulls(open, high, low) in (0, 3)),
    check ((volume is null) = (volume_source is null))
);

grant select, insert, update on daily_bars to market_data_collector;
grant select on daily_bars to trading_supporter_api;
