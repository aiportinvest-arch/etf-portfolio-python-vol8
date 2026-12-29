"""Chapter 14: run simulateRebalance of the site engine (engine/engine.js) in node and match a Python version of the same rule.

The Python version records the trading months: do 'quarterly' trades fall on calendar Mar/Jun/Sep/Dec, and is turnover one-sided?
Returns are synthetic (random seed 7), not real market numbers.
"""
import json
import os
import random
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (site source root) is not set. Without the site source, read the saved output in ch14/out/.")
    sys.exit(2)
ENGINE = (Path(os.environ["ETF_SITE"]) / "engine" / "engine.js").resolve().as_uri()

rnd = random.Random(7)
T = 24
rets = [[rnd.gauss(0.008, 0.045) for _ in range(T)],     # a cell that swings like stocks
        [rnd.gauss(0.003, 0.012) for _ in range(T)],     # a calmer cell, like bonds
        [rnd.gauss(0.004, 0.035) for _ in range(T)]]     # a cell that goes its own way, like gold
target = [0.6, 0.3, 0.1]


def node_run(mode, band=0.05, cost=10):
    js = (f"import {{ simulateRebalance }} from '{ENGINE}';"
          f"const r = simulateRebalance({json.dumps(rets)}, {json.dumps(target)}, "
          f"{{ mode: '{mode}', band: {band}, costBps: {cost} }});"
          "console.log(JSON.stringify({ end: r.end, turn: r.turnoverPerYear, trades: r.trades, mdd: r.mdd }));")
    out = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def py_run(mode, band=0.05, cost=10, start_month=1):
    """engine.js lines 48-66 carried over. Also returns the calendar months with a trade."""
    hold, V, turnover, months = list(target), 1.0, 0.0, []
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold)
        w = [h / V for h in hold]
        m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w))))
        if due:
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2   # buys = sells (one side)
            c = traded * 2 * cost / 1e4
            V -= c
            hold = [wi * V for wi in target]
            turnover += traded / (V + c)
            months.append((start_month - 1 + t) % 12 + 1)
    return {"end": V, "turn": turnover / (T / 12), "trades": len(months)}, months


print("== 1. node (engine.js) against the Python version")
for mode in ("quarterly", "band", "monthly", "annual"):
    a = node_run(mode)
    b, months = py_run(mode)
    same = abs(a["end"] - b["end"]) < 1e-12 and abs(a["turn"] - b["turn"]) < 1e-12 and a["trades"] == b["trades"]
    print(f"{mode:<9} node end {a['end']:.6f} turn {a['turn']:.4f} trades {a['trades']:>2} | "
          f"python {b['end']:.6f} {b['turn']:.4f} {b['trades']:>2}  {'same' if same else 'differ'}")

print("\n== 2. Calendar months traded by 'quarterly' (depends on the first month of the common window)")
for label, start in [("2022-01 start (plans A, D)", 1), ("2023-07 start (plans B, C)", 7), ("2023-08 start (assumed)", 8)]:
    _, months = py_run("quarterly", start_month=start)
    print(f"{label:<22} -> {sorted(set(months))}")

print("\n== 3. Turnover basis: the screen counts one side (half the sum of buys and sells), the book engine both sides")
q, _ = py_run("quarterly")
print(f"synthetic quarterly: screen basis {q['turn']:.1%} a year -> two-sided {2 * q['turn']:.1%} a year")
