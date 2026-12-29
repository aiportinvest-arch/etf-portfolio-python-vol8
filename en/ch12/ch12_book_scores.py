"""Chapter 12: reread plan C's three-span scores, March 2020 recovery and after-tax results from result files.

Reads (under the book's test folder): results/v2/v2_scores.csv, results/v2/v2_navs.parquet,
results/tax_v2c/after_tax_v2.csv, spec/fees_1114b.json. Needs the environment variable ETF_BOOK.
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch12/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
W = ["design", "holdout", "live"]
CANDS = {"CREV-O0-S0": "All-weather + cash 15", "CREV-OV-S0": "Same + vol target", "C50-O0-S0": "Static 50% stocks"}
BUDGET = -0.12

sc = pd.read_csv(RES / "v2/v2_scores.csv").drop_duplicates(["profile", "cand"])
sc = sc[sc.profile == "C"].set_index("cand")
print("== 1. Annual return / daily max drawdown / volatility, three spans (KRW, after costs, pre-tax)")
for c, name in CANDS.items():
    r = sc.loc[c]
    print(f"{name:<22} ret " + " / ".join(f"{r[f'{w}_ann']:.1%}" for w in W)
          + "  dMDD " + " / ".join(f"{r[f'{w}_mdd_d']:.1%}" for w in W)
          + "  vol " + " / ".join(f"{r[f'{w}_vol']:.1%}" for w in W)
          + f"  CER {r.full_cer:.1%}  turnover {r.turnover_ann:.2f}")
c = sc.loc["CREV-O0-S0"]
print(f"{'Static 40% stocks':<22} ret " + " / ".join(f"{c[f'{w}_static_ann']:.1%}" for w in W)
      + "  dMDD " + " / ".join(f"{c[f'{w}_static_mdd_d']:.1%}" for w in W))
print(f"Mean stock share {c.design_avg_eq}/{c.holdout_avg_eq}/{c.live_avg_eq}%,"
      f" live CER {c.live_cer:.2%} vs static 40% {c.live_static_cer:.2%}")
print(f"All-weather annual return over static 40% (%p): " + " / ".join(f"{100 * (c[f'{w}_ann'] - c[f'{w}_static_ann']):+.2f}" for w in W))
print(f"Live longest stretch below a peak {c.live_underwater_d} days, month-end MDD {c.live_mdd_m:.1%}")
print("Spans over the -12% budget:", [w for w in W if c[f"{w}_mdd_d"] < BUDGET],
      " tests 1/2/3:", "".join("O" if c[k] else "X" for k in ("c1", "c2", "c3")), " adopted:", bool(c["pass"]))

print("\n== 2. March 2020: fall and recovery (daily path)")
nav = pd.read_parquet(RES / "v2/v2_navs.parquet")
for k in ("CREV-O0-S0", "CREV-OV-S0", "C50-O0-S0"):
    v = nav[f"C:{k}"]
    low_day = v["2020-02-01":"2020-04-30"].idxmin()
    peak_day = v["2020-01-01":low_day].idxmax()          # the highest day before the low
    peak = v[peak_day]
    after = v[low_day:].iloc[1:]
    back = after[after >= peak].index[0]
    print(f"{CANDS[k]:<22} peak {peak_day.date()} -> low {low_day.date()} {v[low_day] / peak - 1:.1%},"
          f" recovered {back.date()} ({len(v[low_day:back]) - 1} days)")

print("\n== 3. After-tax annual return and end value by account (KRW 10 million lump sum)")
tx = pd.read_csv(RES / "tax_v2c/after_tax_v2.csv")
tx = tx[(tx.profile == "C") & (tx.rule == "CREV-O0-S0")]
for acc, g in tx.groupby("account", sort=False):
    g = g.set_index("window")
    print(f"{acc:<18} {g.loc['2015~2019', 'ann']:.2%} / {g.loc['2020~2026.10', 'ann']:.2%}"
          f"  end KRW {g.loc['2020~2026.10', 'end_\ub9cc\uc6d0'] / 100:.2f}M, tax KRW {g.loc['2020~2026.10', 'tax_\ub9cc\uc6d0'] / 100:.2f}M")

print("\n== 4. Fees and all-in cost (spec/fees_1114b.json, % a year)")
fee = json.loads((RES.parent / "spec/fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
PICKS = [("TIGERUS500", "360750", 20), ("TIGERDIV", "458730", 10), ("K200TR", "278530", 10),
         ("KTB10", "148070", 20), ("UST30H", "453850", 10), ("GOLDKRX", "411060", 10),
         ("REITKR", "329200", 5), ("CD91", "357870", 10), ("KTB3", "114260", 5)]
for a, c, w in PICKS:
    print(f"{a:<11}{w:>4}%  fee {fee[c][0]:.4f}  all-in {fee[c][2] + fee[c][3]:.3f}")
print(f"Total: fee {sum(w / 100 * fee[c][0] for _, c, w in PICKS):.3f}% a year,"
      f" all-in {sum(w / 100 * (fee[c][2] + fee[c][3]) for _, c, w in PICKS):.3f}% a year")
