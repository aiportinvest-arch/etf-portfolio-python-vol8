"""Chapter 7: read the 18 profile-A candidates from the score table (v2_scores.csv) and tabulate what the satellite does.
Environment variable ETF_BOOK = book test folder (has sim/, results/)."""
import csv
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch07/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
rows = list(csv.DictReader(open(BOOK / "results" / "v2" / "v2_scores.csv", encoding="utf-8-sig")))
A = [r for r in rows if r["profile"] == "A"]
f = lambda r, k: float(r[k])
pc = lambda x: f"{x * 100:5.1f}"

print(f"Profile A candidates: {len(A)}, budget (daily max drawdown) {A[0]['budget']}")
print("candidate      design  hold  live | desDD  holdDD  liveDD     | allCER  turn  capt  cut   | c1-3  pass")
for r in A:
    ok = "".join("O" if r[c] == "True" else "x" for c in ("c1", "c2", "c3"))
    print(f"{r['cand']:<14} {pc(f(r, 'design_ann'))} {pc(f(r, 'holdout_ann'))} {pc(f(r, 'live_ann'))} |"
          f" {pc(f(r, 'design_mdd_d'))}  {pc(f(r, 'holdout_mdd_d'))}   {pc(f(r, 'live_mdd_d'))}   |"
          f" {pc(f(r, 'full_cer'))}  {f(r, 'turnover_ann'):5.2f} {f(r, 'upcap_on'):5.2f} {pc(f(r, 'crisis_cut_avg'))} | {ok}  {r['pass']}")

passed = sorted([r for r in A if r["pass"] == "True"], key=lambda r: -f(r, "full_cer"))
print("\nPass all three criteria:", len(passed), "->", ", ".join(r["cand"] for r in passed))
print("Highest full-period CER (the book's mix):", passed[0]["cand"])

# before and after adding the satellite: pair the same core and overlay and take the difference
print("\nSame core and overlay: satellite (SR20) - no satellite (S0)")
print("core-ovl.  holdout return  design daily DD  turnover   capture")
by = {r["cand"]: r for r in A}
for c in ("AREV", "C80", "C100"):
    for o in ("O0", "OV", "OG"):
        s, n = by[f"{c}-{o}-SR20"], by[f"{c}-{o}-S0"]
        print(f"{c}-{o:<6} {(f(s, 'holdout_ann') - f(n, 'holdout_ann')) * 100:+11.2f}%p"
              f" {(f(s, 'design_mdd_d') - f(n, 'design_mdd_d')) * 100:+12.2f}%p"
              f" {f(s, 'turnover_ann') - f(n, 'turnover_ann'):+10.2f} {f(s, 'upcap_on') - f(n, 'upcap_on'):+8.2f}")

# compare with the numbers in the chapter 7 table of the main book
book = {"AREV-O0-SR20": (10.6, 12.3, 16.2, 11.1, -15.8, -14.4, -20.7, 1.11),
        "AREV-O0-S0": (10.8, 11.1, 16.6, 11.1, -20.0, -12.8, -22.3, 0.22),
        "C80-O0-S0": (9.1, 9.7, 15.5, 9.6, -25.1, -12.8, -25.1, 0.22)}
keys = ("design_ann", "holdout_ann", "live_ann", "full_cer", "design_mdd_d", "holdout_mdd_d", "live_mdd_d")
print("\nCheck against the main book table (rounded to one decimal)")
for cand, vals in book.items():
    got = tuple(round(f(by[cand], k) * 100, 1) for k in keys) + (round(f(by[cand], "turnover_ann"), 2),)
    print(f"{cand:<14} {'match' if got == vals else 'DIFF '} {got}")
r = by["AREV-O0-SR20"]
print("\nA mix, crisis windows (where the static baseline fell more than 15%):")
for e in r["crisis_eps"].split(";"):
    print("  ", e)
print(f"Longest design-window days below a peak: satellite {r['design_underwater_d']}, no satellite {by['AREV-O0-S0']['design_underwater_d']},"
      f" 80% equity {by['C80-O0-S0']['design_underwater_d']}")

# first-round (sealed) design-window test: satellites SM (top 3) and SD (dual) against S0 (none)
d1 = list(csv.DictReader(open(BOOK / "results" / "design_sealed" / "design_all.csv", encoding="utf-8-sig")))
print(f"\nFirst-round design window (2007-2014), {len(d1)} candidates")
for s in ("S0", "SM", "SD"):
    g = [r for r in d1 if r["sat"] == s]
    print(f"  {s}: {len(g)} candidates, mean CER {sum(f(r, 'cer') for r in g) / len(g):.2%}, mean turnover {sum(f(r, 'turnover_ann') for r in g) / len(g):.2f},"
          f" share of months on {max(f(r, 'sat_on_share') for r in g):.0%}")
for p in "ABCD":
    top = [r for r in d1 if r["profile"] == p and r["rank_ok"] and float(r["rank_ok"]) == 1.0]
    print(f"  {p} first place: " + ", ".join(f"{r['core']}-{r['overlay']}-{r['sat']}" for r in top))
