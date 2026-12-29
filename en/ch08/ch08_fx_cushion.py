"""Chapter 8: measure US equity (SPY) drawdowns in dollars and in won and see how much the exchange rate cushioned each crisis.
Environment variable ETF_BOOK = book test folder (reads data/us/adjclose.parquet, data/fx/close.parquet). US prices are public data."""
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch08/out/.")
    sys.exit(2)
import pandas as pd

DATA = Path(os.environ["ETF_BOOK"]) / "data"
spy = pd.read_parquet(DATA / "us" / "adjclose.parquet")["SPY"]
fx = pd.read_parquet(DATA / "fx" / "close.parquet")["KRW=X"]          # KRW per USD
df = pd.concat({"usd": spy, "fx": fx}, axis=1).dropna()
df["krw"] = df.usd * df.fx
print(f"Data {df.index[0].date()} ~ {df.index[-1].date()}, {len(df)} days (days with both series)")


def worst(s):
    dd = s / s.cummax() - 1
    t = dd.idxmin()
    return dd.min(), s.loc[:t].idxmax(), t


CRISES = {"2008": ("2007-10-01", "2009-06-30"), "2020": ("2020-01-01", "2020-06-30"), "2022": ("2022-01-01", "2022-12-31")}
print("\ncrisis  USD drawdown (peak→trough)        KRW drawdown (peak→trough)        cushion  KRW/USD meanwhile")
for name, (a, b) in CRISES.items():
    x = df.loc[a:b]
    du, pu, tu = worst(x.usd)
    dk, pk, tk = worst(x.krw)
    f0, f1 = x.fx.loc[pu], x.fx.loc[tu]
    print(f"{name}  {du:+.1%} ({pu.date()}→{tu.date()})   {dk:+.1%} ({pk.date()}→{tk.date()})"
          f"   {(dk - du) * 100:4.1f}%p  {f0:,.0f}→{f1:,.0f} ({f1 / f0 - 1:+.0%})")

# for every large dollar fall (-15% or worse) over the whole period, the won fall on the same dates
dd_u = df.usd / df.usd.cummax() - 1
eps, i = [], 0
while i < len(df):
    if dd_u.iloc[i] < -0.15:
        j = i
        while j < len(df) and dd_u.iloc[j] < 0:
            j += 1
        start = df.usd.iloc[:i].idxmax()
        end = dd_u.iloc[i:j].idxmin()
        eps.append((start, end))
        i = j
    else:
        i += 1
print("\nEach USD fall beyond -15% (won computed on the same peak and trough dates)")
for s, e in eps:
    u = df.usd.loc[e] / df.usd.loc[s] - 1
    k = df.krw.loc[e] / df.krw.loc[s] - 1
    print(f"  {s.date()}→{e.date()}  USD {u:+.1%}  KRW {k:+.1%}  KRW/USD {df.fx.loc[e] / df.fx.loc[s] - 1:+.0%}")
print("\nYearly correlation (SPY return in USD vs change in KRW/USD):",
      round(df.usd.resample("YE").last().pct_change().corr(df.fx.resample("YE").last().pct_change()), 2))
