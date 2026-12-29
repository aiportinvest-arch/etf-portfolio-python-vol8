"""Chapter 10: reread plan A's numbers from the book's test result files and match them to the main book.

Reads (under the book's test folder): results/v2/v2_scores.csv, results/pocket/pocket.csv,
results/tax_v2c/after_tax_v2.csv, results/v2/v2_navs.parquet, spec/fees_1114b.json.
Needs the environment variable ETF_BOOK.
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch10/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
W = ["design", "holdout", "live"]
CANDS = {"AREV-O0-SR20": "Plan A", "AREV-O0-S0": "No-sat core", "C80-O0-S0": "Static 80%"}
# Values in the main book's Chapter 10 table (%, one decimal)
BOOK = {"AREV-O0-SR20": [10.6, 12.3, 16.2, -15.8, -14.4, -20.7, 11.1],
        "AREV-O0-S0": [10.8, 11.1, 16.6, -20.0, -12.8, -22.3, 11.1],
        "C80-O0-S0": [9.1, 9.7, 15.5, -25.1, -12.8, -25.1, 9.6]}

sc = pd.read_csv(RES / "v2/v2_scores.csv").drop_duplicates(["profile", "cand"])
sc = sc[sc.profile == "A"].set_index("cand")
print("== 1. Three spans: annual return, daily max drawdown, full CER (KRW, after costs, pre-tax)")
for c, name in CANDS.items():
    r = sc.loc[c]
    vals = [r[f"{w}_ann"] * 100 for w in W] + [r[f"{w}_mdd_d"] * 100 for w in W] + [r.full_cer * 100]
    same = all(abs(round(v, 1) - b) < 0.05 for v, b in zip(vals, BOOK[c]))
    print(f"{name:<11} return " + " / ".join(f"{v:.1f}" for v in vals[:3])
          + "  dMDD " + " / ".join(f"{v:.1f}" for v in vals[3:6])
          + f"  CER {vals[6]:.1f}  turnover {r.turnover_ann:.2f}  tests {'O' if r.c1 else 'X'}{'O' if r.c2 else 'X'}{'O' if r.c3 else 'X'}"
          + f"  book {'match' if same else 'differs'}")
a = sc.loc["AREV-O0-SR20"]
print(f"Holdout CER: A {a.holdout_cer:.2%} vs static with same stock share {a.holdout_static_cer:.2%}")
print(f"Mean drawdown cut in crises {a.crisis_cut_avg:.1%}, upside capture in regime-on months {a.upcap_on:.2f}x")
print(f"Annual volatility design/holdout/live {a.design_vol:.2%} / {a.holdout_vol:.2%} / {a.live_vol:.2%}")

print("\n== 2. Short-term pocket rules (round 1): annual return (max drawdown)")
pk = pd.read_csv(RES / "pocket/pocket.csv")
tab = pk.pivot(index="rule", columns="window", values="ann")[W] * 100
mdd = pk.pivot(index="rule", columns="window", values="mdd")[W] * 100
for rule in ["BRK", "BRK+STOP", "REV", "REV+STOP", "LEV", "LEV+STOP", "HOLD(same assets)", "HOLD(leveraged)"]:
    print(f"{rule:<18}" + "".join(f"{tab.loc[rule, w]:>8.1f}({mdd.loc[rule, w]:>4.0f})" for w in W))
hold = tab.loc["HOLD(same assets)"]
wins = [r for r in ["BRK", "REV", "LEV"] if all(tab.loc[r, w] > hold[w] for w in W)]
print("Rules that beat 'hold the same assets' in all three spans:", wins or "none")

print("\n== 3. After-tax annual return by account (KRW 10 million lump sum)")
tx = pd.read_csv(RES / "tax_v2c/after_tax_v2.csv")
tx = tx[(tx.profile == "A") & (tx.rule == "AREV-O0-SR20")]
for acc, g in tx.groupby("account", sort=False):
    g = g.set_index("window")
    print(f"{acc:<18} 2015~2019 {g.loc['2015~2019', 'ann']:.2%}  2020~2026.10 {g.loc['2020~2026.10', 'ann']:.2%}"
          f"  end KRW {g.loc['2020~2026.10', 'end_\ub9cc\uc6d0'] / 100:.2f}M / tax KRW {g.loc['2020~2026.10', 'tax_\ub9cc\uc6d0'] / 100:.2f}M")

print("\n== 4. Two falls on the daily path, and recovery")
nav = pd.read_parquet(RES / "v2/v2_navs.parquet")
for c, name in CANDS.items():
    v = nav[f"A:{c}"]
    fall = v["2020-03-23"] / v[:"2020-02-19"].max() - 1
    peak = v[:"2020-03-23"].max()
    after = v["2020-03-24":]
    back = after[after >= peak].index[0]
    days = len(v["2020-03-24":back])
    fall26 = v["2026-10-26"] / v["2026-06-22"] - 1
    print(f"{name:<11} 2020-02-19->03-23 {fall:.1%}, recovered {back.date()} ({days} days), 2026-06-22->10-26 {fall26:.1%}")

print("\n== 5. Fees and all-in cost (spec/fees_1114b.json, % a year)")
fee = json.loads((RES.parent / "spec/fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
CODE = {"TIGERUS500": "360750", "KODEXNQ100": "379810", "K200TR": "278530", "KTB10": "148070",
        "GOLDKRX": "411060", "TIGERSEMI": "381180", "CD91": "357870"}
PARTS = {"Core 80": [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 10), ("KTB10", 12), ("GOLDKRX", 8)],
         "Satellite 20": [("K200TR", 10), ("TIGERSEMI", 10)]}
for a, code in CODE.items():
    f = fee[code]
    print(f"{a:<11} fee {f[0]:.4f}  all-in (TER+trading) {f[2] + f[3]:.3f}")
for part, picks in PARTS.items():
    ter = sum(w / 100 * fee[CODE[a]][0] for a, w in picks)
    allin = sum(w / 100 * fee[CODE[a]][2] + w / 100 * fee[CODE[a]][3] for a, w in picks)
    print(f"{part}: fee part {ter:.3f}% a year, all-in part {allin:.3f}% a year")
