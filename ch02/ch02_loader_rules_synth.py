"""2장 직접 해 볼 것 3: 적재 모듈의 OHLC 판정·거래대금 메우기와 유동성 등급 식을 가상 자료로 시험한다.
모든 숫자는 지어낸 가상 값이다(표준 라이브러리만)."""
import statistics


def to_frame(rows):
    """etf_loader_kr.py 의 to_frame 규칙만 옮김: 시가·고가·저가가 모두 양수인 날이 90% 넘어야 OHLC 로 본다.
    거래대금(qv)이 없거나 0 이하이면 종가 x 거래량으로 메운다."""
    ok = sum(1 for r in rows if r["o"] > 0 and r["h"] > 0 and r["l"] > 0) / len(rows)
    has_ohlc = ok > 0.9
    out = []
    for r in rows:
        o, h, l = ((r[k] if r[k] > 0 else r["c"]) for k in "ohl") if has_ohlc else (None, None, None)
        qv = r["qv"] if r["qv"] and r["qv"] > 0 else r["c"] * r["v"]
        out.append({"c": r["c"], "o": o, "h": h, "l": l, "qv": qv})
    return has_ohlc, ok, out


def tier(m30, ccy="KRW"):
    """derive_etf.py 의 등급 식: 원화는 1300으로 나눠 달러 문턱(10억·1억·1천만)과 비교."""
    x = m30 / 1300.0 if ccy == "KRW" else m30
    return "A" if x >= 1e9 else "B" if x >= 1e8 else "C" if x >= 1e7 else "D"


def pctrank(vals, v):
    """나보다 작은 값의 수 / (전체 - 1) x 100."""
    return round(100.0 * sum(1 for x in vals if x < v) / max(1, len(vals) - 1), 1)


# 1) 시가가 비는 날이 많은 가상 종목: 6일 가운데 4일만 OHLC 가 온전(67%)
rows = [
    {"o": 100, "h": 101, "l": 99, "c": 100.5, "v": 1000, "qv": 100500},
    {"o": 0, "h": 0, "l": 0, "c": 100.7, "v": 0, "qv": 0},
    {"o": 101, "h": 102, "l": 100, "c": 100.7, "v": 800, "qv": None},
    {"o": 0, "h": 101, "l": 100, "c": 100.2, "v": 900, "qv": 90000},
    {"o": 100, "h": 101, "l": 99, "c": 100.9, "v": 700, "qv": 70600},
    {"o": 101, "h": 102, "l": 100, "c": 101.3, "v": 650, "qv": 65800},
]
has, ok, fr = to_frame(rows)
print(f"OHLC 온전한 날 비율 {ok:.0%} -> has_ohlc = {has}")
print("메운 거래대금:", [round(r["qv"], 1) for r in fr])
for extra in (40, 60):
    has2, ok2, _ = to_frame(rows * 3 + [rows[0]] * extra)
    print(f"온전한 날 {extra}일을 더하면 비율 {ok2:.1%} -> has_ohlc = {has2}")

# 2) 30거래일 거래대금의 중앙값으로 등급을 매긴다(가상 ETF 5종, 단위 원)
rnd_days = lambda base: [base * (0.7 + 0.02 * i) for i in range(30)]
etfs = {"대형 지수형(가상)": 16000e8, "미국 지수형(가상)": 2000e8, "섹터형(가상)": 400e8,
        "채권형(가상)": 90e8, "소형 테마형(가상)": 6e8}
m30 = {k: statistics.median(rnd_days(v)) for k, v in etfs.items()}
vals = list(m30.values())
print("\n가상 ETF            30일 중앙값(억 원)  달러 환산(백만)  등급  백분위")
for k, v in m30.items():
    print(f"{k:<14} {v / 1e8:14,.0f} {v / 1300 / 1e6:15,.1f}    {tier(v)}   {pctrank(vals, v):5.1f}")

# 3) 같은 금액을 원화 문턱(예: A 1,000억 원 이상, B 100억, C 10억)으로 바로 재면?
won = lambda x: "A" if x >= 1000e8 else "B" if x >= 100e8 else "C" if x >= 10e8 else "D"
print("\n원화 문턱으로 다시 매긴 등급:", {k: won(v) for k, v in m30.items()})
print("동률이 있을 때 백분위:", [pctrank([1, 2, 2, 3], x) for x in (1, 2, 2, 3)])
