"""Capítulo 1, práctica 2: releer los archivos de caídas que publica el sitio, con las reglas de la propia pantalla.
Lee data/etf/risk.json, drawdowns.json, underwater.json (estadísticas derivadas, sin precios)."""
import json
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código del sitio) no está definida. Sin el código, lea la salida guardada en ch01/out/.")
    sys.exit(2)
D = Path(os.environ["ETF_SITE"]) / "data" / "etf"
load = lambda n: json.loads((D / f"{n}.json").read_text(encoding="utf-8"))
risk, dd, uw = load("risk"), load("drawdowns"), load("underwater")
print("Datos al", risk["asof"], "/ número de activos", len(risk["assets"]))


def quantile(a, q):  # la misma interpolación lineal que quantile en engine/engine.js
    s = sorted(a)
    p = (len(s) - 1) * q
    i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


for k in ("KODEX200", "TIGERUS500", "KODEXNQ100"):
    A, E = risk["assets"][k], dd["assets"][k]
    k3 = max(e["days_under"] for e in E)  # 'Más tiempo bajo un máximo' de drawdown.html
    print(f"\n[{k}] caída máx. {A['mdd']:.1%}  hoy desde el pico {A['cur_dd']:.1%}  máximo bajo pico {k3} días")
    for e in E:
        rec = e["recovery_days"] if e["recovery_days"] is not None else "aún no"
        print(f"  {e['peak']} -> {e['trough']} {e['depth']:6.1%}  al piso {e['to_trough_days']:4d}  piso a recuperación {rec}  bajo pico {e['days_under']}")

# Distribución del tiempo de recuperación: como drawdown.html, solo los 5 episodios mayores de -30% o más; días naturales -> días de negociación
ANN = 252
tdn = lambda n: max(1, round(n * ANN / 365))
eps = [e for k in dd["assets"] for e in dd["assets"][k] if e["depth"] <= -0.3]
rec = [e["recovery_days"] for e in eps if e["recovery_days"] is not None]
edges = [(0, 90), (90, 180), (180, 365), (365, 730), (730, 1460), (1460, None)]
labels = ["< 3m", "3-6m", "6-12m", "1-2a", "2-4a", "> 4a"]
print(f"\n{len(eps)} episodios de -30% o más, sin recuperar {1 - len(rec) / len(eps):.0%}, mediana de los recuperados {round(quantile(rec, 0.5))} días de negociación")
for (a, b), lab in zip(edges, labels):
    lo, hi = tdn(a), (10 ** 9 if b is None else tdn(b))
    n = sum(lo <= x < hi for x in rec)
    print(f"  {lab:>6} [{lo:>4}, {'fin' if b is None else hi:>4}) días de negociación: {n / len(eps):4.0%}")

# Piso de la curva de un punto por semana frente a la caída máxima diaria: ¿el adelgazamiento pierde el piso?
print("\nActivos cuya curva semanal se ve menos honda que la caída máxima diaria (0.5 pt o más)")
miss = 0
for k, s in uw["series"].items():
    w = min(x for x in s if x is not None)
    gap = (w - risk["assets"][k]["mdd"]) * 100
    if gap >= 0.5:
        miss += 1
        print(f"  {k:<14} diaria {risk['assets'][k]['mdd']:6.1%}  semanal {w:6.1%}  brecha {gap:.1f} pt")
print(f"  {miss} de {len(uw['series'])}, fechas semanales {len(uw['dates'])}")
