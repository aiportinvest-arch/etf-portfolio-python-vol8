"""Capítulo 21: cómo se mueve una salvaguarda de gasto en una trayectoria (ejemplo sintético, no son datos reales).
Simplificado a años. Inicio 100, retiro del primer año 5, inflación 2.5% anual. Salvaguarda: recorta el gasto 10% si la
tasa de retiro pasa de 1.2 veces la inicial y lo sube 10% bajo 0.8 veces (la regla GR del motor, en forma anual)."""

INFL = 0.025
RATE = 0.05
# 30 años sintéticos: caídas juntas en los 3 primeros (mal orden), luego se repiten los mismos cinco años.
BAD_START = [-0.18, -0.08, 0.03]
CYCLE = [0.12, 0.06, 0.14, -0.04, 0.10]
RETS = BAD_START + CYCLE * 5 + [0.06, 0.05]
assert len(RETS) == 30


def run(rets, rule):
    w, spend, cut, raise_ = 100.0, RATE * 100, 0, 0
    real_spend, low = [], 100.0
    for y, r in enumerate(rets):
        if y > 0:
            spend *= 1 + INFL
            if rule == "GR":
                now = spend / w
                if now > RATE * 1.2:
                    spend *= 0.9; cut += 1
                elif now < RATE * 0.8:
                    spend *= 1.1; raise_ += 1
        w = max(w - spend, 0.0)          # el dinero del año se saca al inicio del año
        w *= 1 + r
        deflator = (1 + INFL) ** (y + 1)
        real_spend.append(spend / (1 + INFL) ** y)
        low = min(low, w / deflator)
        if w <= 0:
            return dict(ruin=y + 1, end=0.0, low=0.0, spend=real_spend, cut=cut, raise_=raise_)
    return dict(ruin=None, end=w / (1 + INFL) ** 30, low=low, spend=real_spend, cut=cut, raise_=raise_)


def geo(rets):
    g = 1.0
    for r in rets:
        g *= 1 + r
    return g ** (1 / len(rets)) - 1


print(f"Trayectoria sintética: media geométrica {geo(RETS):.2%} anual, primeros 3 años {(1 - 0.18) * (1 - 0.08) * 1.03 - 1:+.1%}")
for label, rets in (("Mal orden (caídas primero)", RETS), ("Mismos rendimientos al revés (caídas al final)", RETS[::-1])):
    print(f"\n[{label}]")
    for rule in ("W", "GR"):
        o = run(rets, rule)
        name = "Real fijo  " if rule == "W" else "Salvaguarda"
        sp = o["spend"]
        tail = f"ruina en el año {o['ruin']}" if o["ruin"] else f"final real {o['end']:6.1f}"
        print(f"  {name}: {tail}, mínimo {o['low']:5.1f}\n    gasto real {min(sp):4.2f} a {max(sp):4.2f},"
              f" total 30 años {sum(sp):6.1f}, recortes {o['cut']}, subidas {o['raise_']}")
o = run(RETS, "GR")
print("\nMal orden con salvaguarda, gasto real por año (primeros 12):")
print("  " + " ".join(f"{x:4.2f}" for x in o["spend"][:12]))
