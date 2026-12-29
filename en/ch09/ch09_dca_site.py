"""Chapter 9: port dcaVsLump (engine/engine.js) of the spread-buying screen (app/dca.html) to Python and compare
lump sum and spread buying for every start month, using the site's monthly returns (data/etf/monthly.json).
Environment variable ETF_SITE = site source root."""
import json
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the output files in ch09/out/.")
    sys.exit(2)
M = json.loads((Path(os.environ["ETF_SITE"]) / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))


def quantile(a, q):                          # engine.js quantile (linear interpolation)
    s = sorted(a)
    p = (len(s) - 1) * q
    i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def dca_vs_lump(r, H):
    out = []
    for s in range(len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H                      # 1/H goes in at the start of each month; idle money earns 0
            lump *= 1 + r[s + k]
            dca *= 1 + r[s + k]
        out.append((s, lump, dca))
    return out


def start_of(r):                              # commonWindow([r])
    s = len(r)
    for t in range(len(r) - 1, -1, -1):
        if r[t] is None:
            break
        s = t
    return s


AMT = 12_000_000
for asset in ("TIGERUS500", "KODEX200", "KODEXGOLD", "KTB10"):
    raw = M["returns"][asset]
    s0 = start_of(raw)
    r = raw[s0:]
    print(f"\n{asset}: {M['months'][s0]}~{M['months'][-1]} ({len(r)} months), total KRW {AMT:,}")
    print("  spread   starts  spread ahead   lump median  spread median   lump p10     spread p10")
    for H in (6, 12, 24):
        w = dca_vs_lump(r, H)
        L, D = [x[1] for x in w], [x[2] for x in w]
        win = sum(d > l for _, l, d in w) / len(w)
        print(f"  {H:3d} mo   {len(w):5d}   {win:8.0%}      {AMT * quantile(L, .5):12,.0f} {AMT * quantile(D, .5):12,.0f}"
              f" {AMT * quantile(L, .1):12,.0f} {AMT * quantile(D, .1):12,.0f}")

r = M["returns"]["TIGERUS500"]
r = r[start_of(r):]
w = dca_vs_lump(r, 12)
lose = [(M["months"][start_of(M["returns"]["TIGERUS500"]) + s], l, d) for s, l, d in w if d > l]
print("\nTIGERUS500, 12 months: start months where spreading came out ahead")
for m, l, d in lose:
    print(f"  {m}  lump {l:.3f}x  spread {d:.3f}x")
gap = sorted((d - l) for _, l, d in w)
print(f"Spread - lump (multiple): min {gap[0]:+.3f}, median {quantile(gap, .5):+.3f}, max {gap[-1]:+.3f}")
