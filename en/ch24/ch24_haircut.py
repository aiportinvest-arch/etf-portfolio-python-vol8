"""Ch 24: read holdout and live annual returns of the four plans, apply haircuts to see the amount after
20 years, and find the worst calendar years.
Input: ETF_BOOK/results/v2_fee2/v2_scores.csv, v2_fee2/v2_navs.parquet (after trading costs and total fund expenses)
      ETF_BOOK/results/v2/v2_scores.csv (trading costs only), ETF_BOOK/spec/ledger.jsonl (test ledger)"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch24/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
PICK = {"A": "AREV-O0-SR20", "B": "BREV-O0-S0", "C": "CREV-O0-S0", "D-2": "D2-O0-S0"}
fee = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv").set_index(["profile", "cand"])
v2 = pd.read_csv(BOOK / "results" / "v2" / "v2_scores.csv").set_index(["profile", "cand"])
key = lambda p: (p[0], PICK[p])

print("1) Holdout and live annual return % (with fund expenses / trading costs only)")
R = {}
for p in PICK:
    f, v = fee.loc[key(p)], v2.loc[key(p)]
    R[p] = (f.holdout_ann, f.live_ann)
    print(f"  {p:4s} holdout {f.holdout_ann * 100:5.2f} / {v.holdout_ann * 100:5.2f}   live {f.live_ann * 100:5.2f} / {v.live_ann * 100:5.2f}"
          f"   live vs same-stock static {(f.live_ann - f.live_static_ann) * 100:+.2f}%p")

print("\n2) KRW 100 million over 20 years: haircuts on the two-period average (unit: KRW 100 million)")
for p, (h, l) in R.items():
    m = (h + l) / 2
    cells = [f"{('-%.1f%%p' % cut) if cut else 'no cut'} {(1 + m - cut / 100) ** 20:5.1f}" for cut in (0.0, 0.5, 1.0, 1.5)]
    print(f"  {p:4s} avg {m * 100:5.2f}%  " + "  ".join(cells))

print("\n3) Worst calendar years (from year-end values of the daily account series)")
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
for p in PICK:
    s = nav[f"{p[0]}:{PICK[p]}"]
    ye = s.groupby(s.index.year).last()
    yr = ye / ye.shift(1).fillna(s.iloc[0]) - 1
    w2 = yr.nsmallest(2)
    print(f"  {p:4s} " + ", ".join(f"{y}: {r * 100:+.1f}%" for y, r in w2.items())
          + f"  (year 2008 {yr.loc[2008] * 100:+.1f}%, year 2022 {yr.loc[2022] * 100:+.1f}%)")

print("\n4) Number of trials N in the test ledger (spec/ledger.jsonl)")
for line in (BOOK / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
    e = json.loads(line)
    n = e.get("N", e.get("N_total", e.get("N_after")))
    if n is not None and e["event"] != "spec_v5_ko_results":
        print(f"  seq {e['seq']:2d} {e['event']:34s} N={n}" + (f" (new {e['N_new']})" if "N_new" in e else ""))
