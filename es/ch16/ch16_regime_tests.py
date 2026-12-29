"""Capítulo 16: cuenta las pruebas de la pantalla de perspectiva por régimen (data/etf/regime_outlook.json), compara las
'señales' con lo que daría el azar y prueba la regla de muestra efectiva (neff = n // h) con números sintéticos.
"""
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código fuente del sitio) no está definida. Sin él, lea las salidas en ch16/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
RO = json.loads((SITE / "data" / "etf" / "regime_outlook.json").read_text(encoding="utf-8"))
H = RO["horizon_trading_days"]
print("Datos al", RO["asof"], "/ claves de horizonte y días hábiles:", H, "/ horizonte walk-forward:", RO["walkforward_trading_days"], "días hábiles")


def p_two(z):
    """Valor p de dos colas con la distribución normal."""
    return math.erfc(abs(z) / math.sqrt(2))


print("\n== 1. Pruebas activo x horizonte x régimen y 'señales' |z| >= 1.96")
tests = []
for a, o in RO["assets"].items():
    for hk, st in o["stats"].items():
        for L, s in st.items():
            if s.get("n"):
                tests.append((a, int(H[hk]), L, s["n"], s["neff"], s["up"], s["base"], s["z"], s["signal"]))
sig = [t for t in tests if t[8]]
print(f"{len(tests)} pruebas, {len(sig)} señales; sin efecto, el 5% da {0.05 * len(tests):.1f} en promedio")
for a, h, L, n, ne, up, base, z, _ in sorted(sig, key=lambda t: -abs(t[7]))[:8]:
    print(f"  {a:<11} h={h:>2} {L:<12} n={n:>4} neff={ne:>3} sube {up:.3f} todo {base:.3f} z={z:+.2f} p={p_two(z):.4f}")

print("\n== 2. La misma familia tras la corrección de Holm")
ps = sorted(p_two(t[7]) for t in tests)
m, run, kept = len(ps), 0.0, 0
for r, p in enumerate(ps):
    run = max(run, min(1.0, (m - r) * p))
    kept += run < 0.05
print(f"Pruebas aún bajo 5%: {kept} (menor p crudo {ps[0]:.5f}, corregido {min(1.0, m * ps[0]):.4f})")

print("\n== 3. Resultados walk-forward (21 días hábiles)")
for a, o in RO["assets"].items():
    w = o["wf"]
    print(f"  {a:<11} n={w['n']:>4} neff={w['neff']:>3} acierto {w['acc']:.3f} base {w['accB']:.3f} z={w['z']:+.2f} señal={'sí' if w['signal'] else 'no'}")

print("\n== 4. Muestras solapadas: alzas 0.62 contra 0.55 general, n muestras como rendimientos de h días")
up, p0 = 0.62, 0.55
for n in (600, 6000):
    for h in (1, 5, 21, 63):
        neff = max(1, n // h)
        z = (up - p0) / math.sqrt(p0 * (1 - p0) / neff)
        print(f"  n={n:>4} h={h:>2}: n efectiva {neff:>4}, z = {z:.2f}  {'señal' if abs(z) >= 1.96 else 'sin señal'}")
