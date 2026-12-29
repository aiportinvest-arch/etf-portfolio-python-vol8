"""Capítulo 18: recortar (commonWindow del sitio) frente a empalmar (sustituto del libro). Ejemplo sintético,
no es desempeño real. Solo biblioteca estándar. Semilla 18. Uso: python ch18_window.py
"""
import math, random

random.seed(18)
MONTHS = [f"{y}-{m:02d}" for y in range(2013, 2027) for m in range(1, 13)][:166]   # de 2013-01 a 2026-10
T = len(MONTHS)


def common_window(series):
    """Versión de commonWindow de engine.js: inicio del último tramo sin huecos donde todas las series tienen valor."""
    s = T
    for t in range(T - 1, -1, -1):
        if all(x[t] is not None for x in series):
            s = t
        else:
            break
    return s


# tres instrumentos virtuales con distinto mes de cotización (None antes de cotizar)
listing = {"acciones": "2013-01", "oro": "2020-08", "materia prima tardía": "2023-07"}
truth = [random.gauss(0.006, 0.05) for _ in range(T)]          # rendimiento mensual verdadero de la materia prima (todo el tramo)
series = {}
for name, first in listing.items():
    i0 = MONTHS.index(first)
    base = truth if name.startswith("materia") else [random.gauss(0.007, 0.04) for _ in range(T)]
    series[name] = [None] * i0 + base[i0:]
s0 = common_window(list(series.values()))
print(f"Ventana común: {MONTHS[s0]} a {MONTHS[-1]}, {T - s0} meses (la fija la última cotización)")

# empalme: antes de cotizar se usa un sustituto (verdad + ruido con media algo mayor)
BIAS = 0.0015                                                  # supuesto: el sustituto rinde 0.15% más al mes
proxy = [x + random.gauss(BIAS, 0.006) for x in truth]
i0 = MONTHS.index(listing["materia prima tardía"])
ov = range(i0, T - 4)                                          # validar en los 36 meses de traslape tras cotizar
pv = [proxy[t] for t in ov]; rv = [truth[t] for t in ov]
n = len(pv)
mp, mr = sum(pv) / n, sum(rv) / n
diff = [a - b for a, b in zip(pv, rv)]
md = sum(diff) / n
te = math.sqrt(sum((d - md) ** 2 for d in diff) / (n - 1)) * math.sqrt(12)
cov = sum((a - mp) * (b - mr) for a, b in zip(pv, rv)) / (n - 1)
sp = math.sqrt(sum((a - mp) ** 2 for a in pv) / (n - 1)); sr = math.sqrt(sum((b - mr) ** 2 for b in rv) / (n - 1))
ann = lambda xs: math.prod(1 + x for x in xs) ** (12 / len(xs)) - 1
print(f"Traslape de {n} meses: sustituto {ann(pv) * 100:.2f}% anual, real {ann(rv) * 100:.2f}%, "
      f"brecha {(ann(pv) - ann(rv)) * 100:+.2f} pp, error de seguimiento {te * 100:.2f}%, corr {cov / (sp * sr):.3f}")

# cuánto cambia el acumulado previo si se quitan 2.1 puntos al año al sustituto
pre = proxy[:i0]
for cut in (0.0, 0.021):
    adj = [x - cut / 12 for x in pre]
    print(f"Acumulado en {len(pre)} meses previos (quitando {cut * 100:.1f} pp al año): {(math.prod(1 + x for x in adj) - 1) * 100:6.1f}%")
print(f"Acumulado verdadero en los mismos meses: {(math.prod(1 + x for x in truth[:i0]) - 1) * 100:6.1f}%")
