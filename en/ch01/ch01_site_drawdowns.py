"""Chapter 1, hands-on 2: reread the drawdown files the site publishes, with the screen's own rules.
Reads data/etf/risk.json, drawdowns.json, underwater.json (derived statistics, no prices)."""
import json
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (site source root) is not set. Without the source, read the saved output in ch01/out/.")
    sys.exit(2)
D = Path(os.environ["ETF_SITE"]) / "data" / "etf"
load = lambda n: json.loads((D / f"{n}.json").read_text(encoding="utf-8"))
risk, dd, uw = load("risk"), load("drawdowns"), load("underwater")
print("Data as of", risk["asof"], "/ number of assets", len(risk["assets"]))


def quantile(a, q):  # same linear interpolation as quantile in engine/engine.js
    s = sorted(a)
    p = (len(s) - 1) * q
    i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


for k in ("KODEX200", "TIGERUS500", "KODEXNQ100"):
    A, E = risk["assets"][k], dd["assets"][k]
    k3 = max(e["days_under"] for e in E)  # 'Longest time below a peak' in drawdown.html
    print(f"\n[{k}] max drawdown {A['mdd']:.1%}  from peak now {A['cur_dd']:.1%}  longest under water {k3} days")
    for e in E:
        rec = e["recovery_days"] if e["recovery_days"] is not None else "not yet"
        print(f"  {e['peak']} -> {e['trough']} {e['depth']:6.1%}  to low {e['to_trough_days']:4d}  low to recovery {rec}  under water {e['days_under']}")

# Recovery-time distribution: as drawdown.html, only the top-5 episodes at -30% or deeper; calendar days -> trading days
ANN = 252
tdn = lambda n: max(1, round(n * ANN / 365))
eps = [e for k in dd["assets"] for e in dd["assets"][k] if e["depth"] <= -0.3]
rec = [e["recovery_days"] for e in eps if e["recovery_days"] is not None]
edges = [(0, 90), (90, 180), (180, 365), (365, 730), (730, 1460), (1460, None)]
labels = ["< 3m", "3-6m", "6-12m", "1-2y", "2-4y", "> 4y"]
print(f"\n{len(eps)} episodes of -30% or deeper, not recovered {1 - len(rec) / len(eps):.0%}, median of recovered {round(quantile(rec, 0.5))} trading days")
for (a, b), lab in zip(edges, labels):
    lo, hi = tdn(a), (10 ** 9 if b is None else tdn(b))
    n = sum(lo <= x < hi for x in rec)
    print(f"  {lab:>6} [{lo:>4}, {'end' if b is None else hi:>4}) trading days: {n / len(eps):4.0%}")

# Bottom of the one-point-a-week curve versus daily max drawdown: does thinning miss the bottom?
print("\nAssets whose weekly curve looks shallower than the daily max drawdown (0.5 pt or more)")
miss = 0
for k, s in uw["series"].items():
    w = min(x for x in s if x is not None)
    gap = (w - risk["assets"][k]["mdd"]) * 100
    if gap >= 0.5:
        miss += 1
        print(f"  {k:<14} daily {risk['assets'][k]['mdd']:6.1%}  weekly {w:6.1%}  gap {gap:.1f} pt")
print(f"  {miss} of {len(uw['series'])}, weekly dates {len(uw['dates'])}")
