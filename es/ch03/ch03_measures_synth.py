"""Capítulo 3, práctica 1: medir a la vez profundidad, duración, días malos y CER (datos sintéticos, numpy).
Rendimientos diarios inventados de acciones y bonos (8 años, correlación rho), con rebalanceo diario para simplificar. No es rendimiento real."""
import numpy as np

ANN, YEARS, RHO = 252, 8, -0.2


def make_returns(seed=27, rho=RHO):
    rng = np.random.default_rng(seed)
    n = ANN * YEARS
    z1, z2 = rng.standard_normal(n), rng.standard_normal(n)
    z2 = rho * z1 + np.sqrt(1 - rho ** 2) * z2
    eq = 0.07 / ANN + 0.17 / np.sqrt(ANN) * z1
    bd = 0.03 / ANN + 0.05 / np.sqrt(ANN) * z2
    eq[900:930] -= 0.006                      # insertar un desplome de 30 días
    bd[1300:1550] -= 0.0006                   # un descenso largo en bonos
    return eq, bd


def measures(r):
    nav = np.concatenate([[1.0], np.cumprod(1 + r)])
    dd = nav / np.maximum.accumulate(nav) - 1
    m = nav[::21]                                       # un punto cada 21 días = sustituto de fin de mes
    mdd_m = (m / np.maximum.accumulate(m) - 1).min()
    under = longest = 0                                 # longestUnderDays de metrics en engine2.js
    pk = 1.0
    for v in nav:
        if v >= pk:
            pk, under = v, 0
        else:
            under += 1
            longest = max(longest, under)
    q95 = np.quantile(r, 0.05)                          # var95 y cvar95 de derive_etf.py
    cvar = r[r <= q95].mean()
    mr = m[1:] / m[:-1] - 1                             # CER de window_metrics en engine_v2.py
    cer = (mr.mean() - 1.5 * mr.var(ddof=1)) * 12
    ann = nav[-1] ** (ANN / len(r)) - 1
    return ann, dd.min(), mdd_m, longest, q95, cvar, cer


def table(rho):
    eq, bd = make_returns(rho=rho)
    print(f"Correlación {rho:+.1f}")
    print("Acciones  anual  MDDdía  MDDmes  bajo pico  VaR95  CVaR95   CER")
    for w in (1.0, 0.8, 0.7, 0.5):
        a, d, m, L, v, c, cer = measures(w * eq + (1 - w) * bd)
        print(f"  {w:4.0%}   {a:6.1%} {d:7.1%} {m:7.1%} {L:7d}  {v:7.2%} {c:7.2%} {cer:6.1%}")


table(RHO)
print()
table(0.3)

# Como seguro: bajar 80% de acciones a 70% o 50%; prima (CER cedido) y cobertura (parte de la caída eliminada)
eq, bd = make_returns()
base = measures(0.8 * eq + 0.2 * bd)
print("\nFrente a 80% acciones    prima (dif. CER, pt)   cobertura (1 - razón de caídas)")
for w in (0.7, 0.5):
    x = measures(w * eq + (1 - w) * bd)
    print(f"  acciones a {w:.0%}      {(base[6] - x[6]) * 100:+6.2f}          {1 - x[1] / base[1]:6.1%}")
