"""Chapter 1, hands-on 1: drawdown episodes and the month-end illusion (synthetic data, standard library only).
Prices are a made-up path with a fixed random seed. They are not the performance of any real ETF."""
import math
import random


def make_path(seed=3, years=7, crash_at=1010, crash_len=23):
    """252 trading days a year. A crash of crash_len days from day crash_at, then a 30-day rebound."""
    rnd = random.Random(seed)
    c, x = [], 100.0
    for i in range(252 * years):
        mu, sd = 0.0004, 0.007
        if crash_at <= i < crash_at + crash_len:
            mu, sd = -0.30 / crash_len, 0.02
        elif crash_at + crash_len <= i < crash_at + crash_len + 30:
            mu = 0.009
        x *= math.exp(rnd.gauss(mu, sd))
        c.append(x)
    return c


def drawdown(c):
    peak, dd = c[0], []
    for v in c:
        peak = max(peak, v)
        dd.append(v / peak - 1)
    return dd


def episodes(close, k=5):
    """episodes from derive_etf.py moved onto lists (day counts = row counts = trading days)."""
    dd, eps, i, n = drawdown(close), [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s = i - 1
            j = i
            while j < n and dd[j] < 0:
                j += 1
            t = min(range(i, j), key=lambda m: dd[m])
            eps.append({"depth": dd[t], "to_trough_days": t - s,
                        "recovery_days": (j - t) if j < n else None,
                        "days_under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    eps.sort(key=lambda e: e["depth"])
    return eps[:k]


def month_end(c, phase, step=21):
    """Keep one point every 21 trading days starting at day phase (a stand-in for month-end values)."""
    return c[phase::step]


def gaps(c):
    """Move the month-end point through all positions (phase 0-20): month-end minus daily drawdown (points)."""
    d = min(drawdown(c))
    g = [(min(drawdown(month_end(c, ph))) - d) * 100 for ph in range(21)]
    return d, min(g), sum(g) / len(g), max(g)


def fmt(x):
    return "not yet" if x is None else str(x)


path = make_path()
d, lo, avg, hi = gaps(path)
print(f"Daily maximum drawdown {d:.1%}")
print(f"21 month-end positions: month-end is shallower by min {lo:.1f} pt, mean {avg:.1f} pt, max {hi:.1f} pt")
print("rank  depth  to low  recovery under water")
for r, e in enumerate(episodes(path), 1):
    print(f"{r:>3} {e['depth']:7.1%} {e['to_trough_days']:7d} {fmt(e['recovery_days']):>8} {e['days_under']:5d}")

print("\nBy crash length (same seed), how much shallower month-end is: min/mean/max points")
for L in (5, 23, 60, 120):
    d, lo, avg, hi = gaps(make_path(crash_len=L))
    print(f"crash {L:>3} days: daily {d:6.1%}  {lo:4.1f} / {avg:4.1f} / {hi:4.1f}")

print("\nGain needed to win back a drawdown")
for x in (-0.10, -0.20, -0.25, -0.36, -0.47, -0.50):
    print(f"{x:5.0%} -> +{1 / (1 + x) - 1:.1%}")
