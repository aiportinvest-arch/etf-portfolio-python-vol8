"""13장: 일 단위 평가액(v2_fee2/v2_navs.parquet)에서 D-2·D-1·주식 70% 정적의 실거래 구간 낙폭을 사건별로 센다.

예산 -15% 를 넘은 사건마다 고점·저점·깊이·회복일을 내고, 2020-03-23 저점 뒤 회복 거래일을 다시 잰다.
"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
COLS = {"D-2": "D:D2-O0-S0", "D-1": "D:D1-O0-S0", "주식 70% 정적": "D:CDC-O0-S0"}
BUDGET = -0.15


def live(s):
    """실거래 구간(2020-01~2026-10)만 자르고, 2019년 마지막 값을 출발점으로 붙인다."""
    base = s.loc[:"2019-12-31"].iloc[-1:]
    return pd.concat([base, s.loc["2020-01-01":"2026-10-31"]])


def episodes(s, thr):
    """고점 아래로 내려가 thr 보다 깊어진 구간마다 (고점일, 저점일, 깊이, 회복일)을 돌려준다."""
    dd = s / s.cummax() - 1
    out, peak, i = [], s.index[0], 0
    while i < len(s):
        if dd.iloc[i] == 0:
            peak = s.index[i]
        elif dd.iloc[i] < thr:
            j = i
            while j < len(s) and dd.iloc[j] < 0:
                j += 1
            seg = dd.iloc[i:j]
            rec = s.index[j] if j < len(s) else None
            out.append((peak, seg.idxmin(), float(seg.min()), rec))
            i = j
            continue
        i += 1
    return out


def longest_underwater(s):
    dd, run, best = s / s.cummax() - 1, 0, 0
    for v in dd:
        run = run + 1 if v < 0 else 0
        best = max(best, run)
    return best


print("== 1. 실거래 구간에서 예산 -15% 를 넘은 사건")
for name, col in COLS.items():
    s = live(nav[col])
    for p, t, d, r in episodes(s, BUDGET):
        rec = f"{r.date()} 회복" if r is not None else "2026-10 말까지 미회복"
        last_day = s.index.to_series().groupby(s.index.to_period("M")).transform("max")
        ms = s[s.index == last_day].loc[:r if r is not None else s.index[-1]]   # 달마다 마지막 거래일 값
        mdd_m = (ms / ms.cummax() - 1).loc[p:].min()
        print(f"{name:<9} 고점 {p.date()} -> 저점 {t.date()}  일 기준 {d:.1%}  월말 기준 {mdd_m:.1%}  {rec}")

print("\n== 2. 2020-03-23 저점에서 이전 고점 회복까지")
for name, col in COLS.items():
    s = live(nav[col])
    low = s.loc["2020-03-01":"2020-03-31"].idxmin()
    peak_val = s.loc[:low].max()
    after = s.loc[low:]
    rec = after[after >= peak_val].index[0]
    days = len(after.loc[:rec]) - 1
    print(f"{name:<9} 저점 {low.date()}  회복 {rec.date()}  {days}거래일")

print("\n== 3. 고점 아래 머문 가장 긴 기간(실거래 구간, 거래일)")
for name, col in COLS.items():
    print(f"{name:<9} {longest_underwater(live(nav[col]))}")

print("\n== 4. 2020-03 다음으로 깊었던 D-1 낙폭")
s = live(nav[COLS["D-1"]])
eps = [e for e in episodes(s, -0.10) if not (e[0] <= pd.Timestamp("2020-03-23") <= e[1])]
for p, t, d, r in eps:
    print(f"D-1 고점 {p.date()} -> 저점 {t.date()}  {d:.1%}")
