"""Cap. 23: pasa a Python la repetición diaria del panel 01 de la pantalla de compra escalonada (tsCompute en app/dca.html)
y calcula los montos finales de comprar de golpe y escalonado
para el mes de inicio que la pantalla elige primero y para todos los meses de inicio.
Entrada: ETF_SITE/data/etf/lab.json (últimos 504 días hábiles, índice 100 en el primer valor)"""
import json, os, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea las salidas en ch23/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
LB = json.loads((SITE / "data" / "etf" / "lab.json").read_text(encoding="utf-8"))
ANN = 252
tdn = lambda n: max(1, round(n * ANN / 365))  # días calendario -> días hábiles


def series(k):
    a = LB["assets"][k]
    return LB["dates"][a["start"]:a["start"] + len(a["c"])], a["c"]


def month_starts(dates):
    N = len(dates)
    return [i for i in range(N - tdn(45)) if i == 0 or dates[i][:7] != dates[i - 1][:7]]


def ts_compute(c, s, H, amt):
    N = len(c); u0 = amt / c[s]
    buys = [s + tdn(30) * k for k in range(H) if s + tdn(30) * k <= N - 1]
    units = invested = 0.0; bi = 0; lump = dca = None
    for q in range(s, N):
        while bi < len(buys) and buys[bi] <= q:
            units += (amt / H) / c[buys[bi]]; invested += amt / H; bi += 1
        lump = u0 * c[q]; dca = units * c[q] + (amt - invested)
    return lump, dca, len(buys)


AMT, H = 12000, 12
print(f"Datos {LB['dates'][0]} a {LB['dates'][-1]} ({len(LB['dates'])} días hábiles); compra cada tdn(30) = {tdn(30)} días")
for k in ("TIGERUS500", "KODEX200"):
    dates, c = series(k)
    MS = month_starts(dates)
    target = len(c) - ANN - 1
    first = min(MS, key=lambda x: abs(x - target))  # el mes de inicio que la pantalla elige primero
    lump, dca, nb = ts_compute(c, first, H, AMT)
    print(f"\n[{k}] {len(MS)} meses de inicio. Por defecto {dates[first]}: de golpe {lump:,.0f}, escal. {dca:,.0f}, compras {nb}/{H}")
    rows = [(dates[s],) + ts_compute(c, s, H, AMT) for s in MS]
    full = [r for r in rows if r[3] == H]
    win = sum(r[2] > r[1] for r in rows)
    print(f"  Todos los inicios: escalonada arriba en {win}/{len(rows)} ({win / len(rows):.0%}); las 12 compras en {len(full)}")
    worst = min(rows, key=lambda r: r[1])
    best = max(rows, key=lambda r: r[1])
    print(f"  Peor inicio de golpe {worst[0]}: de golpe {worst[1]:,.0f}, escal. {worst[2]:,.0f} (compras {worst[3]})")
    print(f"  Mejor inicio de golpe {best[0]}: de golpe {best[1]:,.0f}, escal. {best[2]:,.0f} (compras {best[3]})")
    print("  Por mes de inicio, primeros 6 (de golpe/escal.): " + "; ".join(f"{d} {l:,.0f}/{p:,.0f}" for d, l, p, _ in rows[:6]))
