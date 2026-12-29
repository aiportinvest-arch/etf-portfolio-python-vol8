# ch06_voltarget.py - porta maxCryptoWeight de la pantalla de objetivo de volatilidad (voltarget.html) y la compara
# Sin datos; solo biblioteca estándar. Las entradas son las de la pantalla (valores supuestos).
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
    while c <= cap + 1e-12:                                # punto de mínima volatilidad en una rejilla de 0.001
        v = weight_for(c, p)[1]
        if v < bv: bv, best = v, c
        c += 0.001
    if bv > p["tgt"]: return None, bv                       # aun la volatilidad mínima supera el objetivo
    if weight_for(cap, p)[1] <= p["tgt"]: return cap, bv
    lo, hi = best, cap
    for _ in range(60):                                    # 60 pasos de bisección
        m = (lo + hi) / 2
        if weight_for(m, p)[1] <= p["tgt"]: lo = m
        else: hi = m
    return lo, bv


BASE = dict(tgt=0.12, ev=0.62, sv=0.16, bv=0.06, ss=0.60, ces=0.30, ceb=0.05, csb=0.10)
c, minv = max_weight(BASE)
print(f"Objetivo 12%: máximo de ETF {c:.1%}, volatilidad sin ETF {weight_for(0, BASE)[1]:.1%}, "
      f"parte del riesgo del ETF {weight_for(c, BASE)[2][0]:.0%}, volatilidad mínima {minv:.2%}")
print("Peso del ETF | volatilidad del portafolio | parte del riesgo del ETF")
for x in (0, 0.01, 0.02, 0.03, 0.05, 0.10, 0.20):
    _, v, rc = weight_for(x, BASE)
    print(f"{x:.0%} | {v:.1%}{' (sobre el objetivo)' if v > BASE['tgt'] else ''} | {rc[0]:.0%}")

print("\nAl cambiar el objetivo")
for tgt in (0.08, 0.10, 0.11, 0.12, 0.14, 0.16):
    c, minv = max_weight({**BASE, "tgt": tgt})
    print(f"  objetivo {tgt:.0%}: " + (f"máximo {c:.1%}" if c is not None else f"imposible (volatilidad mínima {minv:.1%})"))

print("\nAl cambiar la volatilidad supuesta del ETF (objetivo 12%)")
for ev in (0.20, 0.30, 0.45, 0.62, 0.80):
    c, _ = max_weight({**BASE, "ev": ev})
    print(f"  volatilidad del ETF {ev:.0%}: máximo {c:.1%}, parte del riesgo {weight_for(c, {**BASE, 'ev': ev})[2][0]:.0%}")
