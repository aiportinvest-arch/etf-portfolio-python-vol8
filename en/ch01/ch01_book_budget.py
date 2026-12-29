"""Chapter 1, hands-on 3: reread the budget verdicts and the month-end illusion from the test result files.
Reads results/v2/v2_scores.csv, v2_static_daily.csv, v2_navs.parquet, results/v2_fee2/v2_scores.csv"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (the book's test folder) is not set. Without it, read the saved output in ch01/out/.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results"
sc = pd.read_csv(R / "v2" / "v2_scores.csv")
fee = pd.read_csv(R / "v2_fee2" / "v2_scores.csv")
PICK = {"A": "AREV-O0-SR20", "B": "BREV-O0-S0", "C": "CREV-O0-S0", "D": "D2-O0-S0"}
WIN = {"design": "design", "holdout": "holdout", "live": "live"}

print("Plan and code    Budget  Daily MDD: design holdout live   Annual return: holdout live (with fund costs: holdout/live)")
for p, cand in PICK.items():
    r = sc[(sc.profile == p) & (sc.cand == cand)].iloc[0]
    f = fee[(fee.profile == p) & (fee.cand == cand)].iloc[0]
    over = [f"{WIN[w]} over by {(r.budget - r[w + '_mdd_d']) * 100:.1f} pt" for w in WIN if r[w + "_mdd_d"] < r.budget]
    print(f"{p}  {cand:<13} {r.budget:5.0%} {r.design_mdd_d:9.1%} {r.holdout_mdd_d:9.1%} {r.live_mdd_d:10.1%}"
          f" {r.holdout_ann:10.2%} {r.live_ann:11.2%}  ({f.holdout_ann:.2%}/{f.live_ann:.2%})")
    print("   verdict:", ", ".join(over) if over else "within budget in all three periods", "| c1 =", r.c1, "pass =", r["pass"])

st = pd.read_csv(R / "v2" / "v2_static_daily.csv").set_index("static")
print("\nFixed mixes: daily max drawdown / month-end max drawdown (gap)")
for s in ("C50", "C60", "C70", "C75", "C80", "C100"):
    row = st.loc[s]
    cells = [f"{WIN[w]} {row[w + '_mdd_d']:.1%}/{row[w + '_mdd_m']:.1%} ({(row[w + '_mdd_m'] - row[w + '_mdd_d']) * 100:.1f} pt)" for w in WIN]
    print(f"  {s:<5}", "  ".join(cells))

# Daily path of the fixed 80% stock mix in the live period: when was the bottom, and after how many trading days?
nav = pd.read_parquet(R / "v2" / "v2_navs.parquet")["A:C80-O0-S0"]
s = nav.loc["2020-01-01":"2026-10-31"]
base = nav.loc[:"2019-12-31"].iloc[-1]
x = pd.concat([pd.Series([base], index=[s.index[0] - pd.Timedelta(days=1)]), s])
dd = x / x.cummax() - 1
t = dd.idxmin()
pk = x.loc[:t].idxmax()
n_days = len(x.loc[pk:t]) - 1
m = x.resample("ME").last()
mdd_m = (m / m.cummax() - 1).min()
print(f"\n80% stocks, live: daily max drawdown {dd.min():.1%} (peak {pk.date()} -> low {t.date()}, {n_days} trading days), month-end {mdd_m:.1%}")
print(f"  annual return over the same period {st.loc['C80', 'live_ann']:.1%}")
print("  month-end value of the month with the low (2020-03) versus the daily peak", f"{(m.loc[t.strftime('%Y-%m')].iloc[0] / x.loc[:t].max() - 1):.1%}")
print(f"  Plan D holdout annual return: trading costs only {sc[sc.cand == 'D2-O0-S0'].holdout_ann.iloc[0]:.4%}, with fund costs {fee[fee.cand == 'D2-O0-S0'].holdout_ann.iloc[0]:.4%}")

# Every live-period drawdown spell that went deeper than the budget (peak -> low; to the end if not recovered)
print("\nLive-period drawdown spells that broke the budget on daily values")
allnav = pd.read_parquet(R / "v2" / "v2_navs.parquet")
for p, cand in PICK.items():
    bud = sc[(sc.profile == p) & (sc.cand == cand)].budget.iloc[0]
    y = allnav[f"{p}:{cand}"].loc["2020-01-01":"2026-10-31"]
    d = y / y.cummax() - 1
    seg = (d < 0).astype(int).diff().fillna(0).ne(0).cumsum()   # number each underwater spell
    hits = [(g.idxmin(), g.min()) for _, g in d[d < 0].groupby(seg[d < 0]) if g.min() < bud]
    print(f"  {p} budget {bud:.0%}:", "; ".join(f"low {t.date()} {v:.1%}" for t, v in hits) or "none")
