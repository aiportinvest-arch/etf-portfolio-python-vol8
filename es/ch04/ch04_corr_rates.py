# ch04_corr_rates.py - leer las matrices de correlación, la sensibilidad a tasas y las estadísticas de riesgo del sitio y cotejar pantallas
# Lee: ETF_SITE/data/etf/corr.json, risk.json, ETF_SITE/data/bond/curve.json
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea la salida guardada en ch04/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda *p: json.load(open(SITE.joinpath("data", *p), encoding="utf-8"))
C, RISK, CURVE = load("etf", "corr.json"), load("etf", "risk.json"), load("bond", "curve.json")

# 1) Los dos números de la pantalla de correlación (corr.html): media y mínimo del triángulo superior
names = C["assets"]
for key, label in (("m90", "63 días"), ("m365", "252 días")):
    m = C[key]
    pairs = [(m[i][j], names[i], names[j]) for i in range(len(names))
             for j in range(i + 1, len(names)) if m[i][j] is not None]
    avg = sum(p[0] for p in pairs) / len(pairs)
    lo = min(pairs)
    print(f"[{label}] {len(pairs)} pares, media {avg:.2f}, par más bajo {lo[0]:.2f} ({lo[1]}-{lo[2]})")

ix = {a: k for k, a in enumerate(names)}
print("\nCorrelación de 252 días (valor de 63 días)")
for a, b in [("TIGERUS500", "KODEXNQ100"), ("KODEX200", "TIGER200"), ("KODEX200", "KODEXUSD"),
             ("KODEX200", "KODEXGOLD"), ("KODEX200", "KTB10"), ("TIGERUS500", "KODEXUSD")]:
    print(f"  {a}-{b}: {C['m365'][ix[a]][ix[b]]:+.2f} ({C['m90'][ix[a]][ix[b]]:+.2f})")

# 2) Pantalla de choque de tasas (bnd_rate_shock.html): cambio aproximado de precio = -D x dy (sin convexidad)
print("\nPlazo | duración | +100 pb | mayor alza en 63 días | precio aprox. entonces | fecha")
for x in CURVE["tenors"]:
    d, ch = CURVE["duration"][str(x)], CURVE["change"][str(x)]
    rise = ch["worst_rise63_bp"]
    print(f"{x}a | {d} | {-d * 0.01:+.1%} | +{rise:.0f} pb | {-d * rise / 1e4:+.1%} | {ch['worst_rise63_date']}")

# 3) Recalcular los valores iniciales de la pantalla de portafolio multiactivo (portfolio.html)
pool = C["assets_all"]
picks = [("KODEX200", 0.03), ("TIGERUS500", 0.015), ("KODEXNQ100", 0.005)]
w = [p[1] for p in picks] + [0.55, 0.40]
vols = [RISK["assets"][a]["vol365"] for a, _ in picks] + [0.16, 0.06]
n = len(picks)


def corr(i, j):
    if i == j:
        return 1.0
    if i < n and j < n:
        return C["m365_all"][pool.index(picks[i][0])][pool.index(picks[j][0])]
    if i < n or j < n:
        return 0.3 if (i == n or j == n) else 0.05   # ETF-acciones 0.3, ETF-bonos 0.05
    return 0.1                                       # acciones-bonos 0.1


k = len(w)
cov = [[vols[i] * vols[j] * corr(i, j) for j in range(k)] for i in range(k)]
s = [sum(w[j] * cov[i][j] for j in range(k)) for i in range(k)]
var = sum(w[i] * s[i] for i in range(k))
rc = [w[i] * s[i] / var for i in range(k)]
stress = sum(wt * RISK["assets"][a]["worst_week"] for a, wt in picks)
print("\nPortafolio inicial: peso ETF {:.1%}, volatilidad {:.1%}, parte del riesgo de los ETF {:.0%}".format(
    sum(w[:n]), math.sqrt(var), sum(rc[:n])))
for (lab, r) in zip([a for a, _ in picks] + ["Acciones", "Bonos"], rc):
    print(f"  Parte del riesgo {lab}: {r:.0%}")
print(f"  Estrés (sobre KRW 100 millones): {1e8 * stress:,.0f} KRW, volatilidad de ETF (252 d) " +
      ", ".join(f"{a} {RISK['assets'][a]['vol365']:.0%}" for a, _ in picks))
