"""Capítulo 17: reagrupa en siete casillas las mezclas de las especificaciones de prueba (spec_v2, spec_v5_ko).
Muestra los pesos realmente mantenidos, con las reglas del motor, en meses con el satélite encendido y apagado.
Uso: ETF_BOOK=<carpeta de pruebas del libro> python ch17_slots.py
"""
import json, os, sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida (carpeta de pruebas del libro). Sin ella, lea las salidas en ch17/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
V2 = json.loads((BOOK / "spec" / "spec_v2.json").read_text(encoding="utf-8"))
V5 = json.loads((BOOK / "spec" / "spec_v5_ko.json").read_text(encoding="utf-8"))["candidates"]

SLOT = {"KR_EQ": "Acc", "US_EQ": "Acc", "WORLD_DEV": "Acc", "NQ": "Acc", "DIV": "Acc",
        "SAT_A": "Acc", "KTB10": "BonoL", "UST30H": "BonoL", "KTB3": "BonoM", "TIPS": "BonoI",
        "GOLD": "Oro", "CMDTY": "Mat", "CASH": "Efec", "REIT": "REIT", "MIX": "Mixto"}
COLS = ["Acc", "BonoL", "BonoM", "BonoI", "Oro", "Mat", "Efec", "REIT", "Mixto"]
SAFE = ("KTB3", "KTB10", "CASH", "MIX")


def core(code):
    if code in V5:
        return dict(V5[code]["weights"])
    for prof in V2["profiles"].values():
        if code in prof["cores"]:
            return {k: v for k, v in prof["cores"][code].items() if isinstance(v, float)}
    raise KeyError(code)


def held(code, sat_cap, on):
    """Las reglas de satélite y tope de engine_v5.run, reducidas a un mes."""
    w = core(code)
    sat = w.pop("SAT", 0) + w.pop("SAT_NQ", 0)          # satélite Nasdaq integrado de B y D
    if sat:
        key = "NQ" if on else "CASH"
        w[key] = w.get(key, 0) + sat
        if code == "D2" and not on:
            w["KTB10"] = w.get("KTB10", 0) + w.pop("MIX", 0)
    if sat_cap:                                         # satélite de régimen de A (externo: reduce todo el núcleo)
        w = {a: x * (1 - sat_cap) for a, x in w.items()}
        key = "SAT_A" if on else "CASH"
        w[key] = w.get(key, 0) + sat_cap
    if code.startswith("D"):                            # tope DC/IRP de 70% en activos de riesgo
        risky = sum(x for a, x in w.items() if a not in SAFE)
        if risky > 0.70 + 1e-9:
            f = 0.70 / risky
            ex = sum(x * (1 - f) for a, x in w.items() if a not in SAFE)
            w = {a: (x if a in SAFE else x * f) for a, x in w.items()}
            w["KTB10"] = w.get("KTB10", 0) + ex
    out = dict.fromkeys(COLS, 0.0)
    for a, x in w.items():
        out[SLOT[a]] += x
    return out


RUNS = [("Receta A", "AREV", 0.20), ("Variante A", "AAW", 0.20), ("Receta B", "BREV", 0),
        ("Variante B", "BAW", 0), ("Receta C", "CREV", 0), ("Receta D-2", "D2", 0),
        ("Variante D", "DAW", 0), ("Clásica 5", "AW5", 0), ("Clásica 7", "AW7", 0)]
for on in (True, False):
    print("Satélite encendido" if on else "Satélite apagado", "(%, pesos realmente mantenidos)")
    print(f"{'mezcla':<11}" + "".join(f"{c:>7}" for c in COLS) + "  total llenas")
    for name, code, cap in RUNS:
        s = held(code, cap, on)
        filled = sum(1 for c in COLS[:7] if s[c] > 1e-9)
        print(f"{name:<11}" + "".join(f"{s[c] * 100:7.1f}" for c in COLS)
              + f"  {sum(s.values()) * 100:5.1f} {filled:4d}")
    print()

# pesos de especificación (100 con satélite) frente a mantenidos (A se multiplica por 0.8): casillas defensivas de la variante A
raw = core("AAW")
print("Variante A, especificación:", {k: round(v * 100, 2) for k, v in raw.items()})
print("Receta A, especificación:", {k: round(v * 100, 2) for k, v in core("AREV").items()})
eq = lambda w: sum(v for k, v in w.items() if SLOT.get(k) == "Acc")
print(f"Acciones en la especificación: receta A {eq(core('AREV')) * 100:.1f}, variante A {eq(raw) * 100:.1f}")
print(f"Acciones mantenidas con satélite encendido: receta A {held('AREV', .2, True)['Acc'] * 100:.1f}, "
      f"variante A {held('AAW', .2, True)['Acc'] * 100:.1f}")
