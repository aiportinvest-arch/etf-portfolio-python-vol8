"""Chapter 16: count the tests behind the regime outlook screen (data/etf/regime_outlook.json), compare the
'signals' with what chance would produce, then try the effective-sample rule (neff = n // h) on synthetic numbers.
"""
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set (site source root). Without it, read the output files in ch16/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
RO = json.loads((SITE / "data" / "etf" / "regime_outlook.json").read_text(encoding="utf-8"))
H = RO["horizon_trading_days"]
print("Data as of", RO["asof"], "/ horizon keys and trading days:", H, "/ walk-forward horizon:", RO["walkforward_trading_days"], "trading days")


def p_two(z):
    """Two-sided p-value from the normal distribution."""
    return math.erfc(abs(z) / math.sqrt(2))


print("\n== 1. Asset x horizon x regime tests and |z| >= 1.96 'signals'")
tests = []
for a, o in RO["assets"].items():
    for hk, st in o["stats"].items():
        for L, s in st.items():
            if s.get("n"):
                tests.append((a, int(H[hk]), L, s["n"], s["neff"], s["up"], s["base"], s["z"], s["signal"]))
sig = [t for t in tests if t[8]]
print(f"{len(tests)} tests, {len(sig)} signals; with no effect, 5% gives {0.05 * len(tests):.1f} on average")
for a, h, L, n, ne, up, base, z, _ in sorted(sig, key=lambda t: -abs(t[7]))[:8]:
    print(f"  {a:<11} h={h:>2} {L:<12} n={n:>4} neff={ne:>3} up {up:.3f} all {base:.3f} z={z:+.2f} p={p_two(z):.4f}")

print("\n== 2. The same family after Holm correction")
ps = sorted(p_two(t[7]) for t in tests)
m, run, kept = len(ps), 0.0, 0
for r, p in enumerate(ps):
    run = max(run, min(1.0, (m - r) * p))
    kept += run < 0.05
print(f"Tests still below 5%: {kept} (smallest raw p {ps[0]:.5f}, corrected {min(1.0, m * ps[0]):.4f})")

print("\n== 3. Walk-forward results (21 trading days)")
for a, o in RO["assets"].items():
    w = o["wf"]
    print(f"  {a:<11} n={w['n']:>4} neff={w['neff']:>3} hit {w['acc']:.3f} baseline {w['accB']:.3f} z={w['z']:+.2f} signal={w['signal']}")

print("\n== 4. Overlapping samples: up share 0.62 vs. 0.55 overall, n samples counted as h-day returns")
up, p0 = 0.62, 0.55
for n in (600, 6000):
    for h in (1, 5, 21, 63):
        neff = max(1, n // h)
        z = (up - p0) / math.sqrt(p0 * (1 - p0) / neff)
        print(f"  n={n:>4} h={h:>2}: effective n {neff:>4}, z = {z:.2f}  {'signal' if abs(z) >= 1.96 else 'no signal'}")
