"""Chapter 17: overlap validation of the virtual inflation-linked and commodity ETFs (stand-in before listing,
real data after) and the share of real data in each window.
Usage: ETF_BOOK=<book test folder> python ch17_virtual.py
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set (book test folder). Without it, read the output files in ch17/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
V5 = BOOK / "results" / "v5"

# 1) stored overlap validation table
val = pd.read_csv(V5 / "virtual_validation.csv", encoding="utf-8-sig")
meta = json.loads((V5 / "virtual_meta.json").read_text(encoding="utf-8"))
print("Overlap validation (monthly returns, annual figures)")
for _, r in val.iterrows():
    print(f"  {r.pair[:52]:<52} {r.months:4d} mo corr {r["corr"]:6.3f} TE {r.te_ann * 100:5.2f}% "
          f"stand-in {r.ann_virtual * 100:5.2f}% real {r.ann_real * 100:5.2f}% gap {r.ann_diff * 100:+5.2f}pt")
print("Switch to real data:", meta["TIPS_live_from"], "(inflation-linked),", meta["WTI_live_from"], "(oil/copper data start)")
print(f"468370 closing price only, annual gap to stand-in: {meta['TIPS_clpr_vs_TIPKRW_gap_ann'] * 100:.2f}pt -> distribution add-back {meta['TIPS_dist_added']}")

# 2) compare with the values in the main book, section 17.2
book = {"TIPS virtual(TIP KRW) vs 468370 (+TIP dist share)": (0.953, 0.0014),
        "CMDTY virtual blend vs real blend": (0.958, 0.0212),
        "DBC KRW (stand-in) vs real blend (information)": (0.806, 0.0297)}
for k, (c, d) in book.items():
    r = val[val.pair == k].iloc[0]
    ok = abs(r["corr"] - c) < 5e-4 and abs(r.ann_diff - d) < 5e-5
    print(f"  book check {k[:40]:<40} corr {c} gap {d * 100:.2f}pt -> {'same' if ok else 'differs'}")

# 3) daily series used in the test: annual return and share of real data by window
d = pd.read_parquet(BOOK / "work" / "daily_v5_ko.parquet")
WIN = {"design": ("2007-01-01", "2014-12-31"), "holdout": ("2015-01-01", "2019-12-31"),
       "live": ("2020-01-01", "2026-10-31")}
live = {"TIPS": pd.Timestamp(meta["TIPS_live_from"]), "CMDTY": pd.Timestamp(meta["WTI_live_from"])}
print("\nAnnual return by window (KRW) and share of real data")
for col, alt in (("TIPS", "TIPS_S"), ("CMDTY", "CMDTY_S")):
    for wn, (a, b) in WIN.items():
        x = d.loc[a:b]
        yrs = (x.index[-1] - x.index[0]).days / 365.25
        ann = (1 + x[col]).prod() ** (1 / yrs) - 1
        ann_s = (1 + x[alt]).prod() ** (1 / yrs) - 1
        real = (x.index > live[col]).mean()
        print(f"  {col:<6}{wn:<8} spliced {ann * 100:6.2f}%  all stand-in {ann_s * 100:6.2f}%  real share {real * 100:5.1f}%")
