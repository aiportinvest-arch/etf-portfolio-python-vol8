# ch06_overlay_receipt.py - recompute each overlay's premium (return given up) and cover (daily drawdown cut) from result files
# Reads: ETF_BOOK/results/design_sealed/design_all.csv (round 1), results/v2/v2_scores.csv, v2_navs.parquet (round 2)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch06/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
NAME = {"O0": "None", "OV": "Vol target", "OT": "Trend", "OD": "Drawdown steps (r1)", "OG": "Drawdown steps (r2)", "OR2": "Dual signal"}

# 1) Round 1, design span, 80% stock core (month-end basis)
d = pd.read_csv(RES / "design_sealed" / "design_all.csv")
c80 = d[(d.core == "C80") & (d.sat == "S0")].drop_duplicates("overlay").set_index("overlay")
base = c80.loc["O0"]
print("[Round 1, design] overlay | return | CER | max drawdown | turnover/yr | premium | cover")
print(f"None | {base.ann:.1%} | {base.cer:.2%} | {base.mdd:.1%} | {base.turnover_ann:.2f} | - | -")
for o, r in c80.drop(index="O0").iterrows():
    print(f"{NAME[o]} | {r.ann:.1%} | {r.cer:.2%} | {r.mdd:.1%} | {r.turnover_ann:.2f} | "
          f"{(base.ann - r.ann) * 100:+.1f}%p | {(base.mdd - r.mdd) / base.mdd:.0%}")
print("Mean CER by overlay (111 mixes):", ", ".join(f"{NAME[k]} {v:.2%}" for k, v in d.groupby("overlay").cer.mean().items()))

# 2) Round 2, daily paths, three spans: against 'no overlay' with the same core and satellite
va = pd.read_csv(RES / "v2" / "v2_scores.csv")          # some candidates appear under two profiles
parts = va.cand.str.split("-", expand=True); va["core"], va["ov"], va["sat"] = parts[0], parts[1], parts[2]
v = va.drop_duplicates("cand")
P = (("design", "Design"), ("holdout", "Holdout"), ("live", "Live"))
for core in ("C80", "BREV"):
    b = v[(v.core == core) & (v.ov == "O0") & (v.sat == "S0")].iloc[0]
    print(f"\n[Round 2 {core}] overlay | " + " | ".join(f"{lab} premium·cover" for _, lab in P) + " | turnover")
    for _, r in v[(v.core == core) & (v.sat == "S0") & (v.ov != "O0")].iterrows():
        cells = []
        for p, _ in P:
            prem = (b[p + "_ann"] - r[p + "_ann"]) * 100
            cover = max(0.0, (b[p + "_mdd_d"] - r[p + "_mdd_d"]) / b[p + "_mdd_d"])
            cells.append(f"{prem:+.1f}%p·{cover:.0%}")
        print(f"{NAME[r.ov]} | " + " | ".join(cells) + f" | {r.turnover_ann:.2f}")

# 3) How many rows have the same live daily max drawdown as 'no overlay'
same, diff = 0, []
for _, r in va[va.ov != "O0"].iterrows():
    b = va[(va.profile == r.profile) & (va.core == r.core) & (va.sat == r.sat) & (va.ov == "O0")]
    if b.empty: continue
    gap = (r.live_mdd_d - b.live_mdd_d.iloc[0]) * 100
    if abs(gap) < 0.05: same += 1
    else: diff.append(f"{r.profile}:{r.cand} {gap:+.1f}%p")
print(f"\nOverlay rows in the result file: {same + len(diff)}; live daily max drawdown equal to no overlay: {same}")
print("Different:", "; ".join(diff))

# 4) The 2020-02-19~03-23 crash alone (daily value paths)
nav = pd.read_parquet(RES / "v2" / "v2_navs.parquet")
seg = nav.loc["2020-02-19":"2020-03-23"]
print("\nDrawdown over 2020-02-19~03-23 (lowest vs first day of the span)")
for col in ("A:C80-O0-S0", "A:C80-OV-S0", "B:C80-OT-S0", "A:C80-OG-S0", "B:BREV-O0-S0", "B:BREV-OR2-S0",
            "A:C100-O0-S0", "A:C100-OV-S0", "C:C50-O0-S0", "C:C50-OV-S0"):
    s = seg[col]
    print(f"  {col}: {s.min() / s.iloc[0] - 1:+.1%}, low on {s.idxmin().date()}")

# 5) Round-1 holdout and live score sheets (month-end): against the static mix with the same average stock share
for f, lab in (("holdout/holdout.csv", "Holdout 2015~2019"), ("live/live.csv", "Live 2020~2026.10")):
    t = pd.read_csv(RES / f, encoding="utf-8-sig").drop_duplicates("cand")
    print(f"\n[Round 1 {lab}] candidate | return | CER | max drawdown | static (return/dd) | premium | cover")
    for _, r in t.iterrows():
        print(f"{r.cand} | {r.ann:.1%} | {r.cer:.2%} | {r.mdd:.1%} | {r.static} {r.s_ann:.1%}/{r.s_mdd:.1%} | "
              f"{(r.s_ann - r.ann) * 100:+.1f}%p | {r.mdd_cut:+.0%}")

# 6) Autumn 2008: monthly returns with the trend overlay (round 2) and without
mon = nav[["B:C80-OT-S0", "A:C80-O0-S0"]].resample("ME").last().pct_change().loc["2008-08":"2008-11"]
print("\nMonth | 80% stock + trend (r2) | 80% stock, no overlay")
for i, r in mon.iterrows():
    print(f"{i:%Y-%m} | {r.iloc[0]:+.1%} | {r.iloc[1]:+.1%}")
