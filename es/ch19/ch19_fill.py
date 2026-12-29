"""Capítulo 19: 'el dinero nuevo va a la casilla que falta': volver a los pesos solo con aportes (datos sintéticos, no es desempeño).
Ahorro mensual en las cuatro partes del todo clima A (núcleo de acciones 60, bono coreano a 10 años 12, oro 8, satélite 20).
Solo biblioteca estándar. Semilla 19. Uso: python ch19_fill.py
"""
import random

CELLS = ["Núcleo acc.", "KTB 10a", "Oro", "Satélite"]
TARGET = [0.60, 0.12, 0.08, 0.20]
MU = [0.008, 0.003, 0.005, 0.010]          # rendimiento medio mensual supuesto
SD = [0.045, 0.020, 0.040, 0.070]          # volatilidad mensual supuesta
BAND = 0.05


def simulate(start, monthly, months=36, seed=19):
    rnd = random.Random(seed)
    hold = [start * t for t in TARGET]
    worst, over = 0.0, 0
    for _ in range(months):
        z = rnd.gauss(0, 1)                                    # choque común (las partes de acciones se mueven juntas)
        r = [MU[0] + SD[0] * z, MU[1] + SD[1] * rnd.gauss(0, 1),
             MU[2] + SD[2] * rnd.gauss(0, 1), MU[3] + SD[3] * (0.8 * z + 0.6 * rnd.gauss(0, 1))]
        hold = [h * (1 + x) for h, x in zip(hold, r)]
        total = sum(hold) + monthly
        gap = [max(0.0, t * total - h) for t, h in zip(TARGET, hold)]   # cuánto falta para la meta
        g = sum(gap)
        add = [monthly * x / g for x in gap] if g > 0 else [monthly * t for t in TARGET]
        hold = [h + a for h, a in zip(hold, add)]
        w = [h / sum(hold) for h in hold]
        dev = max(abs(a - b) for a, b in zip(w, TARGET))
        worst = max(worst, dev)
        over += dev > BAND
    return hold, worst, over


for start in (10_000_000, 100_000_000):
    hold, worst, over = simulate(start, 500_000)
    tot = sum(hold)
    print(f"Inicio KRW {start / 1e6:,.0f} M, KRW 0.5 M al mes, 36 meses, sin vender")
    for c, t, h in zip(CELLS, TARGET, hold):
        print(f"  {c:<11} meta {t * 100:3.0f}%  a 36 m {h / tot * 100:5.1f}%  KRW {h / 1e6:6.2f} M")
    print(f"  mayor desvío en 36 meses {worst * 100:.1f} pp, meses fuera de la banda de {BAND * 100:.0f} pp: {over}\n")
