"""Chapter 10: recompute the book engine's regime call (regime_on) and satellite pick (pick2).

Reads (under the book's test folder): work/daily_v2.parquet (daily KRW returns), data/us/adjclose.parquet (SPY USD close)
The rules are copied from lines 37-47 of the test engine sim/engine_v2.py. Needs the environment variable ETF_BOOK.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch10/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
r = pd.read_parquet(BOOK / "work/daily_v2.parquet").fillna(0.0)
spy = pd.read_parquet(BOOK / "data/us/adjclose.parquet")["SPY"].reindex(r.index).ffill()
me = pd.DatetimeIndex(r.groupby(r.index.to_period("M")).apply(lambda x: x.index[-1]).values)
mret = (1 + r).groupby(r.index.to_period("M")).prod() - 1
mret.index = me
SAT_POOL = ("NQ", "SOX", "TECH", "GROW", "KR_EQ")


def regime(t):
    """On = SPY (USD) above its 200-day average + 12-1 month return > 0 + 60-day volatility < 25%."""
    s = spy.loc[:t]
    if len(s) < 260:
        return False, np.nan, np.nan, np.nan
    su = s.resample("ME").last().pct_change().dropna()
    mom = (1 + su.iloc[-12:-1]).prod() - 1
    vol = s.pct_change().iloc[-60:].std() * np.sqrt(252)
    gap = s.iloc[-1] / s.iloc[-200:].mean() - 1
    return bool(gap > 0 and mom > 0 and vol < 0.25), gap, mom, vol


def scores(t):
    """(12-1 return + 6-1 return) / 2 for the five growth names, in KRW."""
    m = mret.loc[:t, list(SAT_POOL)]
    return {a: (((1 + m[a].iloc[-12:-1]).prod() - 1) + ((1 + m[a].iloc[-6:-1]).prod() - 1)) / 2
            for a in SAT_POOL}


print("== Regime call on decision days (month-end). The call sets next month's holdings")
print(f"{'date':<12}{'vs 200d':>10}{'12-1 ret':>10}{'60d vol':>11}  call")
for a, b in [("2020-01-01", "2020-07-31"), ("2026-03-01", "2026-09-30")]:
    for t in me[(me >= a) & (me <= b)]:
        on, gap, mom, vol = regime(t)
        print(f"{t.date()!s:<12}{gap:>10.1%}{mom:>10.1%}{vol:>11.1%}  {'on' if on else 'off'}")
    print("-" * 52)

t = me[me <= "2026-09-30"][-1]
sc = scores(t)
print(f"\n== {t.date()} growth basket scores (a quarter-end, so satellite names are picked again)")
for a, v in sorted(sc.items(), key=lambda kv: -kv[1]):
    print(f"{a:<6} {v:+.1%}")
top2 = sorted(sorted(sc, key=sc.get, reverse=True)[:2])
print("Top 2:", top2, "-> held in Korea as K200TR (KR_EQ), TIGERSEMI (SOX)")

print("\n== Months with the regime on, holding months 2007-01 to 2026-10")
dec = me[(me >= "2006-12-01") & (me <= "2026-09-30")]
hold = (dec.to_period("M") + 1)                     # the month after the decision day is the holding month
flags = pd.Series([regime(t)[0] for t in dec], index=hold)
print(f"on {flags.sum()} of {len(flags)} months ({flags.mean():.0%})")
switch = int((flags != flags.shift()).iloc[1:].sum())
print(f"on<->off switches: {switch} ({switch / (len(flags) / 12):.1f} a year on average)")
for y0, y1 in [(2007, 2014), (2015, 2019), (2020, 2026)]:
    f = flags[(flags.index.year >= y0) & (flags.index.year <= y1)]
    print(f"  {y0}-{y1}: on {f.sum()} of {len(f)} months ({f.mean():.0%})")
