"""Chapter 13: from daily values (v2_fee2/v2_navs.parquet), list the live-span drawdowns of D-2, D-1 and static 70% by episode.

For each episode beyond the -15% budget: peak, trough, depth, recovery date; also trading days to recover after 2020-03-23.
"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (book test folder) is not set. Without the folder, read the saved output in ch13/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
COLS = {"D-2": "D:D2-O0-S0", "D-1": "D:D1-O0-S0", "static 70%": "D:CDC-O0-S0"}
BUDGET = -0.15


def live(s):
    """Cut the live span (2020-01 to 2026-10) and attach the last 2019 value as the starting point."""
    base = s.loc[:"2019-12-31"].iloc[-1:]
    return pd.concat([base, s.loc["2020-01-01":"2026-10-31"]])


def episodes(s, thr):
    """For each fall below the peak deeper than thr, return (peak date, trough date, depth, recovery date)."""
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


print("== 1. Live-span episodes beyond the -15% budget")
for name, col in COLS.items():
    s = live(nav[col])
    for p, t, d, r in episodes(s, BUDGET):
        rec = f"recovered {r.date()}" if r is not None else "not recovered by 2026-10"
        last_day = s.index.to_series().groupby(s.index.to_period("M")).transform("max")
        ms = s[s.index == last_day].loc[:r if r is not None else s.index[-1]]   # last trading day of each month
        mdd_m = (ms / ms.cummax() - 1).loc[p:].min()
        print(f"{name:<10} peak {p.date()} -> trough {t.date()}  daily {d:.1%}  month-end {mdd_m:.1%}  {rec}")

print("\n== 2. From the 2020-03-23 trough back to the earlier peak")
for name, col in COLS.items():
    s = live(nav[col])
    low = s.loc["2020-03-01":"2020-03-31"].idxmin()
    peak_val = s.loc[:low].max()
    after = s.loc[low:]
    rec = after[after >= peak_val].index[0]
    days = len(after.loc[:rec]) - 1
    print(f"{name:<10} trough {low.date()}  recovered {rec.date()}  {days} trading days")

print("\n== 3. Longest stretch below a peak (live span, trading days)")
for name, col in COLS.items():
    print(f"{name:<9} {longest_underwater(live(nav[col]))}")

print("\n== 4. Deepest D-1 drawdowns after 2020-03")
s = live(nav[COLS["D-1"]])
eps = [e for e in episodes(s, -0.10) if not (e[0] <= pd.Timestamp("2020-03-23") <= e[1])]
for p, t, d, r in eps:
    print(f"D-1 peak {p.date()} -> trough {t.date()}  {d:.1%}")
