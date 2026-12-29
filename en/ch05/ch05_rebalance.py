# ch05_rebalance.py - rerun the rebalancing screen (rebalance.html) in Python and check it against the engine with node
# Reads: ETF_SITE/data/etf/monthly.json (monthly returns), ETF_SITE/engine/engine.js (for the check, if node exists)
import json
import os
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the saved output in ch05/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.load(open(SITE / "data" / "etf" / "monthly.json", encoding="utf-8"))


def path_stats(values, ppy=12):                       # engine.js pathStats
    r = [values[i + 1] / values[i] - 1 for i in range(len(values) - 1)]
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    yrs = len(r) / ppy
    return {"end": values[-1], "cagr": (values[-1] / values[0]) ** (1 / yrs) - 1,
            "vol": statistics.stdev(r) * ppy ** 0.5, "mdd": mdd}


def simulate(rets, target, mode="quarterly", band=0.05, cost_bps=10):   # engine.js simulateRebalance
    T = len(rets[0]); hold = list(target); values = [1.0]; turnover = 0.0; trades = 0
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold); w = [h / V for h in hold]; m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w))))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2
            cost = traded * 2 * cost_bps / 1e4
            V -= cost; hold = [wi * V for wi in target]; turnover += traded / (V + cost); trades += 1
        values.append(V)
    return {**path_stats(values), "turn": turnover / (T / 12), "trades": trades}


def window(names):                                    # engine.js commonWindow: final stretch where all have values
    s = len(M["months"])
    for t in range(len(M["months"]) - 1, -1, -1):
        if all(M["returns"][k][t] is not None for k in names): s = t
        else: break
    return s


# The screen default band is ±10 points; a book preset button sets ±5 points (rebalance.html:11, 46)
BAND = {"Screen default": 0.10, "Preset C": 0.05}
CASES = {"Screen default": [("KODEX200", 50), ("TIGERUS500", 30), ("KODEXNQ100", 20)],
         "Preset C": [("TIGERUS500", 20), ("TIGERDIV", 10), ("K200TR", 10), ("KTB10", 20), ("UST30H", 10),
                     ("GOLDKRX", 10), ("REITKR", 5), ("CD91", 10), ("KTB3", 5)]}
MODES = ["none", "monthly", "quarterly", "annual", "band"]
py_end = {}
for name, picks in CASES.items():
    names = [a for a, _ in picks]; tw = sum(w for _, w in picks); target = [w / tw for _, w in picks]
    s0 = window(names); rets = [M["returns"][k][s0:] for k in names]
    print(f"== {name}: {M['months'][s0]}~{M['months'][-1]} ({len(rets[0])} months), 10bp per side, band ±{BAND[name]:.0%}p")
    print("Rule | end per 1 | annual return | volatility | max drawdown (month-end) | turnover/yr | trades")
    for mode in MODES:
        r = simulate(rets, target, mode, band=BAND[name])
        py_end[(name, mode)] = r["end"]
        print(f"{mode} | {r['end']:.2f}x | {r['cagr']:+.1%} | {r['vol']:.0%} | {r['mdd']:+.0%} | {r['turn']:.0%} | {r['trades']}")
    print()

# If node exists, run the same calculation with the site's own engine.js and compare the end values
if shutil.which("node"):
    eng = (SITE / "engine" / "engine.js").resolve().as_uri()
    js = (f"import * as E from '{eng}'; import fs from 'fs';"
          "const M=JSON.parse(fs.readFileSync(process.argv[1],'utf8')), C=JSON.parse(process.argv[2]), B=JSON.parse(process.argv[3]), out={};"
          "for (const [n,p] of Object.entries(C)) { const s=p.map(([a])=>M.returns[a]), s0=E.commonWindow(s), tw=p.reduce((x,[,w])=>x+w,0);"
          " for (const m of ['none','monthly','quarterly','annual','band']) out[n+'|'+m]=E.simulateRebalance(s.map(r=>r.slice(s0)), p.map(([,w])=>w/tw), {mode:m, band:B[n], costBps:10}).end; }"
          "console.log(JSON.stringify(out));")
    res = subprocess.run(["node", "--input-type=module", "-e", js, str(SITE / "data" / "etf" / "monthly.json"),
                          json.dumps(CASES, ensure_ascii=False), json.dumps(BAND, ensure_ascii=False)], capture_output=True, text=True, encoding="utf-8")
    js_end = json.loads(res.stdout)
    gap = max(abs(js_end[f"{n}|{m}"] - py_end[(n, m)]) for n, m in py_end)
    print(f"node engine.js check: {len(js_end)} end values, largest gap {gap:.1e}")
else:
    print("node not found; engine.js check skipped")
