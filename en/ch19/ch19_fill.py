"""Chapter 19: 'new money goes to the short slot' - restore weights with contributions only (synthetic data, not performance).
Monthly saving into the four parts of all-weather A (stock core 60, 10y KTB 12, gold 8, regime satellite 20).
Standard library only. Random seed 19. Usage: python ch19_fill.py
"""
import random

CELLS = ["Stock core", "KTB 10y", "Gold", "Satellite"]
TARGET = [0.60, 0.12, 0.08, 0.20]
MU = [0.008, 0.003, 0.005, 0.010]          # assumed monthly mean return
SD = [0.045, 0.020, 0.040, 0.070]          # assumed monthly volatility
BAND = 0.05


def simulate(start, monthly, months=36, seed=19):
    rnd = random.Random(seed)
    hold = [start * t for t in TARGET]
    worst, over = 0.0, 0
    for _ in range(months):
        z = rnd.gauss(0, 1)                                    # common shock (stock parts move together)
        r = [MU[0] + SD[0] * z, MU[1] + SD[1] * rnd.gauss(0, 1),
             MU[2] + SD[2] * rnd.gauss(0, 1), MU[3] + SD[3] * (0.8 * z + 0.6 * rnd.gauss(0, 1))]
        hold = [h * (1 + x) for h, x in zip(hold, r)]
        total = sum(hold) + monthly
        gap = [max(0.0, t * total - h) for t, h in zip(TARGET, hold)]   # amount short of target
        g = sum(gap)
        add = [monthly * x / g for x in gap] if g > 0 else [monthly * t for t in TARGET]
        hold = [h + a for h, a in zip(hold, add)]
        w = [h / sum(hold) for h in hold]
        dev = max(abs(a - b) for a, b in zip(w, TARGET))
        worst = max(worst, dev)
        over += dev > BAND
    return hold, worst, over


for start in (10_000_000, 100_000_000):
    hold, worst, over = simulate(start, 500_000)
    tot = sum(hold)
    print(f"Start KRW {start / 1e6:,.0f}M, KRW 0.5M a month, 36 months, never sell")
    for c, t, h in zip(CELLS, TARGET, hold):
        print(f"  {c:<11} target {t * 100:3.0f}%  after 36m {h / tot * 100:5.1f}%  KRW {h / 1e6:6.2f}M")
    print(f"  largest slot drift over 36 months {worst * 100:.1f} pp, months outside the {BAND * 100:.0f} pp band: {over}\n")
