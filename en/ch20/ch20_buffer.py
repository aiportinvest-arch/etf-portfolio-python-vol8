"""Chapter 20: a cash buffer - how far does 20% in short rates cut the March 2020 fall?
Blends plan B's daily value (v5_navs) with the test's daily short-rate return (CASH). Buy and hold, no rebalancing.
Usage: ETF_BOOK=<book test folder> python ch20_buffer.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch20/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v5" / "v5_navs_primary.parquet")["B:BREV-O0-S0"].dropna()
cash = pd.read_parquet(BOOK / "work" / "daily_v5_ko.parquet")["CASH"]

a, b = "2020-01-01", "2020-12-31"
x = nav.loc[a:b] / nav.loc[:a].iloc[-1]                     # last day of 2019 = 1
c = (1 + cash.loc[a:b]).cumprod()
c = c.reindex(x.index).ffill()


def mdd(s):
    dd = s / s.cummax() - 1
    t = dd.idxmin()
    return dd.min(), s.loc[:t].idxmax().date(), t.date()


print("2020: split at the end of 2019, then left alone")
for share in (1.0, 0.9, 0.8, 0.7):
    blend = share * x + (1 - share) * c
    d, pk, tr = mdd(blend)
    print(f"  plan B {share * 100:3.0f}% + short rate {100 - share * 100:3.0f}%: max drawdown {d * 100:6.2f}% ({pk} → {tr})")
d0, _, _ = mdd(x)
print(f"Plain multiplication 0.8 × {d0 * 100:.1f}% = {0.8 * d0 * 100:.2f}%")
print(f"Short-rate cumulative return in 2020: {(c.iloc[-1] - 1) * 100:.2f}%")
print("Against plan B's −18% budget, the 80% blend is", "inside" if mdd(0.8 * x + 0.2 * c)[0] > -0.18 else "outside")

# same method for the fall at the end of the live span (2026): split at the end of 2025
a2, b2 = "2026-01-01", "2026-10-31"
x2 = nav.loc[a2:b2] / nav.loc[:a2].iloc[-1]
c2 = (1 + cash.loc[a2:b2]).cumprod().reindex(x2.index).ffill()
print("\nJanuary to October 2026: split at the end of 2025, then left alone")
for share in (1.0, 0.8):
    d, pk, tr = mdd(share * x2 + (1 - share) * c2)
    print(f"  plan B {share * 100:3.0f}% + short rate {100 - share * 100:3.0f}%: max drawdown {d * 100:6.2f}% ({pk} → {tr})")
