#!/usr/bin/env bash
# 가짜 일봉을 한 번 만들어 두 DB에 똑같이 넣는다. 있던 표는 지우고 다시 만든다.
# 실행: ./load.sh [종목 수]   기본 10000종목 × 5000일 = 5천만 행
set -euo pipefail
cd "$(dirname "$0")"
STOCKS=${1:-10000}
PARTS=8

pg() { docker compose exec -T postgres psql -U postgres -d market -qAt -v ON_ERROR_STOP=1 "$@"; }
my() { docker compose exec -T mysql mysql -uroot -N market "$@"; }
wait_all() { for pid in "$@"; do wait "$pid"; done; }
step() { echo "[${SECONDS}초] $*"; }

docker compose up -d --wait postgres mysql >/dev/null 2>&1
docker compose exec -T -u root postgres sh -c 'rm -f /exchange/*.csv; chmod 777 /exchange'

# 평일 5000일. 앞의 4750일은 과거를 한꺼번에 받은 것, 뒤의 250일은 1년 동안 매일 쌓은 것이다.
pg <<'SQL'
drop table if exists trading_days;
create table trading_days as
select row_number() over (order by d)::int as n, d::date as trade_date
from generate_series(date '2007-01-01', date '2030-01-01', interval '1 day') d
where extract(isodow from d) < 6 order by d limit 5000;
SQL

row="s, trade_date, p, p * 1.01, p * 0.99, p * 1.005, 100000 + (s * 31 + n * 17) % 900000, 1, 1, 1, trade_date + time '16:10'"
price="(1000 + (s::bigint * 7919) % 90000 + (n * 37 + s * 13) % 1000)::numeric(18,4) as p"

step "파일 만들기"
pids=()
for ((i = 0; i < PARTS; i++)); do
  from=$((STOCKS * i / PARTS + 1)); to=$((STOCKS * (i + 1) / PARTS))
  pg -c "copy (select $row from generate_series($from, $to) s cross join lateral (select n, trade_date, $price from trading_days where n <= 4750 order by n) d) to '/exchange/history-$i.csv' csv" & pids+=($!)
done
pg -c "copy (select $row from trading_days t cross join lateral (select s, $price from generate_series(1, $STOCKS) s) x where n > 4750 order by n, s) to '/exchange/recent.csv' csv" & pids+=($!)
wait_all "${pids[@]}"

load_postgres() {
  pg <<'SQL'
drop table if exists daily_bars;
create table daily_bars (
  stock_id int not null, trade_date date not null,
  open numeric(18,4) not null, high numeric(18,4) not null, low numeric(18,4) not null, close numeric(18,4) not null,
  volume bigint not null, source smallint not null, revision int not null, confirmed boolean not null,
  received_at timestamptz not null
);
SQL
  for ((i = 0; i < PARTS; i++)); do pg -c "copy daily_bars from '/exchange/history-$i.csv' csv"; done
  pg -c "copy daily_bars from '/exchange/recent.csv' csv"
  pg -c "alter table daily_bars add primary key (stock_id, trade_date)"
  pg -c "create index daily_bars_trade_date on daily_bars (trade_date)"
  pg -c "vacuum analyze daily_bars"
  step "PostgreSQL 끝"
}

load_mysql() {
  my <<'SQL'
drop table if exists daily_bars;
create table daily_bars (
  stock_id int not null, trade_date date not null,
  open decimal(18,4) not null, high decimal(18,4) not null, low decimal(18,4) not null, close decimal(18,4) not null,
  volume bigint not null, source smallint not null, revision int not null, confirmed boolean not null,
  received_at timestamp not null,
  primary key (stock_id, trade_date)
);
SQL
  local pids=()
  for ((i = 0; i < PARTS; i++)); do
    my -e "set sql_log_bin=0; load data infile '/exchange/history-$i.csv' into table daily_bars fields terminated by ','" & pids+=($!)
  done
  wait_all "${pids[@]}"
  my -e "set sql_log_bin=0; load data infile '/exchange/recent.csv' into table daily_bars fields terminated by ','"
  my -e "set sql_log_bin=0; alter table daily_bars add index daily_bars_trade_date (trade_date); analyze table daily_bars" >/dev/null
  step "MySQL 끝"
}

step "두 DB에 넣기"
load_postgres & a=$!
load_mysql & b=$!
wait $a; wait $b

echo "PostgreSQL: $(pg -c "select count(*), sum(volume), sum(close) from daily_bars")"
echo "PostgreSQL 표|인덱스: $(pg -c "select pg_size_pretty(pg_table_size('daily_bars')), pg_size_pretty(pg_indexes_size('daily_bars'))")"
echo "MySQL:      $(my -e "select count(*), sum(volume), sum(close) from daily_bars")"
docker compose exec -T mysql sh -c 'du -h /var/lib/mysql/market/daily_bars.ibd'
docker compose exec -T -u root postgres sh -c 'rm -f /exchange/*.csv'
step "끝"
