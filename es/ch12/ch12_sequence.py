"""Capítulo 12: riesgo de secuencia de rendimientos y tamaño de una reserva en efectivo (biblioteca estándar, datos sintéticos).

Los diez rendimientos anuales son inventados como ilustración. No son el desempeño del mercado.
Los retiros se toman al inicio de cada año: 4 el primer año (4% de 100), con alza de 2% de inflación al año.
"""
SEQ = [-0.20, -0.08, 0.05, 0.10, 0.12, 0.06, 0.09, 0.15, 0.07, 0.08]   # sintético
INFL, RATE = 0.02, 0.04


def run(returns, rate=RATE, start=100.0):
    v, low, spent, path = start, start, 0.0, []
    for y, r in enumerate(returns):
        need = start * rate * (1 + INFL) ** y
        take = min(need, v)
        v = (v - take) * (1 + r)
        spent += take
        low = min(low, v)
        path.append(v)
    return v, low, spent, path


orders = {"malos al inicio": SEQ, "malos al final": SEQ[::-1],
          "malos en medio": SEQ[2:5] + SEQ[:2] + SEQ[5:]}
mean = sum(SEQ) / len(SEQ)
geo = 1.0
for r in SEQ:
    geo *= 1 + r
print(f"10 rendimientos sintéticos: media aritmética {mean:.1%}, media geométrica {geo ** 0.1 - 1:.2%} (en cualquier orden)")

print("\n== 1. Sin retiros, el orden no cambia el resultado")
for name, s in orders.items():
    print(f"{name:<16} tras 10 años {run(s, rate=0)[0]:6.1f}")

print("\n== 2. Con un retiro real de 4%, el orden decide el resultado")
print(f"{'orden':<16}{'10 años':>8}{'mínimo':>8}{'gasto total':>12}")
res = {}
for name, s in orders.items():
    end, low, spent, path = run(s)
    res[name] = end
    print(f"{name:<16}{end:>8.1f}{low:>8.1f}{spent:>10.1f}")
print(f"malos al inicio frente a malos al final: {res['malos al final'] - res['malos al inicio']:.1f} puntos")

print("\n== 3. Primeros dos años menos hondos (-0.10, -0.04; se bajan los dos últimos para conservar la media)")
soft = [-0.10, -0.04] + SEQ[2:8] + [SEQ[8] - 0.07, SEQ[9] - 0.07]
print(f"media aritmética {sum(soft) / 10:.1%}")
a, b = run(soft)[0], run(soft[::-1])[0]
print(f"malos al inicio {a:.1f}, malos al final {b:.1f}, brecha {b - a:.1f} puntos")

print("\n== 4. Según la tasa de retiro: saldo a los 10 años cuando los años malos llegan primero")
for rate in (0.03, 0.04, 0.05, 0.06):
    end, low, spent, _ = run(SEQ, rate=rate)
    print(f"retiro {rate:.0%}: a los 10 años {end:5.1f}, mínimo {low:5.1f}")

print("\n== 5. Tamaño de la reserva en efectivo (receta C: CD91 10 + KTB3 5)")
assets, spend = 500_000_000, 20_000_000
bucket = assets * (0.10 + 0.05)
print(f"activos KRW {assets / 1e6:,.0f}M, gasto anual KRW {spend / 1e6:,.0f}M (tasa de retiro {spend / assets:.0%})")
print(f"reserva KRW {bucket / 1e6:,.0f}M = {bucket / spend:.2f} años de gasto")
for yrs in (1, 2, 3):
    print(f"mantener {yrs} año(s) de gasto toma {yrs * spend / assets:.0%} de los activos")
