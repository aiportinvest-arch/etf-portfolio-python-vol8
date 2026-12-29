"""Chapter 20: stored upside capture (v5_upcap), slot contributions and after-tax for plan B and its variant, withdrawal summary.
Usage: ETF_BOOK=<book test folder> python ch20_bvariant.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch20/out/.")
    sys.exit(2)
V5 = Path(os.environ["ETF_BOOK"]) / "results" / "v5"
up = pd.read_csv(V5 / "v5_upcap_primary.csv", encoding="utf-8-sig")
cb = pd.read_csv(V5 / "v5_contrib_primary.csv", encoding="utf-8-sig")
tax = pd.read_csv(V5 / "tax" / "after_tax_v2.csv", encoding="utf-8-sig")
wd = pd.read_csv(V5 / "withdraw_v5_boot.csv", encoding="utf-8-sig")

print("Upside capture (regime-on months, vs static at the full-period average stock weight)")
v2def = up[up["def"].str.startswith("v2")]
for cand in ["AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0", "AAW-O0-SR20", "AAW-O0-S0",
             "BAW-O0-S0", "DAW-O0-S0", "AW5-O0-S0", "AW7-O0-S0"]:
    x = v2def[v2def.cand == cand].set_index("window")
    print(f"  {cand:<14} static {int(x.loc['full', 'static_eq'])}%  "
          + "  ".join(f"{w} {x.loc[w, 'value']:.2f}({int(x.loc[w, 'on_months'])})" for w in ("full", "design", "holdout", "live")))

SLOTS = ["\uc8fc\uc2dd", "\uc7a5\uae30\ucc44", "\uc911\uae30\ucc44", "\ubb3c\uac00\ucc44", "\uae08", "\uc6d0\uc790\uc7ac", "\ud604\uae08"]
print("\nPlan B and variant, max-drawdown episode (pp)\n" + " " * 22 + " stock  long   mid linker gold commod cash")
for w in ("design", "holdout", "live"):
    for c in ("BREV-O0-S0", "BAW-O0-S0"):
        x = cb[(cb.cand == c) & (cb.window == w) & (cb.kind == "mdd_episode_contrib")].set_index("slot")["value"]
        print(f"  {w:<8}{c:<12}" + "".join("     —" if s not in x else f"{x[s] * 100:6.1f}" for s in SLOTS)
              + f"   NAV {x['_nav_mdd_episode'] * 100:6.1f}")

print("\nAfter-tax annual return (%): pretax general us_direct ISA pension13.2 pension16.5 no_credit (money in KRW)")
ACC = ["pretax", "general", "us_direct", "ISA", "pension_credit132", "pension_credit165", "pension_no_credit"]
for win in ("2015~2019", "2020~2026.10"):
    for c in ("BREV-O0-S0", "BAW-O0-S0"):
        t = tax[(tax.rule == c) & (tax.window == win)].set_index("account")
        print(f"  {win:<13}{c:<12}" + "".join(f"{t.loc[a, 'ann'] * 100:7.2f}" for a in ACC)
              + f"   taxable: end {t.loc['general', 'end_\ub9cc\uc6d0'] / 100:.2f}M, tax {t.loc['general', 'tax_\ub9cc\uc6d0'] / 100:.2f}M")

print("\nWithdrawal test (5,000 resampled 30-year paths, start 100)")
for alloc in ("A", "B", "D"):
    for rate in (0.04, 0.05):
        r = wd[(wd.alloc == alloc) & (wd.rate == rate) & (wd.rule == "W")].iloc[0]
        print(f"  {alloc} fixed real {rate * 100:.0f}%: ruined within 30 years {r.ruin30 * 100:.2f}%  median real ending assets {r.end_w_med:,.0f}")
