"""Chapter 19: calendar-year returns and two large falls for plan A, the same core without the satellite, and static 80% stocks.
Reads the stored daily values of test round 2 (v2_navs). Usage: ETF_BOOK=<book test folder> python ch19_years.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch19/out/.")
    sys.exit(2)
navs = pd.read_parquet(Path(os.environ["ETF_BOOK"]) / "results" / "v2" / "v2_navs.parquet")
COLS = {"A:AREV-O0-SR20": "Plan A", "A:AREV-O0-S0": "Core only", "A:C80-O0-S0": "Static 80%"}
nv = navs[list(COLS)].dropna()

# 1) calendar-year returns (2026 through the end of October)
ye = nv.resample("YE").last()
first = nv.iloc[[0]].copy(); first.index = [nv.index[0] - pd.Timedelta(days=1)]
first.iloc[0] = 1.0                                    # values start at 1
yr = pd.concat([first, ye]).pct_change().dropna()
yr.index = yr.index.year
print("Calendar-year return (%)")
print("year  " + "  ".join(f"{v:>10}" for v in COLS.values()))
for y, r in yr.iterrows():
    print(f"{y}  " + "  ".join(f"{r[c] * 100:10.1f}" for c in COLS))
for name, (a, b) in {"design": (2007, 2014), "holdout": (2015, 2019), "live": (2020, 2026)}.items():
    s = yr.loc[a:b, "A:AREV-O0-SR20"]
    print(f"Plan A worst year, {name} span: {s.idxmin()} {s.min() * 100:+.1f}%")


# 2) depth of a peak-to-trough span and trading days from the trough back to the prior peak
def episode(x, peak_day, trough_day):
    pk = x.loc[:peak_day].max()
    depth = x.loc[trough_day] / pk - 1
    after = x.loc[trough_day:]
    back = after[after >= pk]
    days = len(after.loc[:back.index[0]]) - 1 if len(back) else None
    return depth, days


print("\nFall from the prior peak, and trading days to recover")
for a, b in (("2020-02-19", "2020-03-23"), ("2026-06-22", "2026-10-26")):
    cells = []
    for c, n in COLS.items():
        d, k = episode(nv[c], a, b)
        cells.append(f"{n} {d * 100:6.1f}% / {'not recovered' if k is None else str(k) + ' days'}")
    print(f"{a} → {b}: " + " | ".join(cells))

# 3) dates of the live-span daily maximum drawdown (peak taken inside the span)
for c, n in COLS.items():
    x = nv[c].loc["2020-01-01":]
    dd = x / x.cummax() - 1
    t = dd.idxmin()
    print(f"{n}: live-span max drawdown {dd.min() * 100:.1f}% (peak {x.loc[:t].idxmax().date()}, trough {t.date()})")
