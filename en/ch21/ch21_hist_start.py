"""Chapter 21: sequence-of-returns risk in the historical paths of 96 start months (2007-01 to 2014-12).
Input: ETF_BOOK/results/v2/withdraw_v2_hist.csv (one row per start month, real values, start 100)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch21/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
h = pd.read_csv(BOOK / "results" / "v2" / "withdraw_v2_hist.csv")
h = h[h["set"] == "main"].copy()
h["year"] = h["start"].str[:4]
NAME = {"CREV": "All-weather", "C50": "Stocks 50%"}
RULE = {"W": "Fixed real", "GR": "Guardrail", "BKG": "Bucket guard."}

print("1) By rule (96 start months, real, start 100): ruined, lowest, median end, worst end, leanest year")
g = h.groupby(["alloc", "rate", "rule"]).agg(n=("start", "count"), ruined=("ruined", "sum"),
                                             min_worst=("min_real_w", "min"), end_med=("end_real_w", "median"),
                                             end_worst=("end_real_w", "min"), miny_worst=("min_y", "min"))
for (a, r, u), row in g.iterrows():
    print(f"  {NAME[a]:11s} {r:.0%} {RULE[u]:13s} n {row.n:2.0f} ruin {row.ruined:.0f} low {row.min_worst:5.1f}"
          f" end med {row.end_med:4.0f} worst {row.end_worst:4.0f} lean {row.miny_worst:4.2f}")

x = h[(h.rate == 0.04) & (h.rule == "W")]
print("\n2) 4% fixed real: two start months")
for a in ("C50", "CREV"):
    y = x[x.alloc == a].set_index("start")
    for s in ("2007-11", "2009-03"):
        r = y.loc[s]
        print(f"  {NAME[a]:11s} start {s}: {r.years:4.1f} years, real low {r.min_real_w:5.1f}, real end {r.end_real_w:5.0f}")

print("\n3) 4% fixed real: median by start year (low / end)")
t = x.groupby(["year", "alloc"]).agg(mn=("min_real_w", "median"), end=("end_real_w", "median")).unstack()
for yr, r in t.iterrows():
    print(f"  {yr}: stocks 50% {r[('mn', 'C50')]:5.1f} / {r[('end', 'C50')]:4.0f}   all-weather {r[('mn', 'CREV')]:5.1f} / {r[('end', 'CREV')]:4.0f}")

print("\n4) 4% fixed real: the five start months with the lowest real assets")
for a in ("C50", "CREV"):
    w = x[x.alloc == a].nsmallest(5, "min_real_w")
    print(f"  {NAME[a]:11s} " + ", ".join(f"{s}({m:.1f})" for s, m in zip(w.start, w.min_real_w)))
under90 = x.groupby("alloc").apply(lambda d: (d.min_real_w < 90).sum(), include_groups=False)
print(f"\n5) Start months that fell below 90 real: stocks 50% {under90['C50']}, all-weather {under90['CREV']} (of 96)")
