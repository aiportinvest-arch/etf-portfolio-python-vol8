"""Capítulo 10: la etiqueta DC/IRP y el tamaño del satélite de la receta A (solo biblioteca estándar, sin variables de entorno).

Los pesos del preajuste y la lista de activos seguros se copian de las líneas 8 y 22 de app/preset.js del sitio.
Las reglas de la etiqueta (líneas 25-26 y 51-52) se reescriben en Python para ver que salen los mismos números.
"""

# app/preset.js:8 - la mezcla de 2026-10, con el satélite de régimen encendido
PRESET_A = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20),
            ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)]
# app/preset.js:22 - nombres que cuentan como activos seguros (un supuesto)
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
# Separación por función: los 20 de K200TR son 10 de núcleo + 10 de satélite
ROLE = {"TIGERUS500": [("acciones núcleo", 35)], "KODEXNQ100": [("acciones núcleo", 15)],
        "K200TR": [("acciones núcleo", 10), ("satélite de régimen", 10)], "KTB10": [("defensa de tasas", 12)],
        "GOLDKRX": [("defensa inflación/divisa", 8)], "TIGERSEMI": [("satélite de régimen", 10)]}


def risky_share(picks, safe=SAFE_KR):
    """preset.js líneas 25-26: dividir entre la suma de pesos y restar de 1 la parte segura."""
    tot = sum(w for _, w in picks) or 1
    return 1 - sum(w for a, w in picks if a in safe) / tot


def badge(picks, safe=SAFE_KR):
    """preset.js líneas 51-52: 70% con holgura de 1e-9; por encima, informar también el exceso."""
    r = risky_share(picks, safe)
    if r > 0.70 + 1e-9:
        return f"activos de riesgo {r:.0%} - {r - 0.70:.0%} sobre el límite de 70%"
    return f"activos de riesgo {r:.0%} / límite 70% - dentro del límite"


def satellite_off(picks):
    """Con el régimen apagado, los 20 del satélite (10 de K200TR + 10 de TIGERSEMI) pasan a CD91."""
    out = []
    for a, w in picks:
        if a == "K200TR":
            out.append((a, w - 10))
        elif a != "TIGERSEMI":
            out.append((a, w))
    return out + [("CD91", 20)]


print("== 1. Preajuste A por función (KRW 10 millones)")
amount = 10_000_000
by_role = {}
for a, w in PRESET_A:
    print(f"{a:<11} {w:>3}%  KRW {amount * w / 100:>10,.0f}  "
          + " + ".join(f"{r} {x}" for r, x in ROLE[a]))
    for r, x in ROLE[a]:
        by_role[r] = by_role.get(r, 0) + x
print("Totales por función:", ", ".join(f"{r} {x}" for r, x in by_role.items()))
core = sum(x for r, x in by_role.items() if r != "satélite de régimen")
print(f"núcleo {core}% + satélite {by_role['satélite de régimen']}% = {core + by_role['satélite de régimen']}%")

print("\n== 2. Tres etiquetas")
print("satélite encendido (preajuste):", badge(PRESET_A))
off = satellite_off(PRESET_A)
print("satélite apagado (20 -> CD91) :", badge(off))
print("  mezcla del mes apagado:", ", ".join(f"{a} {w}" for a, w in off))
print("si el oro cuenta como seguro  :", badge(PRESET_A, SAFE_KR | {"GOLDKRX"}))

print("\n== 3. Pesos que no suman 100 (se juzgan como proporciones)")
half = [(a, w / 2) for a, w in PRESET_A]
print(f"todos los pesos a la mitad (total {sum(w for _, w in half):g}):", badge(half))
edge = [("TIGERUS500", 70), ("KTB10", 30)]
print("una mezcla justo en 70%:", badge(edge))

print("\n== 4. Pérdida que un corte forzoso traslada al total de activos")
sat = by_role["satélite de régimen"] / 100
for name, stop in [("-8% en un mes", -0.08), ("-20% desde el pico", -0.20)]:
    print(f"{name:<20} -> total de activos {sat * stop:+.1%}p  (sobre KRW 10 millones: KRW {amount * sat * stop:+,.0f})")
