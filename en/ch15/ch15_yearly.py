"""Chapter 15: build in advance the 'years it was right and wrong' form to publish after release (daily values of v2_fee2).

For each plan: each year's return, that of the same profile's benchmark, and whether that year's daily drawdown broke the budget.
"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (book test folder) is not set. Without the folder, read the saved output in ch15/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
P = {"A": ("A:AREV-O0-SR20", "A:C80-O0-S0", -0.25), "B": ("B:BREV-O0-S0", "B:C70-O0-S0", -0.18),
     "C": ("C:CREV-O0-S0", "C:C50-O0-S0", -0.12), "D-2": ("D:D2-O0-S0", "D:CDC-O0-S0", -0.15)}


def year_table(rx, bx, budget):
    s, b = nav[rx], nav[bx]
    ye_s, ye_b = s.groupby(s.index.year).last(), b.groupby(b.index.year).last()
    rows = []
    for y in ye_s.index:
        prev_s = ye_s.get(y - 1, s.iloc[0])
        prev_b = ye_b.get(y - 1, b.iloc[0])
        part = s.loc[str(y)]
        path = pd.concat([pd.Series([prev_s]), part.reset_index(drop=True)])
        mdd = float((path / path.cummax() - 1).min())   # daily max drawdown measured inside that year
        rows.append((y, ye_s[y] / prev_s - 1, ye_b[y] / prev_b - 1, mdd, mdd < budget))
    return rows


print("== 1. Plan against benchmark by year (%, 2007 from 3 January, 2026 to end of October)")
summary = {}
for k, (rx, bx, bud) in P.items():
    rows = year_table(rx, bx, bud)
    win = sum(r[1] > r[2] for r in rows)
    over = [r[0] for r in rows if r[4]]
    summary[k] = (win, len(rows), over)
    if k == "D-2":
        print(f"{'year':<5}{'D-2':>7}{'stat70':>8}{'diff':>7}{'in-year DD':>11}  over budget")
        for y, a, b, m, o in rows:
            print(f"{y:<5}{a * 100:>7.1f}{b * 100:>8.1f}{(a - b) * 100:>7.1f}{m * 100:>11.1f}  {'yes' if o else ''}")

print("\n== 2. Summary by plan: years ahead of the benchmark, years with daily drawdown over budget")
for k, (win, n, over) in summary.items():
    print(f"{k:<4} ahead in {win}/{n} years, over budget: {over if over else 'none'}")

print("\n== 3. Starting-point table (holdout and live spans, recovery after the 2020-03-23 trough)")
scores = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv", encoding="utf-8-sig").drop_duplicates("cand").set_index("cand")
cols = {"A": "A:AREV-O0-SR20", "B": "B:BREV-O0-S0", "C": "C:CREV-O0-S0", "D-2": "D:D2-O0-S0", "D-1": "D:D1-O0-S0",
        "stat80": "A:C80-O0-S0", "stat70": "D:CDC-O0-S0", "stat50": "C:C50-O0-S0"}
print(f"{'':<6}{'holdDD':>8}{'liveDD':>9}{'hold/y':>7}{'live/y':>8}  recovery")
for k, c in cols.items():
    sc = scores.loc[c.split(":")[1]]
    s = nav[c].loc["2020-01-01":]
    low = s.loc["2020-03-01":"2020-03-31"].idxmin()
    after = s.loc[low:]
    rec = after[after >= s.loc[:low].max()].index[0]
    print(f"{k:<6}{sc.holdout_mdd_d:>8.1%}{sc.live_mdd_d:>9.1%}{sc.holdout_ann:>7.1%}{sc.live_ann:>8.1%}"
          f"  {len(after.loc[:rec]) - 1} trading days ({rec.date()})")
