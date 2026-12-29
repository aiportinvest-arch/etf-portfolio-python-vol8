"""Chapter 14: call the book test engine (sim/engine_v2.py) as it is, build the monthly log of the five plans and split
the months with a trade into quarter-end months and regime switches. Nothing is written to the test folder.
"""
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (book test folder) is not set. Without the folder, read the saved output in ch14/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
os.environ["V2_DATA"] = "daily_v2_fee2.parquet"      # same input as the all-in-cost run (v2_fee2)
sys.dont_write_bytecode = True
sys.path.insert(0, str(BOOK / "sim"))
import engine_v2 as E  # noqa: E402
import pandas as pd    # noqa: E402

D = E.DataV2()
RULES = [("A", "AREV", "O0", "SR20"), ("B", "BREV", "O0", "S0"), ("C", "CREV", "O0", "S0"),
         ("D-1", "D1", "O0", "S0"), ("D-2", "D2", "O0", "S0")]
scores = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv", encoding="utf-8-sig").drop_duplicates("cand").set_index("cand")

print(f"{'plan':<5}{'mths':>4}{'on':>5}{'sw':>5}{'traded':>7}{'q-end':>6}{'sw-only':>8}"
      f"{'turn(q-end)':>12}{'turn(sw)':>9}{'turn/y':>7}{'file':>6}")
logs = {}
for name, core, ovl, sat in RULES:
    nav, log = E.run(name[0], core, ovl, sat, D)
    lg = pd.DataFrame(log)
    lg["t"] = pd.to_datetime(lg["t"])               # t = month held; decided at the previous month's last close
    lg["decide"] = lg["t"].shift(1)
    lg["switch"] = lg["on"] != lg["on"].shift(1)
    lg.loc[0, "switch"] = False                      # the first month is the initial purchase
    lg["qend"] = lg["decide"].dt.month.isin([3, 6, 9, 12])   # was the decision day a quarter end (Mar, Jun, Sep, Dec)
    traded = lg["turn"] > 0
    first = lg.index == 0
    q_turn = lg.loc[traded & lg.qend & ~first, "turn"].sum()
    s_turn = lg.loc[traded & ~lg.qend & ~first, "turn"].sum()
    yrs = len(lg) / 12
    ann = lg["turn"].sum() / yrs
    book = scores.loc[f"{core}-{ovl}-{sat}", "turnover_ann"]
    print(f"{name:<5}{len(lg):>4}{int(lg.on.sum()):>5}{int(lg.switch.sum()):>5}{int(traded.sum()):>6}"
          f"{int((traded & lg.qend).sum()):>6}{int((traded & ~lg.qend & ~first).sum()):>6}"
          f"{q_turn / yrs:>11.2f}{s_turn / yrs:>10.2f}{ann:>7.2f}{book:>7.2f}")
    logs[name] = lg

print("\nThe initial purchase of the first month (2007-01), turnover 1.00, is in turn/y (0.05 a year over 238 months).")

print("\n== Regime switch months of D-2 (live span 2020-01 to 2026-10)")
lg = logs["D-2"]
sw = lg[lg.switch & (lg.t >= "2020-01-01")]
for _, row in sw.iterrows():
    w = row["w"]
    state = "on" if row["on"] else "off"
    print(f"{row.decide.date()} decided -> {state}: NQ {w.get('NQ', 0):.2f}  MIX {w.get('MIX', 0):.2f}  "
          f"KTB10 {w.get('KTB10', 0):.2f}  CASH {w.get('CASH', 0):.2f}  turn {row.turn:.2f}")

print("\n== Last six rows of the D-2 monthly log")
for _, row in lg.tail(6).iterrows():
    print(f"decided {row['decide'].date()}, held to {row['t'].date()}  on={row['on']!s:<5} stocks {row['eq']:.3f}  turn {row['turn']:.2f}")
