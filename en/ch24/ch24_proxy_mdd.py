"""Ch 24: measure two limits of Part 2 from the result files.
(1) correlation, tracking error and return gap of the proxies (virtual ETFs) against real Korean ETFs -> ETF_BOOK/results/v5/virtual_validation.csv
(2) daily against month-end maximum drawdown -> ETF_BOOK/results/v2/v2_static_daily.csv (static mixes)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch24/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

v = pd.read_csv(BOOK / "results" / "v5" / "virtual_validation.csv")
print("1) Proxy overlap check (information-only rows excluded)")
main = v[~v.pair.str.contains("information")]
for _, r in main.iterrows():
    print(f"  {r.pair:48s} {r.months:3d} mo  corr {r['corr']:.3f}  TE {r.te_ann:5.1%}"
          f"  return proxy {r.ann_virtual:6.2%} real {r.ann_real:6.2%}  gap {r.ann_diff * 100:+.2f}%p")
cm = main[main.pair.str.startswith("CMDTY")].iloc[0]
print(f"\n  Effect of the commodity proxy gap of {cm.ann_diff * 100:.2f} points on a portfolio (slot weight x gap):")
for w in (0.02, 0.05, 0.075, 0.10):
    print(f"    slot weight {w:5.1%} -> per year {w * cm.ann_diff * 100:.3f}%p")

# Max drawdown of static mixes by period: _mdd_d uses daily closes, _mdd_m month-end closes
d = pd.read_csv(BOOK / "results" / "v2" / "v2_static_daily.csv")
print("\n2) Static mixes: max drawdown, daily / month-end (%)")
gaps = []
for _, r in d.iterrows():
    cells = []
    for s, lab in (("design", "design"), ("holdout", "holdout"), ("live", "live")):
        dd, mm = r[s + "_mdd_d"] * 100, r[s + "_mdd_m"] * 100
        gaps.append(mm - dd); cells.append(f"{lab} {dd:6.1f}/{mm:6.1f}")
    print(f"  {r.profile} {r.static:4s} " + "  ".join(cells))
print(f"  Month-end shallower than daily by: min {min(gaps):.1f} points, max {max(gaps):.1f} points")

# The gap by period: periods with a crisis (2008, March 2020) against periods without
print("\n3) Gap by period (month-end minus daily, points)")
for s, lab in (("design", "design 2007-14"), ("holdout", "holdout 2015-19"), ("live", "live 2020-Oct 2026")):
    g = (d[s + "_mdd_m"] - d[s + "_mdd_d"]) * 100
    print(f"  {lab:19s} mean {g.mean():4.1f}  min {g.min():4.1f}  max {g.max():4.1f}")
