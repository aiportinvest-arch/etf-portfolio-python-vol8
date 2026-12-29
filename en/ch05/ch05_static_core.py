# ch05_static_core.py - rebuild the core comparison tables from the result files of the book's tests
# Reads: ETF_BOOK/results/design_sealed/design_all.csv (round 1, monthly, design span)
#        ETF_BOOK/results/v2/v2_static_daily.csv, v2_scores.csv (round 2, daily paths, three spans)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch05/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
pct = lambda x: f"{x * 100:.1f}"

# 1) Round 1: cores without overlay or satellite (design 2007-01~2014-12, 96 months, month-end drawdown)
d = pd.read_csv(RES / "design_sealed" / "design_all.csv")
core = d[(d.overlay == "O0") & (d.sat == "S0")].drop_duplicates("core")
order = ["C30", "C50", "C60", "C70", "C80", "C100", "CAW", "CPP", "CRP", "CMV", "CTDF"]
core = core.set_index("core").loc[[c for c in order if c in set(core.core)]]
print("[Round 1, design] core | annual return | volatility | CER | max drawdown (month-end) | turnover/yr | avg stock")
for c, r in core.iterrows():
    print(f"{c} | {pct(r.ann)} | {pct(r.vol)} | {r.cer * 100:.2f} | {pct(r.mdd)} | {r.turnover_ann:.2f} | {r.avg_eq:.0%}")
a, b = core.loc["C70"], core.loc["C100"]
print(f"C70->C100: return {(b.ann - a.ann) * 100:+.1f}pp, CER {a.cer * 100:.2f}->{b.cer * 100:.2f}, "
      f"drawdown multiple {b.mdd / a.mdd:.2f}x")

# 2) Round 2: static cores re-measured on daily paths (three spans)
s = pd.read_csv(RES / "v2" / "v2_static_daily.csv").drop_duplicates("static")
s["eq"] = s.static.str[1:].astype(int)
s = s.sort_values("eq")
print("\n[Round 2 static cores] return / daily drawdown / month-end drawdown")
for _, r in s.iterrows():
    cells = [f"{pct(r[p + '_ann'])} / {pct(r[p + '_mdd_d'])} / {pct(r[p + '_mdd_m'])}"
             for p in ("design", "holdout", "live")]
    print(f"{r.static} | " + " | ".join(cells))
c70, c100 = s.set_index("static").loc["C70"], s.set_index("static").loc["C100"]
for p, lab in (("design", "Design"), ("holdout", "Holdout"), ("live", "Live")):
    print(f"  {lab}: C70->C100 daily drawdown multiple {c100[p + '_mdd_d'] / c70[p + '_mdd_d']:.2f}x, "
          f"return {(c100[p + '_ann'] - c70[p + '_ann']) * 100:+.1f}pp")

# 3) Round-2 cores vs static cores with the same average stock share (CER, daily drawdown, three spans)
v = pd.read_csv(RES / "v2" / "v2_scores.csv")
rev = v[v.cand.isin(["AREV-O0-S0", "BREV-O0-S0", "CREV-O0-S0", "D1-O0-S0", "D2-O0-S0"])]
print("\n[Round-2 cores] mix | CER design/holdout/live | same-share static CER | daily dd | same-share static dd | full-span CER")
win = 0
for _, r in rev.iterrows():
    P = ("design", "holdout", "live")
    cer = "/".join(f"{r[p + '_cer'] * 100:.1f}" for p in P)
    scer = "/".join(f"{r[p + '_static_cer'] * 100:.1f}" for p in P)
    mdd = "/".join(f"{r[p + '_mdd_d'] * 100:.1f}" for p in P)
    smdd = "/".join(f"{r[p + '_static_mdd_d'] * 100:.1f}" for p in P)
    win += sum(r[p + "_cer"] > r[p + "_static_cer"] for p in P)
    print(f"{r.cand.split('-')[0]} | {cer} | {scer} | {mdd} | {smdd} | {r.full_cer * 100:.1f}")
print(f"Cells where CER beat the same-share static mix: {win} of 15")
for cand in ("C80-O0-S0", "C70-O0-S0", "C50-O0-S0"):
    print(f"Reference {cand} full-span CER {v[v.cand == cand].full_cer.iloc[0] * 100:.1f}%")
