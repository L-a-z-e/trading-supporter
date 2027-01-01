create table markets (
    code      text primary key,
    country   char(2) not null, -- ISO 3166 나라 코드
    time_zone text    not null
);

-- 미국 시장은 종목 목록의 출처를 정할 때 더한다.
insert into markets (code, country, time_zone) values
    ('KOSPI',  'KR', 'Asia/Seoul'),
    ('KOSDAQ', 'KR', 'Asia/Seoul');

grant select on markets to market_data_collector, trading_supporter_api;
