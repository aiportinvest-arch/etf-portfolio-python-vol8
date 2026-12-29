# ch04_corr_rates.py - read the correlation matrices, rate sensitivity and risk statistics saved by the site and match the screens
# Reads: ETF_SITE/data/etf/corr.json, risk.json, ETF_SITE/data/bond/curve.json
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the saved output in ch04/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda *p: json.load(open(SITE.joinpath("data", *p), encoding="utf-8"))
C, RISK, CURVE = load("etf", "corr.json"), load("etf", "risk.json"), load("bond", "curve.json")

# 1) The two numbers on the correlation screen (corr.html): mean and minimum of the upper triangle
names = C["assets"]
for key, label in (("m90", "63 days"), ("m365", "252 days")):
    m = C[key]
    pairs = [(m[i][j], names[i], names[j]) for i in range(len(names))
             for j in range(i + 1, len(names)) if m[i][j] is not None]
    avg = sum(p[0] for p in pairs) / len(pairs)
    lo = min(pairs)
    print(f"[{label}] {len(pairs)} pairs, mean {avg:.2f}, lowest pair {lo[0]:.2f} ({lo[1]}-{lo[2]})")

ix = {a: k for k, a in enumerate(names)}
print("\n252-day correlation (63-day value)")
for a, b in [("TIGERUS500", "KODEXNQ100"), ("KODEX200", "TIGER200"), ("KODEX200", "KODEXUSD"),
             ("KODEX200", "KODEXGOLD"), ("KODEX200", "KTB10"), ("TIGERUS500", "KODEXUSD")]:
    print(f"  {a}-{b}: {C['m365'][ix[a]][ix[b]]:+.2f} ({C['m90'][ix[a]][ix[b]]:+.2f})")

# 2) Rate shock screen (bnd_rate_shock.html): price proxy change = -D x dy (no convexity)
print("\nMaturity | duration | +100bp | largest 63-day rise | price proxy then | date")
for x in CURVE["tenors"]:
    d, ch = CURVE["duration"][str(x)], CURVE["change"][str(x)]
    rise = ch["worst_rise63_bp"]
    print(f"{x}Y | {d} | {-d * 0.01:+.1%} | +{rise:.0f}bp | {-d * rise / 1e4:+.1%} | {ch['worst_rise63_date']}")

# 3) Recompute the defaults of the cross-asset portfolio screen (portfolio.html)
pool = C["assets_all"]
picks = [("KODEX200", 0.03), ("TIGERUS500", 0.015), ("KODEXNQ100", 0.005)]
w = [p[1] for p in picks] + [0.55, 0.40]
vols = [RISK["assets"][a]["vol365"] for a, _ in picks] + [0.16, 0.06]
n = len(picks)


def corr(i, j):
    if i == j:
        return 1.0
    if i < n and j < n:
        return C["m365_all"][pool.index(picks[i][0])][pool.index(picks[j][0])]
    if i < n or j < n:
        return 0.3 if (i == n or j == n) else 0.05   # ETF-stocks 0.3, ETF-bonds 0.05
    return 0.1                                       # stocks-bonds 0.1


k = len(w)
cov = [[vols[i] * vols[j] * corr(i, j) for j in range(k)] for i in range(k)]
s = [sum(w[j] * cov[i][j] for j in range(k)) for i in range(k)]
var = sum(w[i] * s[i] for i in range(k))
rc = [w[i] * s[i] / var for i in range(k)]
stress = sum(wt * RISK["assets"][a]["worst_week"] for a, wt in picks)
print("\nPortfolio defaults: ETF weight {:.1%}, volatility {:.1%}, ETF risk share {:.0%}".format(
    sum(w[:n]), math.sqrt(var), sum(rc[:n])))
for (lab, r) in zip([a for a, _ in picks] + ["Stocks", "Bonds"], rc):
    print(f"  Risk share {lab}: {r:.0%}")
print(f"  Stress (on KRW 100 million): {1e8 * stress:,.0f} KRW, ETF volatility (252d) " +
      ", ".join(f"{a} {RISK['assets'][a]['vol365']:.0%}" for a, _ in picks))
