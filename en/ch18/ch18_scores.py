"""Chapter 18: read the score tables of the Part II tests (v5) and line up each plan with its seven-slot variant.
Usage: ETF_BOOK=<book test folder> python ch18_scores.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set (book test folder). Without it, read the output files in ch18/out/.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results"
p = pd.read_csv(R / "v5" / "v5_scores_primary.csv", encoding="utf-8-sig")
s = pd.read_csv(R / "v5" / "v5_scores_stand.csv", encoding="utf-8-sig")
v2 = pd.read_csv(R / "v2" / "v2_scores.csv", encoding="utf-8-sig")
NAME = {"AREV-O0-SR20": "A plan", "AAW-O0-SR20": "A variant", "AAW-O0-S0": "A var, no sat",
        "BREV-O0-S0": "B plan", "BAW-O0-S0": "B variant", "D2-O0-S0": "D-2 plan", "DAW-O0-S0": "D variant",
        "CREV-O0-S0": "C plan", "AW5-O0-S0": "Classic 5", "AW7-O0-S0": "Classic 7"}
ORDER = list(NAME)
WIN = {"design": "Design 2007-14", "holdout": "Holdout 2015-19", "live": "Live 2020-Oct 26"}


def row(df, cand):
    return df[df.cand == cand].iloc[0]


for w, title in WIN.items():
    print(f"[{title}]\n  {'mix':<24}   ann    vol    CER  dayMDD vs.static turnover underwater")
    for c in ORDER:
        for tag, df in (("", p), (" (stand-in)", s)):
            if c not in set(df.cand):
                continue
            r = row(df, c)
            ex = (r[f"{w}_ann"] - r[f"{w}_static_ann"]) * 100
            print(f"  {(NAME[c] + tag):<24}{r[f'{w}_ann'] * 100:6.2f} {r[f'{w}_vol'] * 100:6.2f} "
                  f"{r[f'{w}_cer'] * 100:6.2f} {r[f'{w}_mdd_d'] * 100:7.2f} {ex:+7.2f} "
                  f"{r[f'{w}_turn_ann'] * 100:6.0f}% {int(r[f'{w}_underwater_d']):6d}")

print("\nPlan vs. seven-slot variant: CER gap (plan - variant, points)")
lower = 0
for pre, var in (("AREV-O0-SR20", "AAW-O0-SR20"), ("BREV-O0-S0", "BAW-O0-S0"), ("D2-O0-S0", "DAW-O0-S0")):
    d = [(row(p, pre)[f"{w}_cer"] - row(p, var)[f"{w}_cer"]) * 100 for w in WIN]
    lower += sum(x > 0 for x in d)
    print(f"  {NAME[pre]:<8}" + "  ".join(f"{x:5.2f}" for x in d))
print(f"  cells where the variant has the lower CER: {lower} / 9")
print("Average stock weight (design, holdout, live):",
      {NAME[c]: [int(row(p, c)[f"{w}_avg_eq"]) for w in WIN] for c in ("AREV-O0-SR20", "AAW-O0-SR20", "BREV-O0-S0", "BAW-O0-S0")})

print("\nPlans re-run (v5) vs. second test (v2): largest annual return gap")
for c in ("AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0"):
    m = max(abs(row(p, c)[f"{w}_ann"] - row(v2, c)[f"{w}_ann"]) for w in WIN)
    print(f"  {NAME[c]:<8} {m:.2e}")

print("\nExcess over static mix with the same stock weight (v2, points)")
pos = zero = 0
for c, n in (("AREV-O0-SR20", "A"), ("BREV-O0-S0", "B"), ("CREV-O0-S0", "C"), ("D2-O0-S0", "D-2"), ("D1-O0-S0", "D-1")):
    r = row(v2, c)
    ex = [(r[f"{w}_ann"] - r[f"{w}_static_ann"]) * 100 for w in WIN]
    pos += sum(round(x, 1) > 0 for x in ex); zero += sum(round(x, 1) == 0 for x in ex)
    print(f"  {n:<4}" + "  ".join(f"{x:+6.2f}" for x in ex))
print(f"  positive at one decimal: {pos} cells, 0.0: {zero} cells (of 15)")

print("\nLive window max drawdown episode and slot shares (points): classic all-weather and plan C")
cb = pd.read_csv(R / "v5" / "v5_contrib_primary.csv", encoding="utf-8-sig")
SL = ["\uc8fc\uc2dd", "\uc7a5\uae30\ucc44", "\uc911\uae30\ucc44", "\ubb3c\uac00\ucc44", "\uae08", "\uc6d0\uc790\uc7ac", "\ud604\uae08", "\ub9ac\uce20"]  # slot names as stored in the CSV (Korean)
EN = dict(zip(SL, ["stocks", "long", "mid", "infl", "gold", "cmdty", "cash", "REIT"]))
for c in ("AW5-O0-S0", "AW7-O0-S0", "CREV-O0-S0"):
    r = row(p, c)
    x = cb[(cb.cand == c) & (cb.window == "live") & (cb.kind == "mdd_episode_contrib")].set_index("slot")["value"]
    print(f"  {NAME[c]:<11}{r['live_mdd_peak']}->{r['live_mdd_trough']} "
          + " ".join(f"{EN[s]} {x[s] * 100:+.1f}" for s in SL if s in x) + f" | NAV {x['_nav_mdd_episode'] * 100:.1f}")
