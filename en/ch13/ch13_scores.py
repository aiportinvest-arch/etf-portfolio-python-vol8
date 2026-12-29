"""Chapter 13: pull the numbers of the five profile-D rules from the test results (results/v2, v2_fee2) and match the main book.

v2 = trading costs only; v2_fee2 = rescored with the all-in cost of Korea-listed ETFs as well.
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (book test folder) is not set. Without the folder, read the saved output in ch13/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
RULES = ["D2-O0-S0", "D2-OT-S0", "D2-OG-S0", "D1-O0-S0", "CDC-O0-S0"]


def load(sub):
    df = pd.read_csv(BOOK / "results" / sub / "v2_scores.csv", encoding="utf-8-sig")
    return df[df.profile == "D"].set_index("cand").loc[RULES]


v2, fee = load("v2"), load("v2_fee2")
print("== 1. Annual return and daily max drawdown by span (v2_fee2, %)")
print(f"{'rule':<10}{'desgn':>6}{'hold':>6}{'live':>7}{'desgnDD':>8}{'holdDD':>8}{'liveDD':>9}")
for r in RULES:
    x = fee.loc[r] * 100
    print(f"{r:<10}{x.design_ann:>6.1f}{x.holdout_ann:>6.1f}{x.live_ann:>7.1f}"
          f"{x.design_mdd_d:>8.1f}{x.holdout_mdd_d:>8.1f}{x.live_mdd_d:>9.1f}")

print("\n== 2. Full-span CER, turnover, crisis drawdown cut (two result files)")
print(f"{'rule':<10}{'CER v2':>8}{'CER fee2':>9}{'turn v2':>8}{'turn fee2':>10}{'cris.cut':>9}  c1 c2 c3")
for r in RULES:
    a, b = v2.loc[r], fee.loc[r]
    flags = " ".join("O" if b[c] else "X" for c in ("c1", "c2", "c3"))
    print(f"{r:<10}{a.full_cer:>8.2%}{b.full_cer:>9.2%}{a.turnover_ann:>8.2f}{b.turnover_ann:>9.2f}"
          f"{b.crisis_cut_avg:>8.0%}  {flags}")
print("Crisis spans against the static mix with the same stock share (D-2):", fee.loc["D2-O0-S0", "crisis_eps"])
print("Live annual volatility: D-2 {:.1%}, D-1 {:.1%}, static 70% stocks {:.1%}".format(
    *(fee.loc[r, "live_vol"] for r in ("D2-O0-S0", "D1-O0-S0", "CDC-O0-S0"))))

print("\n== 3. Selection result file (v2_pick.json)")
for sub in ("v2", "v2_fee2"):
    pick = json.loads((BOOK / "results" / sub / "v2_pick.json").read_text(encoding="utf-8"))
    print(f"{sub:<8}", pick)

print("\n== 4. Against the table in Chapter 13 of the main book")
book = {("D2-O0-S0", "full_cer"): 9.4, ("D2-O0-S0", "holdout_ann"): 9.9, ("D2-O0-S0", "live_ann"): 12.4,
        ("D1-O0-S0", "full_cer"): 9.0, ("D2-O0-S0", "live_mdd_d"): -16.9, ("D1-O0-S0", "live_mdd_d"): -16.1}
for (r, col), want in book.items():
    got_v2, got_fee = v2.loc[r, col] * 100, fee.loc[r, col] * 100
    tag = "same" if round(got_fee, 1) == want else "differs"
    print(f"{r} {col:<12} book {want:>5}  v2 {got_v2:>6.2f}  fee2 {got_fee:>6.2f}  -> on fee2: {tag}")

print("\n== 5. Korea-listed ETF costs (% a year): expense ratio and all-in (TER + brokerage)")
code = {"TIGERUS500": "360750", "MSCIDM": "251350", "KODEXNQ100": "379810", "GOLDKRX": "411060",
        "MIX5050": "284430", "CD91": "357870", "KTB10": "148070"}
ter = json.loads((BOOK / "spec" / "fees_1114.json").read_text(encoding="utf-8"))["kr_ter_pct"]
allin = json.loads((BOOK / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
mix = {"D-2": {"TIGERUS500": 30, "MSCIDM": 15, "KODEXNQ100": 15, "GOLDKRX": 10, "MIX5050": 25, "CD91": 5},
       "D-1": {"TIGERUS500": 30, "MSCIDM": 15, "KODEXNQ100": 15, "GOLDKRX": 10, "KTB10": 20, "CD91": 10}}
for a, c in code.items():
    print(f"{a:<11} TER {ter[c]:.4f}  all-in {allin[c][2] + allin[c][3]:.4f}")
for name, w in mix.items():
    t = sum(w[a] / 100 * ter[code[a]] for a in w)
    s = sum(w[a] / 100 * (allin[code[a]][2] + allin[code[a]][3]) for a in w)
    print(f"{name}: weighted TER {t:.3f}%, weighted all-in {s:.3f}%")

print("\n== 6. D-2 after-tax annual return by account (tax_v2c, KRW 10 million lump sum)")
tx = pd.read_csv(BOOK / "results" / "tax_v2c" / "after_tax_v2.csv", encoding="utf-8-sig")
tx = tx[tx.rule == "D2-O0-S0"].pivot(index="account", columns="window", values="ann") * 100
print(tx.round(2).to_string())
