"""9장: 분할 투자 화면(app/dca.html)의 dcaVsLump(engine/engine.js)를 파이썬으로 옮겨
사이트 월 수익률(data/etf/monthly.json)로 모든 시작 월의 일시 투자와 분할 투자를 비교한다.
환경변수 ETF_SITE = 사이트 소스 루트."""
import json
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없습니다. 사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
M = json.loads((Path(os.environ["ETF_SITE"]) / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))


def quantile(a, q):                          # engine.js quantile(선형 보간)
    s = sorted(a)
    p = (len(s) - 1) * q
    i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def dca_vs_lump(r, H):
    out = []
    for s in range(len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H                      # 매달 초 1/H 투입, 넣지 않은 돈은 수익 0
            lump *= 1 + r[s + k]
            dca *= 1 + r[s + k]
        out.append((s, lump, dca))
    return out


def start_of(r):                              # commonWindow([r])
    s = len(r)
    for t in range(len(r) - 1, -1, -1):
        if r[t] is None:
            break
        s = t
    return s


AMT = 12_000_000
for asset in ("TIGERUS500", "KODEX200", "KODEXGOLD", "KTB10"):
    raw = M["returns"][asset]
    s0 = start_of(raw)
    r = raw[s0:]
    print(f"\n{asset}: {M['months'][s0]}~{M['months'][-1]} ({len(r)}개월), 총 금액 {AMT:,}원")
    print("  분할 기간  시작 월  분할이 앞선 비율   일시 중앙값    분할 중앙값    일시 하위10%   분할 하위10%")
    for H in (6, 12, 24):
        w = dca_vs_lump(r, H)
        L, D = [x[1] for x in w], [x[2] for x in w]
        win = sum(d > l for _, l, d in w) / len(w)
        print(f"  {H:3d}개월   {len(w):5d}   {win:8.0%}      {AMT * quantile(L, .5):12,.0f} {AMT * quantile(D, .5):12,.0f}"
              f" {AMT * quantile(L, .1):12,.0f} {AMT * quantile(D, .1):12,.0f}")

r = M["returns"]["TIGERUS500"]
r = r[start_of(r):]
w = dca_vs_lump(r, 12)
lose = [(M["months"][start_of(M["returns"]["TIGERUS500"]) + s], l, d) for s, l, d in w if d > l]
print("\nTIGERUS500 12개월: 분할이 앞선 시작 월")
for m, l, d in lose:
    print(f"  {m}  일시 {l:.3f}배  분할 {d:.3f}배")
gap = sorted((d - l) for _, l, d in w)
print(f"분할 - 일시 차이(배): 최소 {gap[0]:+.3f}, 중앙 {quantile(gap, .5):+.3f}, 최대 {gap[-1]:+.3f}")
