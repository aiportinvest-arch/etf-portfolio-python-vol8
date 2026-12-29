"""Ch 23: port the daily replay of panel 01 of the spread-buying screen (tsCompute in app/dca.html) and compute
the end amounts of lump-sum and spread buying
for the start month the screen picks first and for every start month.
Input: ETF_SITE/data/etf/lab.json (last 504 trading days, indexed to 100 at the first value)"""
import json, os, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the output files in ch23/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
LB = json.loads((SITE / "data" / "etf" / "lab.json").read_text(encoding="utf-8"))
ANN = 252
tdn = lambda n: max(1, round(n * ANN / 365))  # calendar days -> trading days


def series(k):
    a = LB["assets"][k]
    return LB["dates"][a["start"]:a["start"] + len(a["c"])], a["c"]


def month_starts(dates):
    N = len(dates)
    return [i for i in range(N - tdn(45)) if i == 0 or dates[i][:7] != dates[i - 1][:7]]


def ts_compute(c, s, H, amt):
    N = len(c); u0 = amt / c[s]
    buys = [s + tdn(30) * k for k in range(H) if s + tdn(30) * k <= N - 1]
    units = invested = 0.0; bi = 0; lump = dca = None
    for q in range(s, N):
        while bi < len(buys) and buys[bi] <= q:
            units += (amt / H) / c[buys[bi]]; invested += amt / H; bi += 1
        lump = u0 * c[q]; dca = units * c[q] + (amt - invested)
    return lump, dca, len(buys)


AMT, H = 12000, 12
print(f"Data {LB['dates'][0]} to {LB['dates'][-1]} ({len(LB['dates'])} trading days); buy every tdn(30) = {tdn(30)} days")
for k in ("TIGERUS500", "KODEX200"):
    dates, c = series(k)
    MS = month_starts(dates)
    target = len(c) - ANN - 1
    first = min(MS, key=lambda x: abs(x - target))  # the start month the screen picks first
    lump, dca, nb = ts_compute(c, first, H, AMT)
    print(f"\n[{k}] {len(MS)} start months. Screen default {dates[first]}: lump {lump:,.0f}, spread {dca:,.0f}, buys {nb}/{H}")
    rows = [(dates[s],) + ts_compute(c, s, H, AMT) for s in MS]
    full = [r for r in rows if r[3] == H]
    win = sum(r[2] > r[1] for r in rows)
    print(f"  All start months: spread ahead in {win}/{len(rows)} ({win / len(rows):.0%}); all 12 buys made in {len(full)}")
    worst = min(rows, key=lambda r: r[1])
    best = max(rows, key=lambda r: r[1])
    print(f"  Worst start for lump sum {worst[0]}: lump {worst[1]:,.0f}, spread {worst[2]:,.0f} (buys {worst[3]})")
    print(f"  Best start for lump sum {best[0]}: lump {best[1]:,.0f}, spread {best[2]:,.0f} (buys {best[3]})")
    print("  By start month, first 6 (lump/spread): " + "; ".join(f"{d} {l:,.0f}/{p:,.0f}" for d, l, p, _ in rows[:6]))
