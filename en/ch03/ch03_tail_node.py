"""Chapter 3, hands-on 3: rewrite the overlapping multi-day tail (tail) in Python and match it with the screen
engine engine2.js called from node. Reads data/etf/lab.json (index, window start = 100), risk.json, engine2.js"""
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (site source root) is not set. Without the source, read the saved output in ch03/out/.")
    sys.exit(2)
S = Path(os.environ["ETF_SITE"])
lab = json.loads((S / "data/etf/lab.json").read_text(encoding="utf-8"))
risk = json.loads((S / "data/etf/risk.json").read_text(encoding="utf-8"))
K, H, Q, ANN = "KODEX200", 21, 0.95, 252
c_all = lab["assets"][K]["c"]
dates = lab["dates"][lab["assets"][K]["start"]:]
c = c_all[-ANN - 1:-1]          # same sample as volcone.html: latest 252 values up to the day before the last


def quantile(a, q):              # linear-interpolation quantile of engine.js
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def tail(c, h, q):
    lr = [math.log(c[i + 1] / c[i]) for i in range(len(c) - 1)]
    s = [math.expm1(sum(lr[i - h + 1:i + 1])) for i in range(h - 1, len(lr))]
    v = quantile(s, 1 - q); bad = [x for x in s if x <= v]
    m, sd = statistics.mean(s), statistics.stdev(s)
    z = statistics.NormalDist().inv_cdf(1 - q)
    return {"n": len(s), "var": v, "cvar": statistics.mean(bad), "exceed": len(bad), "normalVar": m + sd * z, "worst": min(s)}


py = tail(c, H, Q)
print(f"{K}: sample of {len(c)} values ({dates[-ANN - 1]} ~ {dates[-2]}), {py['n']} overlapping {H}-day windows")
JS = """
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const [eng, labPath, k, h, q, ann] = process.argv.slice(1);
const X = await import(pathToFileURL(eng).href);
X.CFG.ann = +ann; X.CFG.wins = [5, 10, 21, 63, 126, 252];
const c = JSON.parse(readFileSync(labPath, "utf8")).assets[k].c;
const w = c.slice(-(+ann) - 1, -1);
const t = X.tail(w, +h, +q), cone = X.volCone(c).find(r => r.n === 21);
console.log(JSON.stringify({ tail: t, cone21: cone }));
"""
out = subprocess.run(["node", "--input-type=module", "-e", JS, str(S / "engine/engine2.js"), str(S / "data/etf/lab.json"),
                      K, str(H), str(Q), str(ANN)], capture_output=True, text=True, check=True)
js = json.loads(out.stdout)
print("item        Python     engine2.js(node)")
for k in ("var", "cvar", "normalVar", "worst"):
    print(f"  {k:<9} {py[k]:8.2%}   {js['tail'][k]:8.2%}")
print(f"  exceedances  {py['exceed']} / {py['n']}   {js['tail']['exceed']} / {js['tail']['n']}")
print(f"  ratio of actual VaR to normal-curve VaR {py['var'] / py['normalVar']:.2f}")
cn = js["cone21"]
print(f"\nVolatility cone, 21-day row: 5% {cn['q'][0]:.0%}, 50% {cn['q'][2]:.0%}, 95% {cn['q'][4]:.0%},"
      f" now {cn['now']:.0%}, share of history below now {cn['rank']:.0%}")

A = risk["assets"][K]
print(f"\nOne-day measures (risk.json, whole listed history): VaR95 {A['var95']:.2%}, CVaR95 {A['cvar95']:.2%},"
      f" VaR99 {A['var99']:.2%}, worst day {A['worst_day']:.2%} ({A['worst_day_date']}), worst week {A['worst_week']:.2%}")
for h in (1, 5, 21, 63):
    t = tail(c, h, Q)
    print(f"  {h:>2}-day VaR95 {t['var']:7.1%}  CVaR95 {t['cvar']:7.1%}  normal curve {t['normalVar']:7.1%}  worst {t['worst']:7.1%}")
