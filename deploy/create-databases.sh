#!/bin/sh
# PostgreSQL에 계정과 DB를 만든다. 이미 있으면 건너뛰므로 띄울 때마다 실행해도 된다.
# 컨테이너 안에서 실행한다. 비밀번호는 /run/secrets의 파일에서 읽는다.
set -eu

PGPASSWORD="$(cat /run/secrets/postgres-password)"
export PGPASSWORD

psql -h postgres -U postgres -v ON_ERROR_STOP=1 --quiet --tuples-only <<'SQL'
\set migrator_password `cat /run/secrets/db-migrator-password`
\set collector_password `cat /run/secrets/market-data-collector-password`
\set api_password `cat /run/secrets/trading-supporter-api-password`

-- \gexec는 조회 결과로 나온 글자를 SQL로 실행한다. 없는 계정만 결과에 나온다.
select format('create role %I login password %L', name, password)
from (values
    ('trading_supporter_db_migrator', :'migrator_password'),
    ('market_data_collector',         :'collector_password'),
    ('trading_supporter_api',         :'api_password')
) as account (name, password)
where not exists (select from pg_roles where rolname = name)
\gexec

select 'create database trading_supporter_market owner trading_supporter_db_migrator'
where not exists (select from pg_database where datname = 'trading_supporter_market')
\gexec

-- PostgreSQL은 모든 계정의 접속을 기본으로 허용한다. 필요한 계정만 남긴다.
revoke connect, temporary on database trading_supporter_market from public;
grant connect on database trading_supporter_market to market_data_collector, trading_supporter_api;
SQL
echo "계정과 DB 준비 끝"
