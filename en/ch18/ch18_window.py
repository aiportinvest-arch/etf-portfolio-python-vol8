"""Chapter 18: trimming (the site's commonWindow) vs. splicing (the book's stand-in). Synthetic example,
not real performance. Standard library only. Random seed 18. Usage: python ch18_window.py
"""
import math, random

random.seed(18)
MONTHS = [f"{y}-{m:02d}" for y in range(2013, 2027) for m in range(1, 13)][:166]   # 2013-01 to 2026-10
T = len(MONTHS)


def common_window(series):
    """Port of engine.js commonWindow: start of the last unbroken stretch where every series has a value."""
    s = T
    for t in range(T - 1, -1, -1):
        if all(x[t] is not None for x in series):
            s = t
        else:
            break
    return s


# three virtual instruments with different listing months (None before listing)
listing = {"equity": "2013-01", "gold": "2020-08", "late-listed commodity": "2023-07"}
truth = [random.gauss(0.006, 0.05) for _ in range(T)]          # true monthly return of the commodity series (whole span)
series = {}
for name, first in listing.items():
    i0 = MONTHS.index(first)
    base = truth if name.startswith("late") else [random.gauss(0.007, 0.04) for _ in range(T)]
    series[name] = [None] * i0 + base[i0:]
s0 = common_window(list(series.values()))
print(f"Common window: {MONTHS[s0]} to {MONTHS[-1]}, {T - s0} months (set by the latest listing)")

# splicing: before listing use a stand-in (truth + noise with a slightly higher mean)
BIAS = 0.0015                                                  # assumption: the stand-in runs 0.15% a month high
proxy = [x + random.gauss(BIAS, 0.006) for x in truth]
i0 = MONTHS.index(listing["late-listed commodity"])
ov = range(i0, T - 4)                                          # validate on the 36 overlapping months after listing
pv = [proxy[t] for t in ov]; rv = [truth[t] for t in ov]
n = len(pv)
mp, mr = sum(pv) / n, sum(rv) / n
diff = [a - b for a, b in zip(pv, rv)]
md = sum(diff) / n
te = math.sqrt(sum((d - md) ** 2 for d in diff) / (n - 1)) * math.sqrt(12)
cov = sum((a - mp) * (b - mr) for a, b in zip(pv, rv)) / (n - 1)
sp = math.sqrt(sum((a - mp) ** 2 for a in pv) / (n - 1)); sr = math.sqrt(sum((b - mr) ** 2 for b in rv) / (n - 1))
ann = lambda xs: math.prod(1 + x for x in xs) ** (12 / len(xs)) - 1
print(f"Overlap {n} months: stand-in {ann(pv) * 100:.2f}% a year, real {ann(rv) * 100:.2f}%, "
      f"gap {(ann(pv) - ann(rv)) * 100:+.2f} pts, tracking error {te * 100:.2f}%, corr {cov / (sp * sr):.3f}")

# how far the pre-listing cumulative return moves if 2.1 points a year are taken off the stand-in
pre = proxy[:i0]
for cut in (0.0, 0.021):
    adj = [x - cut / 12 for x in pre]
    print(f"Cumulative over {len(pre)} pre-listing months ({cut * 100:.1f} pts a year removed): {(math.prod(1 + x for x in adj) - 1) * 100:6.1f}%")
print(f"True cumulative over the same months: {(math.prod(1 + x for x in truth[:i0]) - 1) * 100:6.1f}%")
