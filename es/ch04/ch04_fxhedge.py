# ch04_fxhedge.py - llevar a Python calc() de la pantalla de escenarios de cobertura (fxhedge.html) y cotejarla
# Sin datos; solo biblioteca estándar. Los números son aritmética de escenarios, no un pronóstico.


def calc(A, Y, r, h, fx0, fx1):
    """calc() de fxhedge.html: sin cobertura = rendimiento local x cambio del tipo; con cobertura = composición de (rendimiento - costo)"""
    fx_at = lambda y: fx0 * (fx1 / fx0) ** (y / Y)      # trayectoria geométrica y pareja del inicio al final
    un = [A * (1 + r) ** y * fx_at(y) / fx0 for y in range(Y + 1)]
    he = [A * (1 + r - h) ** y for y in range(Y + 1)]
    be_fx = fx0 * ((1 + r - h) / (1 + r)) ** Y           # tipo final con el que ambos valores finales son iguales
    return un, he, be_fx


def report(title, A, Y, r, h, fx0, fx1):
    un, he, be = calc(A, Y, r, h, fx0, fx1)
    print(f"== {title}: monto {A:,.0f} KRW, {Y} años, rendimiento {r:.1%}, costo de cobertura {h:.1%}, tipo inicial {fx0:,.0f}")
    print(f"Tipo final {fx1:,.0f}: sin cobertura {un[-1]:,.0f} / con cobertura {he[-1]:,.0f} / diferencia {un[-1] - he[-1]:,.0f}")
    print(f"Tipo de equilibrio {be:,.0f} (frente al inicial {be / fx0 - 1:+.1%})")
    print("Escenario (cambio del tipo final) | sin cobertura | con cobertura | diferencia")
    for c in (-0.2, -0.1, 0.0, 0.1, 0.2):
        u, e, _ = calc(A, Y, r, h, fx0, fx0 * (1 + c))
        print(f"  {c:+.0%} ({fx0 * (1 + c):,.0f}) | {u[-1]:,.0f} | {e[-1]:,.0f} | {u[-1] - e[-1]:+,.0f}")
    print()


# 1) Valores iniciales: KRW 10 millones, 5 años, 7%, costo 0.5%, 1,350 -> 1,350
report("Valores iniciales", 10_000_000, 5, 0.07, 0.005, 1350, 1350)

# 2) Cobertura cara: KRW 100 millones, 10 años, 7%, costo 2%, 1,400 -> 1,400
report("Cobertura al 2%", 100_000_000, 10, 0.07, 0.02, 1400, 1400)

# 3) Cuánto se aleja el tipo de equilibrio del inicial según costo y plazo (inicio 1,400, rendimiento 7%)
print("Tipo de equilibrio vs. inicial (filas: costo; columnas: plazo)")
years = (1, 3, 5, 10, 20)
print("Costo | " + " | ".join(f"{y}a" for y in years))
for h in (0.005, 0.01, 0.02, 0.03):
    cells = [calc(1, y, 0.07, h, 1400, 1400)[2] / 1400 - 1 for y in years]
    print(f"{h:.1%} | " + " | ".join(f"{c:+.1%}" for c in cells))

# 4) Valores anuales del gráfico 01: valores iniciales con solo el tipo final en 1,215 (won 10% más fuerte)
un, he, _ = calc(10_000_000, 5, 0.07, 0.005, 1350, 1215)
print("\nAño | sin cobertura | con cobertura (tipo final 1,215)")
for y, (u, e) in enumerate(zip(un, he)):
    print(f"{y} | {u:,.0f} | {e:,.0f}")
