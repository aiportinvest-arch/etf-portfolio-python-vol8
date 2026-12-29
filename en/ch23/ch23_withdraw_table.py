"""Ch 23: put the 30-year withdrawal resampling results of the four plans and static 50% stock in one table.
Input: ETF_BOOK/results/v5/withdraw_v5_boot.csv (A·B·D-2), ETF_BOOK/results/v2/boot_v2_out.csv (C all-weather, 50% stock)
Both use the same seed (20261114) and path indices: 5,000 paths x 360 months, start 100, real values."""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch23/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
v5 = pd.read_csv(BOOK / "results" / "v5" / "withdraw_v5_boot.csv")
v2 = pd.read_csv(BOOK / "results" / "v2" / "boot_v2_out.csv")
v2 = v2[v2["set"] == "main"].drop(columns="set")
both = pd.concat([v5, v2], ignore_index=True)
both["alloc"] = both["alloc"].replace({"D": "D-2", "CREV": "C all-weather", "C50": "50% stock"})
ORDER = ["A", "B", "D-2", "C all-weather", "50% stock"]
RULE = {"W": "fixed real", "GR": "guardrail", "BKG": "bucket+rail"}

for rate in (0.04, 0.05):
    print(f"\nWithdrawal {rate:.0%}  (ruin%, low p5, end median, end p5, leanest year p5, total drawn median)")
    for rule in ("W", "GR", "BKG"):
        for a in ORDER:
            r = both[(both.alloc == a) & (both.rate.round(2) == rate) & (both.rule == rule)].iloc[0]
            print(f"  {RULE[rule]:11s} {a:13s} {r.ruin30 * 100:5.2f}% {r.min_w_p05:6.1f} {r.end_w_med:7.0f} {r.end_w_p05:6.0f}"
                  f" {r.min_y_p05:5.2f} {r.spend_med:5.0f}")

print("\nCells with ruin above zero (30 years / 20 years):")
nz = both[both.ruin30 > 0].sort_values(["rate", "ruin30"])
for _, r in nz.iterrows():
    print(f"  {r.alloc:13s} {r.rate:.0%} {RULE[r.rule]:11s} {r.ruin30 * 100:.2f}% / {r.ruin20 * 100:.2f}%")

print("\nPrice of the bucket (4%): bucket with guardrail compared with fixed real")
for a in ORDER:
    w = both[(both.alloc == a) & (both.rate.round(2) == 0.04) & (both.rule == "W")].iloc[0]
    b = both[(both.alloc == a) & (both.rate.round(2) == 0.04) & (both.rule == "BKG")].iloc[0]
    print(f"  {a:13s} end p5 {w.end_w_p05:4.0f} -> {b.end_w_p05:4.0f}, leanest year {w.min_y_p05:4.2f} -> {b.min_y_p05:4.2f},"
          f" total drawn {w.spend_med:3.0f} -> {b.spend_med:3.0f}")

# Ruin probabilities (%) at 5% fixed real stated in main-book chapter 23, against the result file
BOOK_RUIN = {"A": 0.12, "B": 0.12, "D-2": 0.24, "C all-weather": 0.6, "50% stock": 2.5}
print("\nCheck against the main book (ruin at 5% fixed real):")
for a, v in BOOK_RUIN.items():
    r = both[(both.alloc == a) & (both.rate.round(2) == 0.05) & (both.rule == "W")].iloc[0]
    print(f"  {a:13s} book {v:.2f}% / file {r.ruin30 * 100:.2f}% -> {'same' if abs(r.ruin30 * 100 - v) < 0.05 else 'differs'}")
print("\nNote: the C all-weather bucket starts as the plan's 15% cash (CD 10 + 3-year bond 5); "
      "the others start with two years of first-year withdrawals.")
