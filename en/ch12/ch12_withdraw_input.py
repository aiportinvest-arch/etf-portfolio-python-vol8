"""Chapter 12: check what the monthly return input to the withdrawal test actually was.

Reads (under the book's test folder): work/withdraw_v2_inputs.parquet (test input), work/daily_v2.parquet (daily KRW returns)
Test code sim/run_withdraw_v2.py lines 7-9 splits all-weather (CREV) into bucket (CASH+KTB3) and rest and rescales each.
Needs the environment variable ETF_BOOK.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch12/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
inp = pd.read_parquet(BOOK / "work/withdraw_v2_inputs.parquet")
r = pd.read_parquet(BOOK / "work/daily_v2.parquet").fillna(0.0)
m = (1 + r).groupby(r.index.to_period("M")).prod() - 1
m = m.reindex(inp.index)

CREV = {"US_EQ": .20, "DIV": .10, "KR_EQ": .10, "KTB10": .20, "UST30H": .10,
        "GOLD": .10, "REIT": .05, "CASH": .10, "KTB3": .05}          # spec_v2.json line 39
BUCKET = ("CASH", "KTB3")


def mix(w):
    return sum(m[a] * x for a, x in w.items()) / sum(w.values())


rest = {a: x for a, x in CREV.items() if a not in BUCKET}
cands = {"all nine slots (cash 15 in)": mix(CREV),
         "seven non-bucket, rescaled to 1": mix(rest),
         "bucket only (CASH 10 + KTB3 5)": mix({a: CREV[a] for a in BUCKET})}
print("Input period:", inp.index[0], "to", inp.index[-1], f"({len(inp)} months)")
print("\n== 1. Which mix equals input columns G_CREV and K_CREV (largest difference)")
for name, s in cands.items():
    print(f"{name:<24} G_CREV {np.abs(inp['G_CREV'] - s).max():.1e}   K_CREV {np.abs(inp['K_CREV'] - s).max():.1e}")
eq = sum(rest[a] for a in ("US_EQ", "DIV", "KR_EQ")) / sum(rest.values())
print(f"Stock share of the seven non-bucket slots: {eq:.1%}")

print("\n== 2. Three mixes on monthly returns 2007-01 to 2026-10 (monthly reset, no trading cost, KRW, pre-tax)")
win = slice(pd.Period("2007-01", "M"), pd.Period("2026-10", "M"))
rows = {"G_CREV (used by fixed/guardrail)": inp["G_CREV"],
        "all-weather, all nine slots": cands["all nine slots (cash 15 in)"],
        "G_C50 (static 50% stocks)": inp["G_C50"]}
for name, s in rows.items():
    x = s[win]
    ann = (1 + x).prod() ** (12 / len(x)) - 1
    vol = x.std() * 12 ** 0.5
    nav = (1 + x).cumprod()
    mdd = (nav / nav.cummax() - 1).min()
    print(f"{name:<33} ann {ann:.2%}  vol {vol:.2%}  month-end maxDD {mdd:.1%}")
print("\nOnly the bucket rule (BKG) starts with 15 held apart (run_withdraw_v2.py line 12, wcore.py line 7).")
