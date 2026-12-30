#!/usr/bin/env bash
# 두 DB를 하나씩만 띄워 번갈아 잰다. 먼저 ./load.sh로 데이터를 넣는다.
# 이어서 PostgreSQL의 행 순서를 두 번 바꿔 잰다. 그래서 다시 재려면 ./load.sh부터 실행한다.
#   postgres_by_day   날짜 순서. 한 종목의 일봉이 가장 많이 흩어진 상태
#   postgres_repacked REPACK으로 종목 순서로 다시 놓은 상태
# 실행: ./run.sh [종목 수] [회수]   결과: results.csv
set -euo pipefail
cd "$(dirname "$0")"
STOCKS=${1:-10000}
ROUNDS=${2:-3}

measure() { # 결과에 적을 이름, DB, 회차
  docker compose stop postgres mysql >/dev/null 2>&1   # 껐다 켜서 DB의 메모리를 비운다
  # PostgreSQL이 쓰는 운영체제의 파일 캐시도 비운다. MySQL은 O_DIRECT라 이 캐시를 쓰지 않는다
  docker compose run --rm --no-deps -T --entrypoint bash postgres -c \
    'sync; find /var/lib/postgresql -type f -path "*/base/*" -exec dd if={} iflag=nocache count=0 status=none \;' 2>/dev/null
  docker compose up -d --wait "$2" >/dev/null 2>&1
  docker compose run --rm --no-deps -T bench "$2" "$STOCKS" "$3" 2>/dev/null | sed "s/^/$1,$3,/" >> results.csv
  echo "[${SECONDS}초] ${3}회차 $1 끝"
}

javac --release 25 -d build Bench.java
echo "db,round,work,ms,check" > results.csv
for ((round = 1; round <= ROUNDS; round++)); do
  order="postgres mysql"; ((round % 2 == 0)) && order="mysql postgres"
  for db in $order; do measure "$db" "$db" "$round"; done
done

reorder() { # 정렬할 인덱스, 결과에 적을 이름
  docker compose up -d --wait postgres >/dev/null 2>&1
  docker compose exec -T postgres psql -U postgres -d market -q -c '\timing on' \
    -c "repack (concurrently) daily_bars using index $1" -c '\timing off' -c "vacuum analyze daily_bars"
  for ((round = 1; round <= ROUNDS; round++)); do measure "$2" postgres "$round"; done
}
reorder daily_bars_trade_date postgres_by_day
reorder daily_bars_pkey postgres_repacked

python3 summarize.py
