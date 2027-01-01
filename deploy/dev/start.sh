#!/bin/sh
# 개발용 서버를 띄우고 DB의 표를 최신으로 맞춘다. 표 만들기가 실패하면 이 명령도 실패한다.
set -eu
cd "$(dirname "$0")"

docker compose up -d --wait
docker compose run --rm db-migrator
