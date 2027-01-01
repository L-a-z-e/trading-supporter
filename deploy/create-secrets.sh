#!/bin/sh
# 비밀번호를 무작위로 만들어 저장소 밖에 둔다. 이미 있는 파일은 건드리지 않는다.
# 사용법: deploy/create-secrets.sh dev
set -eu

case "${1:-}" in
  dev | live) ;;
  *) echo "사용법: $0 dev|live" >&2; exit 1 ;;
esac

dir="$HOME/.config/trading-supporter/$1"
umask 077 # 새로 만드는 폴더와 파일은 본인만 읽을 수 있다
mkdir -p "$dir"

for name in postgres-password redis-password \
  db-migrator-password market-data-collector-password trading-supporter-api-password; do
  if [ -s "$dir/$name" ]; then
    echo "있음: $dir/$name"
  else
    openssl rand -hex 32 > "$dir/$name"
    echo "만듦: $dir/$name"
  fi
done
