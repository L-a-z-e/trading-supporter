"""야후와 네이버의 국내 일봉을 공공데이터포털의 KRX 공식 값과 비교한다.

실행: python3 experiments/yahoo-daily-bars/compare_with_official.py
키:   ~/.config/trading-supporter/dev/data-go-kr-service-key
결과는 화면에만 출력한다. 받은 시세는 저장하지 않는다(야후와 네이버가 재배포를 금지한다).
"""

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
KEY_FILE = Path.home() / ".config/trading-supporter/dev/data-go-kr-service-key"
FIRST_DAY = "20200102"  # 공식 값이 있는 첫날
AFTER_MARKET_START = "20260914"  # 이날부터 네이버 일봉 종가는 저녁 가격이다
FIELDS = ("open", "high", "low", "close", "volume")
TOLERANCE = 0.0001  # 0.01%보다 크게 다르면 틀린 것으로 센다
STOCKS = [
    ("005930", "KS", "삼성전자"),
    ("000660", "KS", "SK하이닉스"),
    ("035720", "KS", "카카오"),
    ("005380", "KS", "현대차"),
    ("035420", "KS", "NAVER"),
    ("247540", "KQ", "에코프로비엠"),
    ("196170", "KQ", "알테오젠"),
    ("069500", "KS", "KODEX 200"),
]


def get(url, timeout=20):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", "replace")


def to_day(epoch_seconds):
    return datetime.fromtimestamp(epoch_seconds, KST).strftime("%Y%m%d")


def fetch_yahoo(symbol):
    """날짜별 [시가, 고가, 저가, 종가, 거래량]과 분할 목록 [(날짜, 비율)]."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=10y&interval=1d&events=splits"
    result = json.loads(get(url))["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    bars = {
        to_day(t): [quote[f][i] for f in FIELDS]
        for i, t in enumerate(result["timestamp"])
        if quote["close"][i] is not None
    }
    splits = result.get("events", {}).get("splits", {}).values()
    return bars, [(to_day(s["date"]), s["numerator"] / s["denominator"]) for s in splits]


def fetch_naver(code):
    url = f"https://fchart.stock.naver.com/sise.nhn?symbol={code}&timeframe=day&count=2500&requestType=0"
    rows = (row.split("|") for row in re.findall(r'data="([^"]+)"', get(url)))
    return {row[0]: [float(x) for x in row[1:6]] for row in rows}


def fetch_official(code):
    """분할이 반영되지 않은 값. 마지막 칸은 전날 대비(vs)다."""
    if code == "069500":
        path = "GetSecuritiesProductInfoService_V3/getETFPriceInfo_V3"
    else:
        path = "GetStockSecuritiesInfoService_V3/getStockPriceInfo_V3"
    query = urllib.parse.urlencode(
        {
            "serviceKey": KEY_FILE.read_text().strip(),
            "resultType": "json",
            "numOfRows": 3000,
            "pageNo": 1,
            "likeSrtnCd": code,
            "beginBasDt": FIRST_DAY,
        }
    )
    try:
        body = json.loads(get(f"https://apis.data.go.kr/1160100/{path}?{query}"))["response"]["body"]
    except urllib.error.HTTPError as error:
        # 요청 주소에 키가 있어 원래 오류를 그대로 내보내지 않는다.
        raise RuntimeError(f"공공데이터포털 HTTP {error.code}") from None
    names = ("mkp", "hipr", "lopr", "clpr", "trqu", "vs")
    items = [item for item in body["items"]["item"] if item["srtnCd"].endswith(code)]
    if not items or len(items) != body["totalCount"]:
        raise RuntimeError(f"공공데이터포털 {len(items)}행, 전체 {body['totalCount']}행")
    return {item["basDt"]: [float(item[n]) for n in names] for item in items}


def undo_splits(bar, day, splits):
    """야후 값을 분할 전 기준으로 되돌린다. 가격은 곱하고 거래량은 나눈다."""
    factor = 1
    for split_day, ratio in splits:
        if day < split_day:
            factor *= ratio
    return [price * factor for price in bar[:4]] + [bar[4] / factor]


def differs(value, official):
    return official != 0 and abs(value / official - 1) > TOLERANCE


def compare(stock):
    code, suffix, name = stock
    yahoo, splits = fetch_yahoo(f"{code}.{suffix}")
    naver = fetch_naver(code)
    official = fetch_official(code)
    days = sorted(official)

    missing = [day for day in days if day not in yahoo]
    wrong = {field: [] for field in FIELDS}
    for day in days:
        if day in yahoo:
            bar = undo_splits(yahoo[day], day, splits)
            for i, field in enumerate(FIELDS):
                if differs(bar[i], official[day][i]):
                    wrong[field].append((day, round((bar[i] / official[day][i] - 1) * 100, 2)))
    bad_days = set(missing).union(*({day for day, _ in found} for found in wrong.values()))

    before = [day for day in days if day < AFTER_MARKET_START and day in naver]
    naver_close = sum(differs(naver[day][3], official[day][3]) for day in before)
    naver_volume = sum(differs(naver[day][4], official[day][4]) for day in days if day in naver)

    # 기준가(종가 - 대비)가 전날 종가와 다르면 그 사이에 가격 조정이 있었다.
    adjusted = [
        (day, round((official[day][3] - official[day][5]) / official[prev][3], 5))
        for prev, day in zip(days, days[1:])
        if differs(official[day][3] - official[day][5], official[prev][3])
    ]

    print(f"\n== {name} {code}: 공식 {len(days)}일 ({days[0]}~{days[-1]})")
    print(f"야후: 틀린 날 {len(bad_days)}, 그중 빠진 날 {len(missing)} {missing[:5]}")
    for field, found in wrong.items():
        print(f"  {field} {len(found)}일, 최근 {found[-4:]}")
    print(f"네이버: 종가 {naver_close}일(2026-09-13까지), 거래량 {naver_volume}일이 공식과 다름")
    print(f"공식 기준가가 조정된 날 {len(adjusted)}번, 최근 {adjusted[-4:]}")
    return days


def main():
    with ThreadPoolExecutor(3) as pool:
        trading_days = list(pool.map(compare, STOCKS))[0]
    print()
    for index in ("^KS11", "^KQ11"):
        bars, _ = fetch_yahoo(index)
        print(f"{index}에 없는 거래일: {[day for day in trading_days if day not in bars]}")


if __name__ == "__main__":
    main()
