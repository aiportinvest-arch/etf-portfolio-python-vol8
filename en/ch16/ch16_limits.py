"""Chapter 16: measure again the three limits whose size can be read from the result files.

(1) daily vs. month-end drawdown (results/v2/v2_static_daily.csv)
(2) how closely the stand-in series match the real Korean ETFs (work/overlap_check.json)
(3) first-test sensitivity when the Korean equity dividend add-back goes from 4.87% to 1.8%
    (results/design_sealed vs. design_sens_div0.018)
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set (book test folder). Without it, read the output files in ch16/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

print("== (1) Static mixes: daily vs. month-end max drawdown (%)")
st = pd.read_csv(BOOK / "results" / "v2" / "v2_static_daily.csv", encoding="utf-8-sig").set_index("static")
st = st.loc[["C50", "C60", "C70", "C75", "C80", "C100"]]
print(f"{'mix':<6}" + "".join(f"{w + ' D':>10}{w + ' M':>10}" for w in ("design", "holdout", "live")))
for k, r in st.iterrows():
    print(f"{k:<6}" + "".join(f"{r[w + '_mdd_d'] * 100:>10.1f}{r[w + '_mdd_m'] * 100:>10.1f}" for w in ("design", "holdout", "live")))
gap = (st["live_mdd_m"] - st["live_mdd_d"]) * 100
print(f"Live window: daily is deeper by {gap.min():.1f} to {gap.max():.1f} points")

print("\n== (2) Stand-in vs. real Korean ETF (monthly return correlation, annual tracking error)")
ov = json.loads((BOOK / "work" / "overlap_check.json").read_text(encoding="utf-8"))
print(f"Korean equity dividend add-back: {ov['div_adj_month']:.5f} a month, {ov['div_adj_ann']:.2%} a year (fitted on {ov['div_overlap_months']} overlapping months)")
for key, v in ov.items():
    if key.endswith(tuple("0123456789")) and isinstance(v, dict):
        print(f"{key:<18} corr {v['corr']:.2f}  tracking error {v['te_ann']:.1%}  mean gap {v['mean_diff_ann']:+.1%}"
              f"  {v['months']} months (from {v['from']})")

print("\n== (3) Dividend add-back sensitivity (first test, design window, 111 combinations)")
cols = ["profile", "core", "overlay", "sat", "ann", "cer", "rank_cer"]
base = pd.read_csv(BOOK / "results" / "design_sealed" / "design_all.csv", encoding="utf-8-sig")[cols]
sens = pd.read_csv(BOOK / "results" / "design_sens_div0.018" / "design_all.csv", encoding="utf-8-sig")[cols]
m = base.merge(sens, on=["profile", "core", "overlay", "sat"], suffixes=("", "_18"))
m["name"] = m.core + "-" + m.overlay + "-" + m.sat
m["d_ann"] = (m.ann_18 - m.ann) * 100
for prof, g in m.groupby("profile"):
    top = g.sort_values("rank_cer").iloc[0]["name"]
    top18 = g.sort_values("rank_cer_18").iloc[0]["name"]
    print(f"{prof}: top at 4.87% {top:<12} at 1.8% {top18:<12} {'same' if top == top18 else 'differs'}  "
          f"annual return change {g.d_ann.min():+.2f} to {g.d_ann.max():+.2f} pts")
print(f"All combinations: mean change {m.d_ann.mean():+.2f} pts, range {m.d_ann.min():+.2f} to {m.d_ann.max():+.2f} pts")
