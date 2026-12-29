"""Capítulo 7: compara la rotación y el rendimiento de dos satélites con datos sintéticos (3 mejores cada mes / 2 mejores cada trimestre solo con régimen encendido).
No es desempeño real. Solo biblioteca estándar. Se corre dos veces, con fuerza de tendencia rho = 0 y 0.3."""
import random
import statistics as st

N, T, COST = 27, 144, 0.001          # 27 candidatos, 144 meses, 0.1% por lado


def make(rho, seed=7):
    g = random.Random(seed)
    mkt, assets = [], [[] for _ in range(N)]
    for t in range(T):
        m = 0.007 + (rho * mkt[-1] if mkt else 0) + g.gauss(0, 0.04)     # rho > 0 arrastra algo del mes anterior
        mkt.append(m)
        for i in range(N):
            assets[i].append(0.8 * m + g.gauss(0.0, 0.05))
    return mkt, assets


def mom(x, t, a, b):                  # rendimiento a-menos-b hasta t (sin los últimos b meses)
    p = 1.0
    for k in range(t - a, t - b):
        p *= 1 + x[k]
    return p - 1


def stats(rets, turn):
    val, peak, mdd = 1.0, 1.0, 0.0
    for x in rets:
        val *= 1 + x
        peak = max(peak, val)
        mdd = min(mdd, val / peak - 1)
    yrs = len(rets) / 12
    return val ** (1 / yrs) - 1, turn / yrs, mdd


def run(mkt, assets, rule):
    hold, turn, on_months, rets = {}, 0.0, 0, []
    for t in range(12, T):
        if rule == "equal":
            w = {i: 1 / N for i in range(N)} if not hold else hold
        elif rule == "top3":
            sc = sorted(range(N), key=lambda i: -(mom(assets[i], t, 12, 1) + mom(assets[i], t, 6, 1)) / 2)
            w = {i: 1 / 3 for i in sc[:3]}
        else:                         # régimen: solo con el mercado sobre su media de 10 meses y rendimiento de 12 meses > 0
            lv = [1.0]
            for x in mkt[:t]:
                lv.append(lv[-1] * (1 + x))
            on = lv[-1] > st.mean(lv[-10:]) and mom(mkt, t, 12, 0) > 0
            on_months += on
            if t % 3 == 0 or not hold or on != bool(hold):
                basket = range(5)
                sc = sorted(basket, key=lambda i: -(mom(assets[i], t, 12, 1) + mom(assets[i], t, 6, 1)) / 2)
                w = {i: 0.5 for i in sc[:2]} if on else {}
            else:
                w = hold
        dw = sum(abs(w.get(i, 0) - hold.get(i, 0)) for i in set(w) | set(hold))
        turn += dw / 2 if rule != "equal" or hold else 0
        ret = sum(x * assets[i][t] for i, x in w.items())
        rets.append(ret - dw * COST)                    # los meses apagados van en efectivo (rendimiento 0)
        g = 1 + ret                   # deriva de pesos
        hold = {i: x * (1 + assets[i][t]) / g for i, x in w.items()} if w else {}
    return rets, turn, on_months


for rho in (0.0, 0.3):
    mkt, assets = make(rho)
    print(f"[fuerza de tendencia rho = {rho}] media mensual del mercado {st.mean(mkt):+.2%}, volatilidad mensual {st.stdev(mkt):.2%}")
    print("  regla del satélite           | solo: rend.  rot.  caída máx | núcl. 80+sat. 20: rend. rot. caída")
    for name, rule in (("iguales (los 27, mantener)", "equal"), ("3 mejores, mensual", "top3"), ("2 mejores, trim., régimen", "regime")):
        rets, turn, on = run(mkt, assets, rule)
        a = stats(rets, turn)
        b = stats([0.8 * mkt[t] + 0.2 * x for t, x in zip(range(12, T), rets)], 0.2 * turn)
        print(f"  {name:<28} | {a[0]:+7.1%} {a[1]:6.2f} {a[2]:+7.1%}    | {b[0]:+7.1%} {b[1]:6.2f} {b[2]:+7.1%}")
    c = stats(mkt[12:], 0)
    print(f"  (solo núcleo: índice de mercado)                              | {c[0]:+7.1%} {c[1]:6.2f} {c[2]:+7.1%}")
    print(f"  meses con régimen encendido: {on}/{T - 12} ({on / (T - 12):.0%})\n")
