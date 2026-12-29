# ch06_month_end_overlay.py - aplica a dos trayectorias sintéticas una tendencia que decide solo a fin de mes
# Datos sintéticos (semilla 6), no es desempeño de mercado. Solo biblioteca estándar.
import math
import random

DAYS, MONTH = 252 * 8, 21          # 8 años, un mes = 21 días hábiles
LOOK, CUT, COST = 10, 0.5, 0.001   # valor de fin de mes bajo la media de 10 meses: media posición el mes siguiente; 0.1% por lado


def make_path(kind, seed=6):
    """Cerca de 8% al año en tiempos normales y una caída en el año 4. kind: 'crash' (23 días) o 'slow' (1.5 años)"""
    rnd = random.Random(seed)
    start = 252 * 4 + 5            # primer día de la caída (poco después de un fin de mes)
    length, total = (23, -0.35) if kind == "crash" else (378, -0.45)
    r = []
    for t in range(DAYS):
        mu = 0.08 / 252
        if start <= t < start + length:
            mu = math.log(1 + total) / length
        elif start + length <= t < start + length + 120:
            mu = 0.30 / 252        # rebote en los meses posteriores a la caída
        r.append(math.expm1(mu + rnd.gauss(0, 0.012)))
    return r


def run(r, overlay):
    v, w, vals, month_ends, trades, ws = 1.0, 1.0, [1.0], [], 0, []
    for t, x in enumerate(r):
        ws.append(w)
        v *= 1 + w * x             # peso w en acciones, el resto en efectivo (rendimiento 0)
        vals.append(v)
        if (t + 1) % MONTH == 0:   # fin de mes: el valor de este mes fija el peso del siguiente
            month_ends.append(hold_val[t + 1])     # señal = valor de fin de mes del índice (mantener)
            if overlay and len(month_ends) >= LOOK:
                new = CUT if month_ends[-1] < sum(month_ends[-LOOK:]) / LOOK else 1.0
                if new != w:
                    v -= v * abs(new - w) * COST; trades += 1; w = new
    peak, mdd = vals[0], 0.0
    for x in vals:
        peak = max(peak, x); mdd = min(mdd, x / peak - 1)
    ann = vals[-1] ** (252 / len(r)) - 1
    return mdd, ann, trades, ws


for kind, label in (("crash", "desplome de 23 días"), ("slow", "caída de 1.5 años")):
    r = make_path(kind)
    hold_val = [1.0]
    for x in r: hold_val.append(hold_val[-1] * (1 + x))
    m0, a0, _, _ = run(r, False)
    m1, a1, n1, ws = run(r, True)
    s, L = 252 * 4 + 5, (23 if kind == "crash" else 378)
    print(f"[{label}] mantener: caída máx. {m0:.1%}, rend. {a0:.1%} | superposición: caída máx. {m1:.1%}, rend. {a1:.1%}, cambios de peso {n1}")
    print(f"  la caída empieza el día {s}, {s % MONTH} días hábiles tras el fin de mes {s // MONTH}; "
          f"dura {L} días hábiles")
    print(f"  peso en acciones: primer día de la caída {ws[s]:.0%}, último día {ws[s + L - 1]:.0%}, "
          f"días a la mitad durante la caída {sum(w < 1 for w in ws[s:s + L])}/{L}")
    print(f"  prima (rendimiento cedido) {(a0 - a1) * 100:+.1f}pp, cobertura (menor caída) {max(0.0, (m0 - m1) / m0):.0%}")
