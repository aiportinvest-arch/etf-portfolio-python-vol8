"""Capítulo 13: lee la tabla de recetas y la lista de activos seguros de app/preset.js y recalcula la etiqueta DC/IRP.

Muestra la etiqueta (activos de riesgo en el papel) junto a la exposición real, que cuenta también las acciones dentro del ETF mixto.
"""
import os
import re
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código fuente del sitio) no está definida. Sin él, lea la salida guardada en ch13/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
src = (SITE / "app" / "preset.js").read_text(encoding="utf-8")

# 1) saca la tabla de recetas de Corea (PRESETS_KR) y la lista de activos seguros (SAFE_KR) del texto fuente
block = src.split("const PRESETS_KR = {")[1].split("};")[0]
PRESETS = {}
for k, body in re.findall(r"\b([A-D]): \[(.*?)\],\n", block):
    PRESETS[k] = [(a, float(w)) for a, w in re.findall(r'\["(\w+)", ([\d.]+)\]', body)]
SAFE = set(re.findall(r'"(\w+)"', src.split("const SAFE_KR = new Set([")[1].split("])")[0]))
print("Nombres que cuentan como activos seguros:", ", ".join(sorted(SAFE)))


def risky_share(picks):
    """preset.js líneas 25-26: divide por la suma de pesos y resta de 1 la parte segura."""
    tot = sum(w for _, w in picks) or 1
    return 1 - sum(w for a, w in picks if a in SAFE) / tot


def badge(picks):
    """preset.js líneas 51-52: 70% con margen de 1e-9; por encima, informa además el exceso."""
    r = risky_share(picks)
    if r > 0.70 + 1e-9:
        return r, f"excede {r - 0.70:.0%}p"
    return r, "dentro"


def real_exposure(picks, mix_eq=0.40):
    """A diferencia de la etiqueta, cuenta como riesgo las acciones dentro del ETF mixto (MIX5050)."""
    tot = sum(w for _, w in picks)
    risky = sum(w for a, w in picks if a not in SAFE)
    mix = sum(w for a, w in picks if a == "MIX5050")
    return (risky + mix_eq * mix) / tot


# 2) dos mezclas más para comparar (D-1 de la ficha del capítulo 13 del libro principal y D-2 en un mes apagado)
d2 = dict(PRESETS["D"])
D1 = [(a, w) for a, w in PRESETS["D"] if a not in ("MIX5050", "CD91")] + [("KTB10", 20.0), ("CD91", 10.0)]
D2_OFF = [("TIGERUS500", d2["TIGERUS500"]), ("MSCIDM", d2["MSCIDM"]), ("GOLDKRX", d2["GOLDKRX"]),
          ("KTB10", d2["MIX5050"]), ("CD91", d2["CD91"] + d2["KODEXNQ100"])]
rows = [("A", PRESETS["A"]), ("B", PRESETS["B"]), ("C", PRESETS["C"]),
        ("D-2", PRESETS["D"]), ("D-1", D1), ("D-2 apag.", D2_OFF)]

print("\n== 1. Etiqueta y exposición real (acciones del ETF mixto: 40%)")
print(f"{'receta':<10}{'etiq.':>6}  {'resultado':<14}{'exp. real':>10}")
for name, picks in rows:
    r, verdict = badge(picks)
    print(f"{name:<10}{r:>6.0%}  {verdict:<14}{real_exposure(picks):>10.1%}")

print("\n== 2. Exposición real de D-2 con otros supuestos de parte accionaria")
for eq in (0.30, 0.40, 0.41, 0.50):
    print(f"parte accionaria {eq:.0%}: {real_exposure(PRESETS['D'], eq):.2%}")

print("\n== 3. Cambiar el peso del ETF mixto en D-2 (la diferencia sale de TIGERUS500)")
for mix in (0, 10, 25, 40):
    picks = [("TIGERUS500", 30 + 25 - mix), ("MSCIDM", 15), ("KODEXNQ100", 15),
             ("GOLDKRX", 10), ("MIX5050", mix), ("CD91", 5)]
    r, verdict = badge(picks)
    print(f"MIX5050 {mix:>2}%: etiqueta {r:.0%} ({verdict}), exposición real {real_exposure(picks):.1%}")
