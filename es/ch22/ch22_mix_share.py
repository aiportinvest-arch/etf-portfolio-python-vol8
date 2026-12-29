"""Cap. 22: estima la parte accionaria del ETF mixto con bonos (MIX5050, KODEX 200 / Tesoro EE. UU. 50)
con una regresión de rendimientos mensuales.
Entrada: ETF_SITE/data/etf/monthly.json (los rendimientos mensuales que usa el sitio, en KRW)
Regresores: K200TR (KODEX 200TR), UST10 (KODEX futuros del Tesoro de EE. UU. a 10 años)"""
import json, os, sys
from pathlib import Path
import numpy as np

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea las salidas en ch22/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))
months, R = M["months"], M["returns"]
keys = ["MIX5050", "K200TR", "UST10"]
ok = [i for i in range(len(months)) if all(R[k][i] is not None for k in keys)]
y = np.array([R["MIX5050"][i] for i in ok])
X = np.array([[R["K200TR"][i], R["UST10"][i]] for i in ok])


def ols(y, X):
    A = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ b
    r2 = 1 - res.var() / y.var()
    return b, r2


b, r2 = ols(y, X)
print(f"Datos: {months[ok[0]]} a {months[ok[-1]]}, {len(ok)} meses (datos al {M['asof_month']})")
print(f"Periodo completo: acciones (K200TR) {b[1]:.3f}, Tesoro EE. UU. (UST10) {b[2]:.3f}, constante {b[0] * 100:+.3f}%/mes, R^2 {r2:.3f}")

half = len(ok) // 2
for lab, sl in (("Primera mitad", slice(0, half)), ("Segunda mitad", slice(half, None))):
    bb, rr = ols(y[sl], X[sl])
    print(f"{lab} {months[ok[sl][0]]} a {months[ok[sl][-1]]}: acciones {bb[1]:.3f}, Tesoro {bb[2]:.3f}, R^2 {rr:.3f}")

# coeficiente accionario en ventanas móviles de 36 meses: ¿es estable la parte?
win, betas = 36, []
for s in range(0, len(ok) - win + 1):
    bb, _ = ols(y[s:s + win], X[s:s + win])
    betas.append((months[ok[s + win - 1]], bb[1]))
vals = [v for _, v in betas]
print(f"Parte accionaria a 36 meses: mín {min(vals):.3f}, máx {max(vals):.3f}, última ventana ({betas[-1][0]}) {betas[-1][1]:.3f}")

vol = lambda a: a.std(ddof=1) * np.sqrt(12)
print(f"Volatilidad anualizada de rendimientos mensuales: MIX5050 {vol(y):.1%}, K200TR {vol(X[:, 0]):.1%}, UST10 {vol(X[:, 1]):.1%}")
print("\nExposición efectiva de D-2 (70% de riesgo en libros + 25% mixto x parte accionaria):")
for lab, share in (("Por nombre, 50%", 0.5), ("Libro principal, ~40%", 0.4), (f"Este ajuste, {b[1]:.2f}", b[1])):
    print(f"  {lab:22s} -> {70 + 25 * share:5.1f}%")
