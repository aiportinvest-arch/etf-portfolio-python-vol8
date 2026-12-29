"""Chapter 2, hands-on 1: count the list of 140 test candidates and the proxy comparison file yourself.
Reads data/kr/selected.csv, data/kr/_universe_list_*.csv, work/overlap_check.json, work/daily_v2_src.json"""
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (the book's test folder) is not set. Without it, read the saved output in ch02/out/.")
    sys.exit(2)
B = Path(os.environ["ETF_BOOK"])
KR = B / "data" / "kr"

print("Rows in the listed-ETF file (by date)")
for f in sorted(KR.glob("_universe_list_*.csv")):
    with f.open(encoding="utf-8-sig") as fh:
        print(f"  {f.stem[-8:]}: {sum(1 for _ in csv.DictReader(fh))} ETFs")

with (KR / "selected.csv").open(encoding="utf-8-sig") as fh:
    rows = list(csv.DictReader(fh))
print(f"\nSelected {len(rows)}, already on the 2020-01-02 list {sum(r['in2020'] == 'True' for r in rows)}")
for col in ("asset_class", "structure", "region"):
    print(f"  {col}:", dict(Counter(r[col] for r in rows).most_common()))
print("  18 buckets (categories):")
for b, n in Counter(r["bucket"] for r in rows).most_common():
    print(f"    {b:<22} {n}")

# Compare the quota per category (Q in scripts/kr_step2.py) with what was actually selected
Q = {"kr_broad_size": 11, "kr_sector_theme": 13, "kr_div_factor": 7, "us_broad": 11, "us_sector_theme": 7,
     "us_div_factor": 5, "dev_global": 6, "em_country": 11, "foreign_div_factor": 2, "kr_bond": 11,
     "money_market": 7, "us_bond": 11, "other_bond": 3, "gold_commodity": 8, "reit_infra": 5, "fx": 3,
     "income": 9, "multi_asset": 6, "lev_inv": 8}
got = Counter(r["bucket"] for r in rows)
print(f"\nQuota total {sum(Q.values())}, selected {len(rows)}; categories short of quota:",
      {b: f"{got.get(b, 0)}/{q}" for b, q in Q.items() if got.get(b, 0) < q})
# Within a category, how many ETFs on the same index (FX-hedged counted apart) survived at most?
same = Counter((r["bucket"], r["bssIdxIdxNm"] or r["srtnCd"], r["structure"] == "fx_hedged(H)") for r in rows)
print("Largest group with the same category and index:", max(same.values()),
      "| groups of two:", sum(v == 2 for v in same.values()))
print("Example of a selection reason:", rows[0]["reason"])

ov = json.loads((B / "work" / "overlap_check.json").read_text(encoding="utf-8"))
src = json.loads((B / "work" / "daily_v2_src.json").read_text(encoding="utf-8"))
print(f"\nKorea stock dividend adjustment: monthly {ov['div_adj_month']:.5f}, annual {ov['div_adj_ann']:.2%} ({ov['div_overlap_months']} overlapping months)")
print("Proxy versus actual ETF (monthly returns)")
for k, v in ov.items():
    if isinstance(v, dict) and "corr" in v:
        print(f"  {k:<18} code {v['code']}  {v['months']:>3} months  corr {v['corr']:.3f}"
              f"  annual tracking diff {v['te_ann']:.1%}  annual mean diff {v['mean_diff_ann']:+.2%}  (from {v['from']})")
m = src["mix_twin_vs_284430"]
print(f"  {'MIX_vs_284430':<18} {m['months']:>3} months  corr {m['corr']:.3f}  annual tracking diff {m['te_ann']:.1%}  annual mean diff {m['mean_diff_ann']:+.2%}")
print("Date each sleeve switches to the actual ETF:", src["live_from"])
print("Daily test data:", src["first"], "~", src["last"], f"({src['rows']} rows)")

# First year of history, from the daily price file of each selected ETF (data/kr/hist/<code>.parquet)
import pandas as pd
first = {r["srtnCd"]: pd.read_parquet(KR / "hist" / f"{r['srtnCd']}.parquet", columns=["date"])["date"].min() for r in rows}
print("\nYear the price history starts:", dict(sorted(Counter(d.year for d in first.values()).items())))
late = sorted((d, r["itmsNm"], c) for r in rows for c, d in first.items() if c == r["srtnCd"] and d.year >= 2023)
print("Starting in 2023 or later (exchange codes):", [f"{c}({d.date()})" for d, n, c in late])

# Fee disclosure file: all-in cost = TER (A+B) + brokerage commissions (D)
fee = json.loads((B / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))
cost = {c: (v[2], v[2] + v[3], v[0]) for c, v in fee["kr_cost_pct"].items()}
print(f"\nFee disclosures for {len(cost)} ETFs (% a year): total fee {min(v[2] for v in cost.values())}~{max(v[2] for v in cost.values())},"
      f" all-in {min(v[1] for v in cost.values()):.3f}~{max(v[1] for v in cost.values()):.3f}")
for c in ("360750", "379810", "357870", "381180"):
    print(f"  {c}: total fee {cost[c][2]}  TER {cost[c][0]}  all-in {cost[c][1]:.3f}")
