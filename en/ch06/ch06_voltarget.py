# ch06_voltarget.py - port maxCryptoWeight of the volatility target screen (voltarget.html) and match the screen
# No data; standard library only. Inputs are the screen defaults (assumed values).
import math


def cov_from(vols, corr):                                  # engine.js covFrom
    return [[vi * vj * corr[i][j] for j, vj in enumerate(vols)] for i, vi in enumerate(vols)]


def port_vol(w, cov):                                      # engine.js portVol
    return math.sqrt(max(0.0, sum(w[i] * w[j] * cov[i][j] for i in range(len(w)) for j in range(len(w)))))


def risk_contrib(w, cov):                                  # engine.js riskContrib
    s = [sum(wj * cov[i][j] for j, wj in enumerate(w)) for i in range(len(w))]
    v = sum(wi * s[i] for i, wi in enumerate(w))
    return [wi * s[i] / v if v > 0 else 0 for i, wi in enumerate(w)]


def weight_for(c, p):                                      # engine.js cryptoWeightFor
    t = 1 - c; w = [c, t * p["ss"], t * (1 - p["ss"])]
    cov = cov_from([p["ev"], p["sv"], p["bv"]],
                   [[1, p["ces"], p["ceb"]], [p["ces"], 1, p["csb"]], [p["ceb"], p["csb"], 1]])
    return w, port_vol(w, cov), risk_contrib(w, cov)


def max_weight(p, cap=1.0):                                # engine.js maxCryptoWeight
    best, bv, c = 0.0, math.inf, 0.0
    while c <= cap + 1e-12:                                # minimum-volatility point on a 0.001 grid
        v = weight_for(c, p)[1]
        if v < bv: bv, best = v, c
        c += 0.001
    if bv > p["tgt"]: return None, bv                       # even the minimum volatility exceeds the target
    if weight_for(cap, p)[1] <= p["tgt"]: return cap, bv
    lo, hi = best, cap
    for _ in range(60):                                    # 60 bisection steps
        m = (lo + hi) / 2
        if weight_for(m, p)[1] <= p["tgt"]: lo = m
        else: hi = m
    return lo, bv


BASE = dict(tgt=0.12, ev=0.62, sv=0.16, bv=0.06, ss=0.60, ces=0.30, ceb=0.05, csb=0.10)
c, minv = max_weight(BASE)
print(f"Target 12%: largest ETF share {c:.1%}, volatility with no ETF {weight_for(0, BASE)[1]:.1%}, "
      f"ETF risk share then {weight_for(c, BASE)[2][0]:.0%}, minimum volatility {minv:.2%}")
print("ETF share | portfolio volatility | ETF risk share")
for x in (0, 0.01, 0.02, 0.03, 0.05, 0.10, 0.20):
    _, v, rc = weight_for(x, BASE)
    print(f"{x:.0%} | {v:.1%}{' (over target)' if v > BASE['tgt'] else ''} | {rc[0]:.0%}")

print("\nChanging the target")
for tgt in (0.08, 0.10, 0.11, 0.12, 0.14, 0.16):
    c, minv = max_weight({**BASE, "tgt": tgt})
    print(f"  target {tgt:.0%}: " + (f"max {c:.1%}" if c is not None else f"not possible (minimum volatility {minv:.1%})"))

print("\nChanging the assumed ETF volatility (target 12%)")
for ev in (0.20, 0.30, 0.45, 0.62, 0.80):
    c, _ = max_weight({**BASE, "ev": ev})
    print(f"  ETF volatility {ev:.0%}: max {c:.1%}, risk share then {weight_for(c, {**BASE, 'ev': ev})[2][0]:.0%}")
