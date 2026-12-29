"""Capítulo 16: corre en node la corrección de Holm del motor del sitio (engine/engine2.js), la iguala en Python
y aplica la idea a la familia que corrige la pantalla de investigación (días y meses) y al tamaño
del libro de registro de las pruebas (N = 239).
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código fuente del sitio) no está definida. Sin él, lea las salidas en ch16/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
ENGINE2 = (SITE / "engine" / "engine2.js").resolve().as_uri()


def holm_node(ps):
    js = (f"import {{ holm }} from '{ENGINE2}';"
          f"console.log(JSON.stringify(holm({json.dumps(ps)})));")
    out = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def holm_py(ps):
    """engine2.js líneas 184-188: desde el menor p, multiplica por (m - r) y lleva el máximo acumulado."""
    idx = sorted((p, i) for i, p in enumerate(ps) if p is not None)
    m, out, run = len(idx), [None] * len(ps), 0.0
    for r, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p))
        out[i] = run
    return out


print("== 1. Siete valores p sintéticos (uno vacío)")
ps = [0.004, 0.011, 0.020, 0.030, 0.045, 0.200, None]
a, b = holm_node(ps), holm_py(ps)
print(f"{'p crudo':>8}{'node':>8}{'python':>8}  ¿bajo 5%?")
for p, x, y in zip(ps, a, b):
    if p is None:
        print(f"{'vacío':>8}{'null':>8}{'None':>8}")
        continue
    print(f"{p:>8.3f}{x:>8.3f}{y:>8.3f}  {'sí' if x < 0.05 else 'no'}")
print("node y python coinciden:", all((x is None and y is None) or abs(x - y) < 1e-15 for x, y in zip(a, b)))

print("\n== 2. Familia de la pantalla de investigación: días + meses (data/etf/seasonality.json)")
S = json.loads((SITE / "data" / "etf" / "seasonality.json").read_text(encoding="utf-8"))
print("Método que el proceso escribe en el archivo público:", S["method"].split(";")[1].strip())
for k, v in S["assets"].items():
    allp = [x["p"] for x in v["dow"].values()] + [x["p"] for x in v["month"].values()]
    adj = holm_node(allp)
    live = [(d, p, q) for d, p, q in zip(list(v["dow"]) + [f"m{m}" for m in v["month"]], allp, adj) if p is not None]
    print(f"{k}: {len(live)} pruebas con valor, menor p {min(p for _, p, _ in live):.3f}, "
          f"menor p corregido {min(q for _, _, q in live):.3f}, bajo 5%: {sum(q < 0.05 for _, _, q in live)}")

print("\n== 3. N pruebas sin efecto real, juzgadas al 5%")
for n in (5, 12, 239):
    print(f"N = {n:>3}: 'aciertos' por azar en promedio {0.05 * n:>5.2f}, probabilidad de al menos uno {1 - 0.95 ** n:.4f}, "
          f"umbral de Bonferroni {0.05 / n:.6f}")
k_star = next(k for k in range(240) if sum(math.comb(239, j) * 0.05 ** j * 0.95 ** (239 - j) for j in range(k + 1)) >= 0.95)
print(f"Con N = 239, P(aciertos por azar <= k) supera 95% por primera vez en k = {k_star}")
