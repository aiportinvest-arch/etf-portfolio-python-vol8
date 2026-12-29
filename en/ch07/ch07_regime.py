"""Chapter 7: rebuild the on/off test and the top-two pick of the regime satellite and compare with the test engine (engine_v2.py).
Environment variable ETF_BOOK = book test folder (has sim/, work/, data/). Nothing is written into that folder."""
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch07/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(BOOK / "sim"))
import numpy as np
import pandas as pd
import engine_v2 as E          # test engine (read only): used to check the decisions

r = pd.read_parquet(BOOK / "work" / "daily_v2.parquet").fillna(0.0)          # daily KRW returns by asset
spy = pd.read_parquet(BOOK / "data" / "us" / "adjclose.parquet")["SPY"].reindex(r.index).ffill()   # USD adjusted close
me = pd.DatetimeIndex(r.groupby(r.index.to_period("M")).apply(lambda x: x.index[-1]).values)      # last trading day of month
mret = (1 + r).groupby(r.index.to_period("M")).prod() - 1
mret.index = me
POOL = ("NQ", "SOX", "TECH", "GROW", "KR_EQ")      # the five growth baskets


def regime_on(t):
    s = spy.loc[:t]
    if len(s) < 260:
        return False
    above = s.iloc[-1] > s.iloc[-200:].mean()                       # (1) above the 200-day average
    su = s.resample("ME").last().pct_change().dropna()
    mom = (1 + su.iloc[-12:-1]).prod() - 1                           # (2) USD 12-1 return > 0
    vol = s.pct_change().iloc[-60:].std() * np.sqrt(252)            # (3) 60-day volatility < 25%
    return bool(above and mom > 0 and vol < 0.25), above, mom > 0, vol < 0.25


def pick2(t):
    m = mret.loc[:t, list(POOL)]
    score = {a: ((1 + m[a].iloc[-12:-1]).prod() - 1 + (1 + m[a].iloc[-6:-1]).prod() - 1) / 2 for a in POOL}
    return tuple(sorted(sorted(score, key=score.get, reverse=True)[:2])), score


D = E.DataV2()
months = [t for t in me if pd.Timestamp("2007-01") <= t.to_period("M").to_timestamp() <= pd.Timestamp("2026-10")]
decide = [me[list(me).index(months[0]) - 1]] + months[:-1]          # each month is decided at the prior month-end close
rows, names, diff = [], None, 0
for d, t in zip(decide, months):
    on, c1, c2, c3 = regime_on(d)
    if names is None or d.month % 3 == 0:
        names, _ = pick2(d)
    diff += on != E.regime_on(D, d)
    rows.append((t, on, c1, c2, c3, names))
df = pd.DataFrame(rows, columns=["t", "on", "ma200", "mom", "vol", "names"]).set_index("t")
print(f"Months judged: {len(df)}; months where the on/off call differs from the test engine: {diff}")
for wn, (a, b) in {"Design 2007-2014": ("2007", "2014"), "Holdout 2015-2019": ("2015", "2019"),
                   "Live 2020-2026.10": ("2020", "2026"), "All": ("2007", "2026")}.items():
    x = df.loc[a:b]
    print(f"{wn:<18} months on {x.on.sum():3d}/{len(x):3d} ({x.on.mean():.0%})")
print("\nWhy months were off (months failing each condition, overlaps included)")
off = df[~df.on]
print(f"  below 200-day average {(~off.ma200).sum()}, 12-1 return negative {(~off.mom).sum()}, 60-day volatility 25% or more {(~off.vol).sum()}")
spells = (df.on != df.on.shift()).cumsum()
runs = df.groupby(spells).on.agg(["first", "size"])
print(f"On spells: {int(runs['first'].sum())} (average {runs[runs['first']]['size'].mean():.1f} months), "
      f"off spells: {int((~runs['first']).sum())} (average {runs[~runs['first']]['size'].mean():.1f} months)")
print("\nThe two slots picked each quarter (months on only)")
for k, v in Counter(df[df.on].names).most_common():
    print(f"  {'+'.join(k):<12} {v} months")
print("\nLast six months")
for t, x in df.tail(6).iterrows():
    print(f"  {t.date()} on={x.on!s:<5} conditions(200d,12-1,vol)={x.ma200!s:<5}{x.mom!s:<6}{x.vol!s:<6} satellite={'+'.join(x.names)}")
last = me[-1]
on, *_ = regime_on(last)
nm, sc = pick2(last)
print(f"\nAt the {last.date()} close: on={on}, scores " + ", ".join(f"{a} {v:+.1%}" for a, v in sorted(sc.items(), key=lambda kv: -kv[1])))
print("Two slots for the next quarter:", "+".join(nm))
