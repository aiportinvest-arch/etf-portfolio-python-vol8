"""Capítulo 14: cuenta los 'meses de solo mirar' y 'meses de operar' del calendario de tres capas con datos sintéticos (sin entradas).

El régimen es aleatorio e inventado, no el mercado real. Importa la aritmética de la regla del calendario.
"""
import random


def make_regime(months, stay, seed):
    """Serie inventada encendido/apagado que mantiene el régimen del mes anterior con probabilidad stay (empieza encendido)."""
    rnd = random.Random(seed)
    on, out = True, []
    for _ in range(months):
        out.append(on)
        if rnd.random() > stay:
            on = not on
    return out


def calendar(regime, start_month=1):
    """Devuelve por mes (mes, ¿fin de trimestre?, ¿cambio?, ¿operar?). Operar = fin de trimestre o cambio de régimen."""
    rows, prev = [], regime[0]
    for k, on in enumerate(regime):
        month = (start_month - 1 + k) % 12 + 1
        qend = month in (3, 6, 9, 12)
        switch = k > 0 and on != prev
        rows.append((month, qend, switch, qend or switch))
        prev = on
    return rows


def count(rows):
    sw = sum(r[2] for r in rows)
    q = sum(r[1] for r in rows)
    trade = sum(r[3] for r in rows)
    return sw, q, trade, len(rows) - trade


print("== 1. Régimen inventado en 120 meses (10 años), semilla 14")
for stay in (0.95, 0.90, 0.80, 0.70):
    sw, q, trade, look = count(calendar(make_regime(120, stay, 14)))
    print(f"permanencia {stay:.0%}: {sw:>2} cambios, {q} fines de trim., {trade:>2} meses con operación ({trade / 10:.1f} al año), {look} solo mirar")

print("\n== 2. Promedio de 200 semillas (permanencia 90%)")
tot = [0, 0, 0, 0]
for seed in range(200):
    for i, v in enumerate(count(calendar(make_regime(120, 0.90, seed)))):
        tot[i] += v
print("cambios {:.1f}, fines de trim. {:.1f}, meses con operación {:.1f}, solo mirar {:.1f}".format(*(t / 200 for t in tot)))

print("\n== 3. Lista mensual: distancia a la meta y banda de ±5%p (pesos de ejemplo, casillas de la receta A)")
target = {"acc. núcleo": 60, "bono 10a": 12, "oro": 8, "satélite": 20}
now = {"acc. núcleo": 66, "bono 10a": 10, "oro": 7, "satélite": 17}
for k in target:
    gap = now[k] - target[k]
    flag = "fuera -> anotar, volver al fin del trimestre" if abs(gap) > 5 else "dentro"
    print(f"{k:<11} meta {target[k]:>2}%  hoy {now[k]:>2}%  desvío {gap:+d}%p  {flag}")
print("operación de dos lados = {}%p, un lado (compras = ventas) = {}%p".format(
    sum(abs(now[k] - target[k]) for k in target), sum(abs(now[k] - target[k]) for k in target) / 2))

print("\n== 4. Rotación en dinero (cuenta de KRW 100 millones, rotación de dos lados)")
for name, turn in [("A", 1.11), ("B", 0.66), ("C", 0.24), ("D-1", 0.64), ("D-2", 1.39)]:
    print(f"{name:<4} {turn:.2f} al año -> compra+venta KRW {turn * 100:>6.1f} millones, un lado KRW {turn * 50:>5.1f} millones")
