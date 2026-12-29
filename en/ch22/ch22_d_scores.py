"""Ch 22: read the period results of the profile D candidates (D-2, D-1, overlay variants, static 70% stock)
from the test result files.
Input: ETF_BOOK/results/v2/v2_scores.csv (after trading costs)
      ETF_BOOK/results/v2_fee2/v2_scores.csv (after trading costs and total fund expenses)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch22/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
CANDS = {"D2-O0-S0": "D-2 plan", "D2-OT-S0": "D-2 + trend overlay", "D2-OG-S0": "D-2 + DD ladder",
         "D1-O0-S0": "D-1", "CDC-O0-S0": "Static 70% stock"}
SEG = {"design": "design 2007-14", "holdout": "holdout 2015-19", "live": "live 2020-Oct 2026"}


def load(sub):
    d = pd.read_csv(BOOK / "results" / sub / "v2_scores.csv")
    return d[(d.profile == "D") & d.cand.isin(CANDS)].set_index("cand")


v2, fee = load("v2"), load("v2_fee2")
print("1) Annual return % by period (after trading costs / also after total fund expenses)")
for c, name in CANDS.items():
    cells = [f"{v2.loc[c, s + '_ann'] * 100:5.2f}/{fee.loc[c, s + '_ann'] * 100:5.2f}" for s in SEG]
    print(f"  {name:19s} " + "  ".join(cells))

print("\n2) D-2 and D-1: risk figures (trading-cost file)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    for s, lab in SEG.items():
        r = v2.loc[c]
        print(f"  {CANDS[c]:8s} {lab:18s} vol {r[s + '_vol'] * 100:5.1f}%  daily MDD {r[s + '_mdd_d'] * 100:6.1f}%"
              f"  month-end MDD {r[s + '_mdd_m'] * 100:6.1f}%  longest under water {r[s + '_underwater_d']:4.0f}d  CER {r[s + '_cer'] * 100:5.2f}")

print("\n3) Excess over the static mix with the same stock weight (points, expense file)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    r = fee.loc[c]
    ex = [(r[s + "_ann"] - r[s + "_static_ann"]) * 100 for s in SEG]
    st = [r[s + "_static_ann"] * 100 for s in SEG]
    print(f"  {CANDS[c]:8s} static return " + "/".join(f"{x:.2f}" for x in st) + "  excess " + "/".join(f"{x:+.2f}" for x in ex))

print("\n4) Annual turnover and average stock weight")
for c in ("D2-O0-S0", "D1-O0-S0", "CDC-O0-S0"):
    r = fee.loc[c]
    print(f"  {CANDS[c]:16s} turnover {r.turnover_ann:4.2f}  avg stock weight: design {r.design_avg_eq:.0f}% live {r.live_avg_eq:.0f}%")

print("\n5) Return taken by total fund expenses (points, expense file - trading-cost file)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    print(f"  {CANDS[c]:8s} " + "  ".join(f"{SEG[s].split()[0]} {(fee.loc[c, s + '_ann'] - v2.loc[c, s + '_ann']) * 100:+.2f}" for s in SEG))

print("\n6) Crises where the static mix fell below -15% (its drawdown in brackets); average cut by the plan")
for c in ("D2-O0-S0", "D1-O0-S0"):
    print(f"  {CANDS[c]:8s} {v2.loc[c, 'crisis_eps']}  on average {v2.loc[c, 'crisis_cut_avg'] * 100:.0f}% shallower")
