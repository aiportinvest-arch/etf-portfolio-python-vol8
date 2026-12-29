"""Chapter 17: slot size vs. risk size. Risk contributions under synthetic assumptions (not real data).
Same formula as riskContrib in the site's engine.js: RC_i = w_i (Sw)_i / var.
Standard library only. Usage: python ch17_riskshare.py
"""
import math

CELLS = ["Stock", "LongBd", "MidBd", "InfBd", "Gold", "Cmdty", "Cash"]
VOL = [0.16, 0.08, 0.03, 0.07, 0.15, 0.25, 0.005]       # assumed annual volatility
CORR = [  # assumed correlations (symmetric)
    [1.00, -0.20, -0.10, 0.10, 0.05, 0.35, 0.00],
    [-0.20, 1.00, 0.80, 0.50, 0.20, -0.10, 0.10],
    [-0.10, 0.80, 1.00, 0.50, 0.15, -0.05, 0.20],
    [0.10, 0.50, 0.50, 1.00, 0.35, 0.25, 0.05],
    [0.05, 0.20, 0.15, 0.35, 1.00, 0.25, 0.00],
    [0.35, -0.10, -0.05, 0.25, 0.25, 1.00, 0.00],
    [0.00, 0.10, 0.20, 0.05, 0.00, 0.00, 1.00]]
COV = [[VOL[i] * VOL[j] * CORR[i][j] for j in range(7)] for i in range(7)]


def risk_contrib(w):
    s = [sum(w[j] * COV[i][j] for j in range(7)) for i in range(7)]
    v = sum(w[i] * s[i] for i in range(7))
    return [w[i] * s[i] / v for i in range(7)], math.sqrt(v)


def risk_parity(iters=500):
    """Weights that equalize risk contributions of the six non-cash slots (simple fixed-point iteration)."""
    w = [1 / 6] * 6 + [0.0]
    for _ in range(iters):
        rc, _ = risk_contrib(w)
        w = [w[i] * (1 / 6 / rc[i]) ** 0.5 for i in range(6)] + [0.0]
        t = sum(w)
        w = [x / t for x in w]
    return w


MIXES = {
    "Classic 5": [0.30, 0.40, 0.15, 0.00, 0.075, 0.075, 0.00],
    "Classic 7": [0.30, 0.25, 0.15, 0.10, 0.075, 0.075, 0.05],
    "A plan (on)": [0.80, 0.12, 0.00, 0.00, 0.08, 0.00, 0.00],
    "C (REIT=stk)": [0.45, 0.30, 0.05, 0.00, 0.10, 0.00, 0.10],
}
MIXES["Risk parity"] = risk_parity()

print("Slot weights -> risk contributions (%, synthetic assumptions)")
print("mix".ljust(20) + "".join(c.rjust(7) for c in CELLS) + "  vol")
for name, w in MIXES.items():
    rc, vol = risk_contrib(w)
    print((name + " wgt").ljust(20) + "".join(f"{x * 100:7.1f}" for x in w))
    print((name + " risk").ljust(20) + "".join(f"{x * 100:7.1f}" for x in rc) + f"  {vol * 100:5.2f}%")
w5 = MIXES["Classic 5"]
rc5, _ = risk_contrib(w5)
print(f"\nClassic 5: stocks weight {w5[0] * 100:.0f}% -> risk share {rc5[0] * 100:.1f}%, "
      f"long bonds weight {w5[1] * 100:.0f}% -> risk share {rc5[1] * 100:.1f}%")
