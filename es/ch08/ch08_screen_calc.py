"""Capítulo 8: porta a Python las fórmulas de la pantalla de comisiones y dividendos (app/etfcost.html) y de la de impuestos
(app/tax.html) y reproduce sus números. Solo biblioteca estándar (las entradas son ejemplos)."""


def sim(init, contrib, years, rate):          # aporte al inicio de cada año, crece una vez al año (etfcost.html:38)
    v = [init]
    for _ in range(years):
        v.append((v[-1] + contrib) * (1 + rate))
    return v


def etfcost(init, contrib, years, g, ter, dy, tax, td):
    rn = g - ter - td - dy * tax                  # etfcost.html:42
    e0, e1 = sim(init, contrib, years, g)[-1], sim(init, contrib, years, rn)[-1]
    dec = {"Solo TER": sim(init, contrib, years, g - ter)[-1], "Solo TD": sim(init, contrib, years, g - td)[-1],
           "Imp. div.": sim(init, contrib, years, g - dy * tax)[-1]}
    return rn, e0, e1, dec


won = lambda x: f"KRW {x:,.0f}"
print("[Comisiones y div.] KRW 10M, 6M al año, 20 años, bruto 7%, TER 0.35%, div. 2%, imp. 15.4%, TD 0.10%")
rn, e0, e1, dec = etfcost(10_000_000, 6_000_000, 20, 0.07, 0.0035, 0.02, 0.154, 0.001)
print(f"  rendimiento anual neto {rn:.2%}")
print(f"  final sin costos {won(e0)}, con costos {won(e1)}, lastre {won(e0 - e1)} ({(e0 - e1) / e0:.1%})")
for k, v in dec.items():
    print(f"  {k:<9} valor final {won(v)}, lastre {won(e0 - v)}")
print(f"  suma de los tres lastres {won(sum(e0 - v for v in dec.values()))} (menos el lastre conjunto: {won(sum(e0 - v for v in dec.values()) - (e0 - e1))})")
for label, t in (("impuesto a dividendos 0% (como en pensión o ISA)", 0.0), ("dividendo 4%, impuesto 15.4%", None)):
    rn2, a, b, _ = etfcost(10_000_000, 6_000_000, 20, 0.07, 0.0035, 0.04 if t is None else 0.02, 0.154 if t is None else t, 0.001)
    print(f"  {label}: rend. neto {rn2:.2%}, lastre {won(a - b)}")


def tax_screen(A=10_000_000, Y=10, rp=0.06, dy=0.02, other=0, isa_lim=2_000_000, isa_rate=0.099, cr_lim=9_000_000,
               cr_rate=0.165, pen_rate=0.055, div=0.154, fdiv=0.15, fr=0.22, ded=2_500_000):
    V, D, lastD = A, 0.0, 0.0                    # tax.html:48-51
    for _ in range(Y):
        lastD = V * dy
        D += lastD
        V *= 1 + rp + dy
    P = V - A
    G = P - D
    pos = lambda x: max(0.0, x)
    rows = {"ISA (exceso aparte)": (pos(P - isa_lim) * isa_rate, 0),
            "Pensión (IRP / ahorro)": (V * pen_rate, min(A, cr_lim) * cr_rate),
            "General: acciones de Corea": (D * div, 0),
            "General: otros de Corea": ((pos(G) + D) * div, 0),
            "General: listados fuera": (D * fdiv + pos(G - ded) * fr, 0)}
    return V, G, D, {k: (t, V - t, c, V - t + c) for k, (t, c) in rows.items()}


print("\n[Impuestos del ETF] por defecto: KRW 10 millones, 10 años, precio 6%, dividendo 2%")
V, G, D, rows = tax_screen()
print(f"  valor antes de impuestos {won(V)} = principal + ganancia {won(G)} + dividendos {won(D)}")
for k, (t, after, c, net) in sorted(rows.items(), key=lambda kv: -kv[1][3]):
    print(f"  {k:<26} imp. {won(t):>13}  neto {won(after):>14}  crédito {won(c):>13}  con crédito {won(net):>14}")
for cr in (0.132, 0.0):
    V, G, D, rows = tax_screen(cr_rate=cr)
    k = "Pensión (IRP / ahorro)"
    best = max(rows, key=lambda x: rows[x][3])
    print(f"  tasa de crédito {cr:.1%}: pensión con crédito {won(rows[k][3])}, cuenta mayor = {best}")
V, G, D, rows = tax_screen(Y=30)
print(f"  a 30 años: antes de imp. {won(V)}, imp. listados fuera {won(rows['General: listados fuera'][0])}, otros de Corea {won(rows['General: otros de Corea'][0])}")
