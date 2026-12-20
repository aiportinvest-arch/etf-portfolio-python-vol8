"""23장: 분할 투자 화면 01 패널의 일 단위 재생(app/dca.html 의 tsCompute)을 옮겨, 화면이 처음 고르는 시작 월과
모든 시작 월에서 일시 투자와 분할 투자의 끝 금액을 센다.
입력: ETF_SITE/data/etf/lab.json (최근 504거래일, 첫 값 100인 지수)"""
import json, os, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없습니다. 사이트 소스가 없으면 ch23/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
LB = json.loads((SITE / "data" / "etf" / "lab.json").read_text(encoding="utf-8"))
ANN = 252
tdn = lambda n: max(1, round(n * ANN / 365))  # 달력일 -> 거래일


def series(k):
    a = LB["assets"][k]
    return LB["dates"][a["start"]:a["start"] + len(a["c"])], a["c"]


def month_starts(dates):
    N = len(dates)
    return [i for i in range(N - tdn(45)) if i == 0 or dates[i][:7] != dates[i - 1][:7]]


def ts_compute(c, s, H, amt):
    N = len(c); u0 = amt / c[s]
    buys = [s + tdn(30) * k for k in range(H) if s + tdn(30) * k <= N - 1]
    units = invested = 0.0; bi = 0; lump = dca = None
    for q in range(s, N):
        while bi < len(buys) and buys[bi] <= q:
            units += (amt / H) / c[buys[bi]]; invested += amt / H; bi += 1
        lump = u0 * c[q]; dca = units * c[q] + (amt - invested)
    return lump, dca, len(buys)


AMT, H = 12000, 12
print(f"자료 {LB['dates'][0]}~{LB['dates'][-1]} ({len(LB['dates'])}거래일), 사는 간격 tdn(30) = {tdn(30)}거래일")
for k in ("TIGERUS500", "KODEX200"):
    dates, c = series(k)
    MS = month_starts(dates)
    target = len(c) - ANN - 1
    first = min(MS, key=lambda x: abs(x - target))  # 화면이 처음 고르는 시작 월
    lump, dca, nb = ts_compute(c, first, H, AMT)
    print(f"\n[{k}] 시작 월 {len(MS)}개. 화면 첫 시작 {dates[first]}: 일시 {lump:,.0f}, 분할 {dca:,.0f}, 산 횟수 {nb}/{H}")
    rows = [(dates[s],) + ts_compute(c, s, H, AMT) for s in MS]
    full = [r for r in rows if r[3] == H]
    win = sum(r[2] > r[1] for r in rows)
    print(f"  모든 시작 월: 분할이 앞선 곳 {win}/{len(rows)} ({win / len(rows):.0%}), 12번 다 산 시작 월 {len(full)}개")
    worst = min(rows, key=lambda r: r[1])
    best = max(rows, key=lambda r: r[1])
    print(f"  일시 투자가 가장 나빴던 시작 {worst[0]}: 일시 {worst[1]:,.0f}, 분할 {worst[2]:,.0f} (산 횟수 {worst[3]})")
    print(f"  일시 투자가 가장 좋았던 시작 {best[0]}: 일시 {best[1]:,.0f}, 분할 {best[2]:,.0f} (산 횟수 {best[3]})")
    print("  시작 월별(앞 6개): " + "; ".join(f"{d} {l:,.0f}/{p:,.0f}" for d, l, p, _ in rows[:6]))
