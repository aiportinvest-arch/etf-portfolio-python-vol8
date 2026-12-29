"""Chapter 8: read the after-tax results by account (results/tax_v2c) and the scores before and after all-in costs (results/v2, v2_fee2).
Environment variable ETF_BOOK = book test folder."""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book test folder, read the output files in ch08/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))

# 1) annual-return difference between before (v2) and after (v2_fee2) all-in costs
PRES = {"A": ("A", "AREV-O0-SR20"), "B": ("B", "BREV-O0-S0"), "C": ("C", "CREV-O0-S0"),
        "D-2": ("D", "D2-O0-S0"), "D-1": ("D", "D1-O0-S0")}
base = {(r["profile"], r["cand"]): r for r in read(RES / "v2" / "v2_scores.csv")}
fee = {(r["profile"], r["cand"]): r for r in read(RES / "v2_fee2" / "v2_scores.csv")}
print("All-in costs included - excluded (annual return, %p)")
print("mix  design  hold   live  allCER | risk-budget check c1 (before/after)")
for name, key in PRES.items():
    d = [(float(fee[key][k]) - float(base[key][k])) * 100 for k in ("design_ann", "holdout_ann", "live_ann", "full_cer")]
    print(f"{name:<5}" + "".join(f"{x:+7.2f}" for x in d) + f"  | {base[key]['c1']}/{fee[key]['c1']}")

# 2) after-tax annual return by account
rows = read(RES / "tax_v2c" / "after_tax_v2.csv")
ACC = {"pretax": "Pre-tax", "general": "General (Korea-listed)", "us_direct": "General (US stocks US-listed)", "ISA": "ISA",
       "pension_credit132": "Pension (13.2% credit)", "pension_credit165": "Pension (16.5% credit)", "pension_no_credit": "Pension (no credit)"}
NAME = {"A": "A", "B": "B", "C": "C", "D": "D-2"}
tab = {(r["profile"], r["window"], r["account"]): r for r in rows}
wins = ("2015~2019", "2020~2026.10")
print("\nAfter-tax annual return (%) by account: KRW 10 million once, all withdrawn at window end")
print(f"{'account':<30}{'window':<14}" + "".join(f"{NAME[p]:>8}" for p in "ABCD"))
for ac, lab in ACC.items():
    for w in wins:
        print(f"{lab:<30}{w:<14}" + "".join(f"{float(tab[(p, w, ac)]['ann']) * 100:8.2f}" for p in "ABCD"))

drag = defaultdict(list)
for (p, w, ac), r in tab.items():
    drag[ac].append(-float(r["drag_pp"]))
print("\nAnnual-return difference from pre-tax (%p), range over four mixes and two windows")
for ac, lab in ACC.items():
    if ac != "pretax":
        print(f"  {lab:<30} {min(drag[ac]):+.2f} ~ {max(drag[ac]):+.2f}")
print("\nTax paid in the general account (Korea-listed) and end value, in KRW 10,000")
for p in "ABCD":
    for w in wins:
        g, pre = tab[(p, w, "general")], tab[(p, w, "pretax")]
        print(f"  {NAME[p]:<4}{w:<14} tax {int(g['tax_\uB9CC\uC6D0']):4d}  end value {int(g['end_\uB9CC\uC6D0']):5d} (pre-tax {int(pre['end_\uB9CC\uC6D0'])})")

# 3) Korean ETF costs used in the tests (spec/fees_1114b.json): all-in = total fees + other costs + trading commissions
fees = json.loads((RES.parent / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))
print("\nKorean ETF costs (% a year): code  fees     other    trading  all-in  all-in/fees")
for code, (a, b, ter, d) in sorted(fees["kr_cost_pct"].items(), key=lambda kv: kv[1][2] + kv[1][3]):
    print(f"  {code}  {a:7.4f}  {b:7.4f}  {d:7.4f}  {ter + d:6.3f}  {(ter + d) / a:6.1f}x")
print("US-listed ETF fees (% a year):", ", ".join(f"{k} {v}" for k, v in fees["us_er_pct"].items()))
