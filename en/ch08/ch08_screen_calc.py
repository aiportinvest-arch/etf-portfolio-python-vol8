"""Chapter 8: port the formulas of the fees-and-dividends screen (app/etfcost.html) and the ETF tax-timing screen (app/tax.html)
to Python and reproduce the numbers on screen. Standard library only (inputs are example values)."""


def sim(init, contrib, years, rate):          # pay in at the start of each year, grow once a year (etfcost.html:38)
    v = [init]
    for _ in range(years):
        v.append((v[-1] + contrib) * (1 + rate))
    return v


def etfcost(init, contrib, years, g, ter, dy, tax, td):
    rn = g - ter - td - dy * tax                  # etfcost.html:42
    e0, e1 = sim(init, contrib, years, g)[-1], sim(init, contrib, years, rn)[-1]
    dec = {"TER only": sim(init, contrib, years, g - ter)[-1], "TD only": sim(init, contrib, years, g - td)[-1],
           "Div. tax": sim(init, contrib, years, g - dy * tax)[-1]}
    return rn, e0, e1, dec


won = lambda x: f"KRW {x:,.0f}"
print("[Fees & dividends] KRW 10M initial, 6M a year, 20 years, gross 7%, TER 0.35%, div. 2%, div. tax 15.4%, TD 0.10%")
rn, e0, e1, dec = etfcost(10_000_000, 6_000_000, 20, 0.07, 0.0035, 0.02, 0.154, 0.001)
print(f"  net annual return {rn:.2%}")
print(f"  end without costs {won(e0)}, with costs {won(e1)}, drag {won(e0 - e1)} ({(e0 - e1) / e0:.1%})")
for k, v in dec.items():
    print(f"  {k:<8} end value {won(v)}, drag {won(e0 - v)}")
print(f"  sum of the three drags {won(sum(e0 - v for v in dec.values()))} (minus the all-at-once drag: {won(sum(e0 - v for v in dec.values()) - (e0 - e1))})")
for label, t in (("dividend tax 0% (as inside a pension or ISA)", 0.0), ("dividend 4%, dividend tax 15.4%", None)):
    rn2, a, b, _ = etfcost(10_000_000, 6_000_000, 20, 0.07, 0.0035, 0.04 if t is None else 0.02, 0.154 if t is None else t, 0.001)
    print(f"  {label}: net return {rn2:.2%}, drag {won(a - b)}")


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
    rows = {"ISA (excess taxed apart)": (pos(P - isa_lim) * isa_rate, 0),
            "Pension (IRP / savings)": (V * pen_rate, min(A, cr_lim) * cr_rate),
            "General: domestic equity": (D * div, 0),
            "General: other domestic": ((pos(G) + D) * div, 0),
            "General: foreign-listed": (D * fdiv + pos(G - ded) * fr, 0)}
    return V, G, D, {k: (t, V - t, c, V - t + c) for k, (t, c) in rows.items()}


print("\n[ETF tax timing] defaults: KRW 10 million, 10 years, price 6%, dividend 2%")
V, G, D, rows = tax_screen()
print(f"  pre-tax end value {won(V)} = principal + price gain {won(G)} + dividends {won(D)}")
for k, (t, after, c, net) in sorted(rows.items(), key=lambda kv: -kv[1][3]):
    print(f"  {k:<25} tax {won(t):>13}  after {won(after):>14}  credit {won(c):>13}  incl. credit {won(net):>14}")
for cr in (0.132, 0.0):
    V, G, D, rows = tax_screen(cr_rate=cr)
    k = "Pension (IRP / savings)"
    best = max(rows, key=lambda x: rows[x][3])
    print(f"  tax-credit rate {cr:.1%}: pension incl. credit {won(rows[k][3])}, largest account = {best}")
V, G, D, rows = tax_screen(Y=30)
print(f"  at 30 years: pre-tax {won(V)}, foreign-listed tax {won(rows['General: foreign-listed'][0])}, other domestic tax {won(rows['General: other domestic'][0])}")
