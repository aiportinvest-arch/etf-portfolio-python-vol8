"""Capítulo 20: dos definiciones de captura al alza medidas sobre los mismos datos sintéticos (no es desempeño).
(1) Definición común: meses en que las acciones mundiales suben (bajan); media de la mezcla / media de las acciones.
(2) Definición de este libro (run_v5_ko.py): meses de régimen encendido; media de la mezcla / mezcla fija de igual peso.
Solo biblioteca estándar. Semilla 20. Uso: python ch20_capture.py
"""
import random

random.seed(20)
N = 240
world, bond, nq, cash, on = [], [], [], [], []
trend = 0.0
for t in range(N):
    trend = 0.9 * trend + random.gauss(0, 0.012)           # 'régimen' de movimiento lento
    w = 0.006 + trend + random.gauss(0, 0.040)
    world.append(w)
    nq.append(0.002 + 1.3 * w + random.gauss(0, 0.025))
    bond.append(0.003 - 0.10 * w + random.gauss(0, 0.012))
    cash.append(0.002)
    on.append(sum(world[max(0, t - 11):t + 1]) > 0)         # encendido si la suma de 12 meses es positiva (simplificado)
# se decide a fin de mes y se usa el mes siguiente
sig = [False] + on[:-1]


def mix(eq, sat):
    out = []
    for t in range(N):
        s = (nq[t] if sig[t] else cash[t]) * sat
        out.append(eq * world[t] + (1 - eq - sat) * bond[t] + s)
    return out


static70 = mix(0.70, 0.0)
btype = mix(0.60, 0.15)              # núcleo 60 + satélite 15 + bonos 25
avg = lambda xs: sum(xs) / len(xs)


def capture(port, base, mask):
    sel = [i for i in range(N) if mask[i]]
    return avg([port[i] for i in sel]) / avg([base[i] for i in sel]), len(sel)


up = [x > 0 for x in world]
down = [x < 0 for x in world]
print("(1) Captura al alza y a la baja frente a acciones mundiales")
for name, p in (("Fija 70%", static70), ("Tipo B (sat 15)", btype)):
    u, nu = capture(p, world, up)
    d, nd = capture(p, world, down)
    print(f"  {name:<16} alza {u:.2f} ({nu} meses)  baja {d:.2f} ({nd} meses)  razón {u / d:.2f}")
print("(2) Este libro: meses encendidos, frente a la fija con igual peso en acciones")
eq_b = avg([0.60 + (0.15 if s else 0.0) for s in sig])
static_same = mix(round(eq_b, 2), 0.0)
c, n = capture(btype, static_same, sig)
print(f"  Tipo B con {eq_b * 100:.0f}% medio en acciones frente a fija {round(eq_b, 2) * 100:.0f}%: captura {c:.2f} ({n} meses)")
c2, _ = capture(btype, static_same, [not s for s in sig])
print(f"  La misma comparación en meses apagados: {c2:.2f}")
