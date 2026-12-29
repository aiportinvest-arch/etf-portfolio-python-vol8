# ch05_frontier.py - rehace las 3,000 mezclas al azar de la frontera eficiente (frontier.html) con los mismos números
# Lee: ETF_SITE/data/etf/lab.json (series de índice, 10 principales nombres, últimos 504 días hábiles)
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea la salida guardada en ch05/out/.")
    sys.exit(2)
LB = json.load(open(Path(os.environ["ETF_SITE"]) / "data" / "etf" / "lab.json", encoding="utf-8"))
ANN, U = 252, 0xFFFFFFFF                                # la edición ETF anualiza con 252 días hábiles


def imul(a, b):                                         # Math.imul: 32 bits bajos de un producto de 32 bits
    return (a * b) & U


def rng(seed):                                          # engine2.js rng (mulberry32)
    a = seed & U
    def nxt():
        nonlocal a
        a = (a + 0x6D2B79F5) & U
        t = imul(a ^ (a >> 15), a | 1)
        t = (t ^ ((t + imul(t ^ (t >> 7), t | 61)) & U)) & U
        return ((t ^ (t >> 14)) & U) / 4294967296
    return nxt


def moments(R):                                         # engine2.js moments
    k, n = len(R), len(R[0]); m = [sum(r) / n for r in R]
    cov = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i, k):
            s = 0.0
            for t in range(n): s += (R[i][t] - m[i]) * (R[j][t] - m[j])
            cov[i][j] = cov[j][i] = s / (n - 1) * ANN
    return [x * ANN for x in m], cov


def port(w, mu, cov):                                   # engine2.js portStats
    v = sum(w[i] * w[j] * cov[i][j] for i in range(len(w)) for j in range(len(w)))
    r = sum(x * mu[i] for i, x in enumerate(w)); sd = math.sqrt(v)
    return r, sd, (r / sd if sd > 0 else 0)


def frontier(sel, per, end=0):
    """Mezclas de menor riesgo y mejor ratio en una ventana de per días que termina hace end días"""
    R = []
    for k in sel:
        c = LB["assets"][k]["c"]; c = c[:len(c) - end] if end else c
        c = c[-per - 1:]; R.append([c[i + 1] / c[i] - 1 for i in range(len(c) - 1)])
    mu, cov = moments(R); g = rng(42); pts = []
    for _ in range(3000):
        e = [-math.log(1 - g()) for _ in sel]; t = sum(e); w = [x / t for x in e]
        pts.append((w, *port(w, mu, cov)))
    mv = min(pts, key=lambda p: p[2]); ms = max(pts, key=lambda p: p[3])
    return mv, ms


def rc(w, sel, per):                                    # engine.js riskContrib (mezcla de menor riesgo)
    R = [[c[i + 1] / c[i] - 1 for i in range(len(c) - 1)] for c in (LB["assets"][k]["c"][-per - 1:] for k in sel)]
    cov = moments(R)[1]; s = [sum(w[j] * cov[i][j] for j in range(len(w))) for i in range(len(w))]
    v = sum(w[i] * s[i] for i in range(len(w))); return [w[i] * s[i] / v for i in range(len(w))]


SEL = ["KODEX200", "TIGERUS500", "KODEXGOLD", "KODEXUSD"]
fmt = lambda w: " / ".join(f"{x:.0%}" for x in w)
print("Nombres:", ", ".join(SEL), "| longitud de las series:", {k: len(LB["assets"][k]["c"]) for k in SEL})
mv, ms = frontier(SEL, ANN)
print(f"Menor riesgo (1 año): pesos {fmt(mv[0])}, rendimiento {mv[1]:+.1%}, volatilidad {mv[2]:.1%}, ratio {mv[3]:.2f}")
print(f"  Partes del riesgo {fmt(rc(mv[0], SEL, ANN))}")
print(f"Mejor ratio (1 año): pesos {fmt(ms[0])}, rendimiento {ms[1]:+.1%}, volatilidad {ms[2]:.1%}, ratio {ms[3]:.2f}")

per2 = 2 * ANN                                          # condición de frontier.html:35, c.length > per + 1
ok = [k for k in SEL if len(LB["assets"][k]["c"]) > per2 + 1]
print(f"\nNombres que cumplen la condición de 2 años (={per2} días): {ok if ok else 'ninguno'} -> con menos de dos, solo hay un aviso")

print("\nAl mover el final de la ventana (misma longitud de 252 días)")
for end in (0, 21, 63, 126, 189, 251):
    mv, ms = frontier(SEL, ANN, end)
    print(f"  termina hace {end:>3} días: menor riesgo {fmt(mv[0])} | mejor ratio {fmt(ms[0])} (ratio {ms[3]:.2f})")
