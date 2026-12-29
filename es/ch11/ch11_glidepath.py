"""Capítulo 11: la etiqueta y la parte en acciones de la receta B, una reserva para pagos únicos y una trayectoria por edad (biblioteca estándar).

El preajuste B y la lista de activos seguros se copian de las líneas 9 y 22 de app/preset.js del sitio.
Las cifras del hogar (KRW 100 millones, KRW 20 millones apartados, 12 años para el retiro) son ilustrativas.
"""
PRESET_B = [("TIGERUS500", 30), ("MSCIDM", 10), ("K200TR", 10), ("TIGERDIV", 10),
            ("KODEXNQ100", 15), ("KTB10", 15), ("GOLDKRX", 10)]
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
EQUITY = {"TIGERUS500", "MSCIDM", "K200TR", "TIGERDIV", "KODEXNQ100"}
SAT = "KODEXNQ100"                      # satélite de régimen: pasa a CD91 cuando está apagado
B_2020_DAILY = -0.204                   # libro principal: caída diaria de la receta B, 2020-02-19 -> 03-23


def share(picks, names):
    tot = sum(w for _, w in picks)
    return sum(w for a, w in picks if a in names) / tot


def off(picks):
    return [(a, w) for a, w in picks if a != SAT] + [("CD91", dict(picks)[SAT])]


print("== 1. Etiqueta y parte en acciones")
for title, p in [("satélite encendido", PRESET_B), ("satélite apagado", off(PRESET_B))]:
    risky = 1 - share(p, SAFE_KR)
    over = f"{risky - 0.70:.0%} sobre el límite de 70%" if risky > 0.70 + 1e-9 else "dentro del límite"
    print(f"{title}: activos de riesgo {risky:.0%} ({over}), acciones {share(p, EQUITY):.0%}")

print("\n== 2. Reserva: KRW 20M de KRW 100M en tasas cortas fuera del portafolio")
total, buffer = 100_000_000, 20_000_000
invest = total - buffer
for a, w in PRESET_B:
    print(f"{a:<11}{w:>4}%  KRW {invest * w / 100:>11,.0f}")
eq_in = share(PRESET_B, EQUITY)
print(f"acciones dentro del portafolio {eq_in:.0%} -> sobre los KRW 100M: {eq_in * invest / total:.0%}")
print(f"Una caída como la de marzo de 2020 (se supone que la reserva no se mueve): "
      f"total {B_2020_DAILY * invest / total:.1%} (solo portafolio {B_2020_DAILY:.1%})")
for b in (0, 10_000_000, 20_000_000, 30_000_000):
    print(f"  reserva KRW {b // 1_000_000:>2}M -> acciones {eq_in * (total - b) / total:.0%} del total,"
          f" caída total de marzo 2020 {B_2020_DAILY * (total - b) / total:.1%}")

print("\n== 3. Trayectoria: 75% -> 65% -> 50% en tres puntos, pasos iguales entre ellos")
anchors = {10: 75, 5: 65, 0: 50}
rows = []
for left in range(10, -1, -1):
    if left >= 5:
        cap = 75 - (10 - left) * (75 - 65) / 5
    else:
        cap = 65 - (5 - left) * (65 - 50) / 5
    rows.append((left, cap))
prev = None
for left, cap in rows:
    step = "" if prev is None else f"{prev - cap:.0f}pp"
    move = max(0.0, eq_in * 100 - cap)
    print(f"faltan {left:>2}a  tope {cap:>3.0f}%  baja {step:>4}"
          f"  a quitar desde hoy {move:>3.0f}pp (KRW {invest * move / 100:>10,.0f})")
    prev = cap
print(f"En diez años {rows[0][1] - rows[-1][1]:.0f}pp en total, {(rows[0][1] - rows[-1][1]) / 10:.1f}pp al año en promedio")
assert all(abs(dict(rows)[k] - v) < 1e-9 for k, v in anchors.items())
