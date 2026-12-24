#!/usr/bin/env python3
"""국토교통부 아파트 매매 실거래가를 받아 화면용 파일(data/trades.js)로 정리합니다.

쓰는 법
  python3 fetch_trades.py            실제 데이터 받기 (인증키 필요)
  python3 fetch_trades.py --check    인증키가 되는지 1번만 호출해 보기
  python3 fetch_trades.py --sample   인증키 없이 예시 데이터 만들기

인증키는 이 폴더의 인증키.txt 또는 환경 변수 DATA_GO_KR_KEY에서 읽습니다.
인증키.txt는 .gitignore에 있어 커밋되지 않습니다. 결과 파일과 오류 메시지에도 키를 남기지 않습니다.
공공데이터 서버는 해외 접속을 막는 것으로 보여, 한국에서 접속하는 컴퓨터에서 실행해야 합니다.
받은 원본은 .cache 폴더에 달별로 저장해, 다시 실행하면 최근 달만 새로 받습니다.
"""
import argparse
import datetime as dt
import json
import os
import random
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

URL = "https://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev"
KEY_NAME = "DATA_GO_KR_KEY"
HERE = Path(__file__).resolve().parent
KEY_FILE = HERE / "인증키.txt"
CACHE = HERE / ".cache"
OUT = HERE / "data" / "trades.js"
KST = dt.timezone(dt.timedelta(hours=9))

MONTHS = 120          # 가격 추이 기간 (10년)
PRICE_MONTHS = 6      # 시세를 계산하는 최근 기간
RECENT_MONTHS = 12    # 단지별 거래 내역을 보여주는 기간
REFRESH_MONTHS = 4    # 늦은 신고와 계약 해제를 반영하려고 매번 다시 받는 달 수
PAGE_ROWS = 1000

# 공공 API는 전용면적만 줍니다. 공급면적은 전용면적 ÷ 0.76으로 어림한 값입니다.
SUPPLY_RATIO = 0.76
M2_PER_PYEONG = 3.305785

DISTRICTS = {
    "11740": "서울 강동구",
    "11710": "서울 송파구",
    "41450": "경기 하남시",
    "41131": "성남시 수정구",
    "41135": "성남시 분당구",
    "11170": "서울 용산구",
}
REGIONS = [
    ("sp", "송파"),
    ("gd", "강동"),
    ("hn", "하남"),
    ("wr", "위례·산성"),
    ("ys", "용산"),
    ("bd", "분당"),
    ("pg", "판교"),
]
# 위례와 판교는 구가 아니라 법정동 이름으로 나눕니다. 하남시 위례동의 법정동은 학암동입니다.
WIRYE = {
    "11710": {"장지동", "거여동"},
    "41450": {"학암동"},
    "41131": {"창곡동", "산성동", "신흥동"},
}
PANGYO = {"판교동", "삼평동", "백현동", "운중동"}


class ApiError(Exception):
    pass


def read_key():
    key = os.environ.get(KEY_NAME, "")
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8-sig")
    return re.sub(r"\s", "", key)


def region_of(code, dong):
    """지역코드와 법정동 이름으로 지역군을 정합니다. 관심 지역이 아니면 None."""
    if dong in WIRYE.get(code, ()):
        return "wr"
    whole = {"11710": "sp", "11740": "gd", "41450": "hn", "11170": "ys"}
    if code in whole:
        return whole[code]
    if code == "41135":
        return "pg" if dong in PANGYO else "bd"
    return None


def supply_pyeong(area):
    return area / SUPPLY_RATIO / M2_PER_PYEONG


def size_band(area):
    """공급면적 10평 단위: 0=20평 미만, 1=20평대, 2=30평대, 3=40평대, 4=50평 이상."""
    return min(4, max(0, int(supply_pyeong(area) // 10) - 1))


def month_list(today, count):
    y, m = today.year, today.month
    out = []
    for _ in range(count):
        out.append(f"{y}{m:02d}")
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return out[::-1]


def months_before(today, count):
    """오늘부터 count개월 전 날짜 (YYYY-MM-DD)."""
    total = today.year * 12 + today.month - 1 - count
    y, m = divmod(total, 12)
    last = (dt.date(y + (m == 11), (m + 1) % 12 + 1, 1) - dt.timedelta(days=1)).day
    return dt.date(y, m + 1, min(today.day, last)).isoformat()


def parse_page(body):
    """응답 XML 한 쪽을 (전체 건수, 받은 항목 수, 거래 목록)으로 바꿉니다."""
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        raise ApiError("응답이 XML 형식이 아닙니다") from None
    code = (root.findtext(".//resultCode") or root.findtext(".//returnReasonCode") or "").strip()
    if code not in ("00", "000"):
        msg = root.findtext(".//returnAuthMsg") or root.findtext(".//resultMsg") or "알 수 없는 응답"
        raise ApiError(f"{msg.strip()} (코드 {code or '없음'})")
    total = int(root.findtext(".//totalCount") or 0)
    items = root.findall(".//item")
    rows = []
    for item in items:
        def text(tag):
            return (item.findtext(tag) or "").strip()
        if text("cdealType"):      # 계약이 해제된 거래는 뺍니다
            continue
        rows.append({
            "date": f"{int(text('dealYear'))}-{int(text('dealMonth')):02d}-{int(text('dealDay')):02d}",
            "price": int(text("dealAmount").replace(",", "")),   # 만원
            "area": float(text("excluUseAr")),
            "floor": text("floor"),
            "name": text("aptNm"),
            "dong": text("umdNm"),
            "seq": text("aptSeq"),
            "built": text("buildYear"),
            "direct": text("dealingGbn") == "직거래",
        })
    return total, len(items), rows


def request_page(key, code, month, page, rows=PAGE_ROWS):
    # 포털은 같은 키를 두 모양(Encoding, Decoding)으로 보여줍니다. 어느 쪽을 넣어도 되게 풀어서 씁니다.
    query = urllib.parse.urlencode({
        "serviceKey": urllib.parse.unquote(key), "LAWD_CD": code,
        "DEAL_YMD": month, "pageNo": page, "numOfRows": rows,
    })
    reason = ""
    for attempt in range(4):
        if attempt:
            time.sleep(2 ** attempt)
        try:
            with urllib.request.urlopen(f"{URL}?{query}", timeout=40) as res:
                return res.read()
        except urllib.error.HTTPError as err:
            reason = f"HTTP {err.code}"
            # 키가 틀려도 포털은 HTTP 403으로 답하므로, 본문에서 포털 오류 이름만 찾아 알려줍니다
            found = re.search(r"\b[A-Z][A-Z_]+_ERROR\b", err.read().decode("utf-8", "replace"))
            if found and "SERVICE_KEY" in found[0]:
                raise ApiError(f"인증키가 틀렸거나 아직 등록되지 않았습니다. 방금 신청했다면 한 시간쯤 뒤에 "
                               f"다시 해 보세요 ({found[0]})") from None
            if found:
                reason += f", {found[0]}"
            if err.code in (400, 401, 403, 404):
                break
        except OSError as err:    # 연결 실패, 시간 초과
            reason = type(err).__name__
    # 주소에 인증키가 들어 있으므로 원래 오류 대신 이유만 전합니다
    raise ApiError(f"서버 연결 실패 ({reason})") from None


def fetch_month(get, code, month):
    rows, seen, page = [], 0, 1
    while True:
        total, count, part = parse_page(get(code, month, page))
        rows += part
        seen += count
        if seen >= total:
            return rows
        if not count:
            raise ApiError(f"{DISTRICTS[code]} {month}: {total}건 중 {seen}건만 받았습니다")
        page += 1


def collect(get, today, use_cache=True):
    months = month_list(today, MONTHS)
    fresh = set(months[-REFRESH_MONTHS:])
    trades = []
    for code, label in DISTRICTS.items():
        for month in months:
            path = CACHE / f"{code}-{month}.json"
            if use_cache and month not in fresh and path.exists():
                rows = json.loads(path.read_text(encoding="utf-8"))
            else:
                rows = fetch_month(get, code, month)
                if use_cache:
                    CACHE.mkdir(exist_ok=True)
                    tmp = path.with_suffix(".tmp")
                    tmp.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
                    tmp.replace(path)
            for row in rows:
                region = region_of(code, row["dong"])
                if region:
                    trades.append({**row, "region": region, "code": code})
        print(f"  {label} 완료", file=sys.stderr)
    return trades


def summarize(trades, today, sample):
    """거래 목록을 화면에 필요한 만큼만 줄입니다."""
    months = month_list(today, MONTHS)
    index = {m: i for i, m in enumerate(months)}
    price_from = months_before(today, PRICE_MONTHS)
    recent_from = months_before(today, RECENT_MONTHS)

    buckets, dong_buckets, homes = {}, {}, {}
    for t in trades:
        band = size_band(t["area"])
        i = index.get(t["date"][:7].replace("-", ""))
        if i is not None:
            buckets.setdefault((t["region"], band), {}).setdefault(i, []).append(t["price"])
            dong_buckets.setdefault((t["region"], t["dong"], band), {}).setdefault(i, []).append(t["price"])
        # 같은 단지, 같은 전용면적(1㎡ 단위로 버림)끼리 묶습니다
        home = (t["region"], t["code"], t["seq"] or t["dong"] + t["name"], int(t["area"]))
        homes.setdefault(home, []).append(t)

    def monthly(by_month):
        return [[i, min(p), round(statistics.median(p)), max(p), len(p)] for i, p in sorted(by_month.items())]

    trend, dong_trend = {}, {}
    for (region, band), by_month in buckets.items():
        trend.setdefault(region, {})[band] = monthly(by_month)
    for (region, dong, band), by_month in sorted(dong_buckets.items()):
        dong_trend.setdefault(region, {}).setdefault(dong, {})[band] = monthly(by_month)

    out = []
    for (region, code, _, _), deals in homes.items():
        deals.sort(key=lambda t: t["date"], reverse=True)
        recent = [t for t in deals if t["date"] >= recent_from]
        if not recent:
            continue
        priced = [t["price"] for t in deals if t["date"] >= price_from]
        last = deals[0]
        out.append({
            "r": region, "n": last["name"], "g": DISTRICTS[code], "d": last["dong"], "y": last["built"],
            "a": last["area"], "p": round(supply_pyeong(last["area"])), "b": size_band(last["area"]),
            "m": round(statistics.median(priced)) if priced else None, "c": len(priced),
            "t": [[t["date"], t["price"], t["floor"], 1 if t["direct"] else 0] for t in recent],
        })
    out.sort(key=lambda h: (-h["c"], h["n"], h["a"]))
    return {
        "sample": sample,
        "updated": dt.datetime.now(KST).strftime("%Y-%m-%d %H:%M"),
        "months": months,
        "regions": [{"id": i, "name": n} for i, n in REGIONS],
        "trend": trend,
        "dongs": dong_trend,
        "homes": out,
    }


def write(data):
    OUT.parent.mkdir(exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(f"window.RADAR_DATA={text};\n", encoding="utf-8")
    tmp.replace(OUT)


def sample_source(today):
    """실제 API와 같은 모양의 예시 XML을 만듭니다. 단지명과 가격은 모두 지어낸 값입니다."""
    dongs = {
        "11740": [("고덕동", 5200)], "11710": [("잠실동", 8200), ("장지동", 5600)],
        "41450": [("망월동", 3600), ("학암동", 4300)], "41131": [("창곡동", 4700), ("신흥동", 3700)],
        "41135": [("정자동", 5200), ("백현동", 7000)], "11170": [("이촌동", 7800)],
    }
    first = month_list(today, MONTHS)[0]

    def get(code, month, page):
        rnd = random.Random(f"{code}{month}")
        age = (int(month[:4]) - int(first[:4])) * 12 + int(month[4:]) - int(first[4:])
        level = 0.55 + 0.45 * age / (MONTHS - 1)
        items = []
        for dong, unit in dongs[code]:
            for letter in "ABC":
                for area in (49.8, 59.9, 84.9, 114.8, 134.9):
                    if rnd.random() < 0.55:
                        continue
                    day = rnd.randint(1, 28)
                    if month == f"{today:%Y%m}" and day > today.day:
                        continue
                    price = round(supply_pyeong(area) * unit * level * rnd.uniform(0.92, 1.08) / 100) * 100
                    items.append(
                        f"<item><aptNm>예시{letter}단지</aptNm><aptSeq>{code}-{dong}-{letter}</aptSeq>"
                        f"<buildYear>{2004 + ord(letter) % 7}</buildYear><cdealType>{'O' if rnd.random() < .03 else ' '}</cdealType>"
                        f"<dealAmount>{price:,}</dealAmount><dealDay>{day}</dealDay><dealMonth>{int(month[4:])}</dealMonth>"
                        f"<dealYear>{month[:4]}</dealYear><dealingGbn>{'직거래' if rnd.random() < .06 else '중개거래'}</dealingGbn>"
                        f"<excluUseAr>{area}</excluUseAr><floor>{rnd.randint(1, 28)}</floor><umdNm>{dong}</umdNm></item>")
        return (f"<response><header><resultCode>000</resultCode><resultMsg>OK</resultMsg></header><body><items>"
                f"{''.join(items)}</items><totalCount>{len(items)}</totalCount></body></response>").encode()
    return get


def main():
    ap = argparse.ArgumentParser(description="아파트 매매 실거래가 받기")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="인증키가 되는지 확인")
    mode.add_argument("--sample", action="store_true", help="예시 데이터 만들기")
    args = ap.parse_args()
    today = dt.datetime.now(KST).date()

    if args.sample:
        write(summarize(collect(sample_source(today), today, use_cache=False), today, True))
        print(f"예시 데이터를 만들었습니다: {OUT}")
        return

    key = read_key()
    if not key:
        sys.exit(f"인증키가 없습니다. {KEY_FILE} 파일에 공공데이터포털 인증키를 붙여 넣고 저장해 주세요.")

    def get(code, month, page):
        return request_page(key, code, month, page)

    try:
        if args.check:
            month = month_list(today, 3)[0]
            total, _, _ = parse_page(request_page(key, "11710", month, 1, rows=1))
            print(f"인증키가 정상입니다. 송파구 {month[:4]}년 {int(month[4:])}월 거래 {total}건을 확인했습니다.")
            return
        data = summarize(collect(get, today), today, False)
        if not data["homes"]:
            raise ApiError("받은 거래가 하나도 없습니다")
        write(data)
    except ApiError as err:
        sys.exit(f"받지 못했습니다: {err}\n기존 데이터 파일은 그대로 두었습니다.")
    print(f"실제 데이터를 저장했습니다: {OUT} ({OUT.stat().st_size / 1e6:.1f}MB)")


if __name__ == "__main__":
    main()
