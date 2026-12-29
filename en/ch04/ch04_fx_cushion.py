# ch04_fx_cushion.py - re-measure SPY drawdowns by crisis in USD and in KRW (check against Figure 4-6)
# Reads: ETF_BOOK/data/us/adjclose.parquet (SPY adjusted close), ETF_BOOK/data/fx/close.parquet (KRW=X, KRW per USD)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch04/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

spy = pd.read_parquet(BOOK / "data" / "us" / "adjclose.parquet")["SPY"].dropna()
fx = pd.read_parquet(BOOK / "data" / "fx" / "close.parquet")["KRW=X"].dropna()
fx = fx.reindex(spy.index).ffill()          # align to US trading days; fill gaps with the previous rate
krw = spy * fx                              # value of SPY bought in KRW

CRISES = [("2008 financial crisis", "2007-10-01", "2009-12-31"),
          ("2020 COVID crash", "2020-01-01", "2020-12-31"),
          ("2022 rate hikes", "2022-01-01", "2022-12-31")]
BOOK_VALUES = {"2008 financial crisis": (-55.2, -27.9), "2020 COVID crash": (-33.7, -30.2),
               "2022 rate hikes": (-24.5, -17.6)}


def worst_drawdown(x):
    """Maximum drawdown inside the span, with its peak and trough dates"""
    dd = x / x.cummax() - 1
    trough = dd.idxmin()
    peak = x.loc[:trough].idxmax()
    return dd.min(), peak, trough


print("Crisis | USD drawdown | KRW drawdown | cushion | book (USD/KRW) | match")
rows = []
for name, a, b in CRISES:
    d_usd, p_usd, t_usd = worst_drawdown(spy[a:b])
    d_krw, p_krw, t_krw = worst_drawdown(krw[a:b])
    cushion = (d_krw - d_usd) * 100
    bu, bk = BOOK_VALUES[name]
    ok = round(d_usd * 100, 1) == bu and round(d_krw * 100, 1) == bk
    print(f"{name} | {d_usd:+.1%} | {d_krw:+.1%} | {cushion:.1f}pp | {bu}/{bk} | {'same' if ok else 'differs'}")
    rows.append((name, p_usd, t_usd, p_krw, t_krw))

print()
print("Peak and trough dates and the USD/KRW move between them (USD drawdown span)")
for name, p_usd, t_usd, p_krw, t_krw in rows:
    f0, f1 = fx.loc[p_usd], fx.loc[t_usd]
    print(f"{name}: USD peak {p_usd.date()} -> trough {t_usd.date()}, "
          f"USD/KRW {f0:,.0f} -> {f1:,.0f} ({f1 / f0 - 1:+.1%})")
    print(f"{'':>4}KRW peak {p_krw.date()} -> trough {t_krw.date()}")

print()
print("Won weakness needed if peak and trough fell on the same days = (1+KRW dd)/(1+USD dd)-1")
for name, a, b in CRISES:
    d_usd = worst_drawdown(spy[a:b])[0]
    d_krw = worst_drawdown(krw[a:b])[0]
    print(f"{name}: {(1 + d_krw) / (1 + d_usd) - 1:+.1%}")
