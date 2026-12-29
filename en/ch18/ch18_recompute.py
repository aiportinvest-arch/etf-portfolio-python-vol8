"""Chapter 18: recompute annual return, CER, max drawdown and volatility from the stored daily values (v5_navs)
and compare with the score table. CER = (mean - 1.5 x variance) x 12 of monthly returns (risk aversion 3).
Usage: ETF_BOOK=<book test folder> python ch18_recompute.py
"""
import os, sys
from pathlib import Path
import numpy as np
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set (book test folder). Without it, read the output files in ch18/out/.")
    sys.exit(2)
V5 = Path(os.environ["ETF_BOOK"]) / "results" / "v5"
navs = pd.read_parquet(V5 / "v5_navs_primary.parquet")
sc = pd.read_csv(V5 / "v5_scores_primary.csv", encoding="utf-8-sig")
WIN = {"design": ("2007-01-01", "2014-12-31"), "holdout": ("2015-01-01", "2019-12-31"),
       "live": ("2020-01-01", "2026-10-31")}


def metrics(nav, a, b):
    s = nav.loc[a:b]
    prev = nav.loc[:a].iloc[:-1]
    base = prev.iloc[-1] if len(prev) else s.iloc[0]           # start from the value on the day before the window
    x = pd.concat([pd.Series([base], index=[s.index[0] - pd.Timedelta(days=1)]), s])
    dr = x.pct_change().dropna()
    m = x.resample("ME").last()
    mr = m.pct_change().dropna()
    mr.iloc[0] = m.iloc[1] / base - 1
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    return {"ann": (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1,
            "cer": (mr.mean() - 1.5 * mr.var()) * 12,
            "mdd_d": (x / x.cummax() - 1).min(),
            "mdd_m": (m / m.cummax() - 1).min(),
            "vol": dr.std() * np.sqrt(252)}


worst = 0.0
print("candidate            window      ann    CER  dayMDD  mthMDD     vol  (recomputed)")
for col in navs.columns:
    cand = col.split(":")[1]
    r = sc[sc.cand == cand].iloc[0]
    nav = navs[col].dropna()
    for w, (a, b) in WIN.items():
        m = metrics(nav, a, b)
        for k, v in m.items():
            worst = max(worst, abs(v - r[f"{w}_{k}"]))
        print(f"{col:<20} {w:<8}{m['ann'] * 100:7.2f} {m['cer'] * 100:6.2f} {m['mdd_d'] * 100:7.1f} "
              f"{m['mdd_m'] * 100:7.1f} {m['vol'] * 100:6.2f}")
print(f"Largest absolute gap to the score table: {worst:.1e}")

# daily vs. month-end drawdown on the same values
nav = navs["B:BREV-O0-S0"].dropna()
m = metrics(nav, *WIN["live"])
print(f"Plan B live: daily max drawdown {m['mdd_d'] * 100:.1f}%, month-end {m['mdd_m'] * 100:.1f}%")
x = nav.loc["2020-01-01":"2020-12-31"]
dd = x / x.cummax() - 1
print(f"Plan B 2020 low: {dd.idxmin().date()} {dd.min() * 100:.1f}% (peak {x.loc[:dd.idxmin()].idxmax().date()})")
