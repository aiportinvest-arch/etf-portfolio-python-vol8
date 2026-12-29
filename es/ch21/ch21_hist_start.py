"""Capítulo 21: riesgo de secuencia en las trayectorias históricas de 96 meses de inicio (2007-01 a 2014-12).
Entrada: ETF_BOOK/results/v2/withdraw_v2_hist.csv (una fila por mes de inicio, valores reales, inicio 100)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas, lea la salida guardada en ch21/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
h = pd.read_csv(BOOK / "results" / "v2" / "withdraw_v2_hist.csv")
h = h[h["set"] == "main"].copy()
h["year"] = h["start"].str[:4]
NAME = {"CREV": "Todo clima", "C50": "Acciones 50%"}
RULE = {"W": "Real fijo", "GR": "Salvaguarda", "BKG": "Salv.+reserva"}

print("1) Por regla (96 inicios, real, inicio 100): ruina, mínimo, final mediano, peor final, año más flaco")
g = h.groupby(["alloc", "rate", "rule"]).agg(n=("start", "count"), ruined=("ruined", "sum"),
                                             min_worst=("min_real_w", "min"), end_med=("end_real_w", "median"),
                                             end_worst=("end_real_w", "min"), miny_worst=("min_y", "min"))
for (a, r, u), row in g.iterrows():
    print(f"  {NAME[a]:12s} {r:.0%} {RULE[u]:13s} n {row.n:2.0f} ruina {row.ruined:.0f} mín {row.min_worst:5.1f}"
          f" final med {row.end_med:4.0f} peor {row.end_worst:4.0f} flaco {row.miny_worst:4.2f}")

x = h[(h.rate == 0.04) & (h.rule == "W")]
print("\n2) 4% real fijo: dos meses de inicio")
for a in ("C50", "CREV"):
    y = x[x.alloc == a].set_index("start")
    for s in ("2007-11", "2009-03"):
        r = y.loc[s]
        print(f"  {NAME[a]:12s} inicio {s}: {r.years:4.1f} años, mínimo real {r.min_real_w:5.1f}, final real {r.end_real_w:5.0f}")

print("\n3) 4% real fijo: mediana por año de inicio (mínimo / final)")
t = x.groupby(["year", "alloc"]).agg(mn=("min_real_w", "median"), end=("end_real_w", "median")).unstack()
for yr, r in t.iterrows():
    print(f"  {yr}: acciones 50% {r[('mn', 'C50')]:5.1f} / {r[('end', 'C50')]:4.0f}   todo clima {r[('mn', 'CREV')]:5.1f} / {r[('end', 'CREV')]:4.0f}")

print("\n4) 4% real fijo: los cinco inicios con menor patrimonio real")
for a in ("C50", "CREV"):
    w = x[x.alloc == a].nsmallest(5, "min_real_w")
    print(f"  {NAME[a]:12s} " + ", ".join(f"{s}({m:.1f})" for s, m in zip(w.start, w.min_real_w)))
under90 = x.groupby("alloc").apply(lambda d: (d.min_real_w < 90).sum(), include_groups=False)
print(f"\n5) Inicios que bajaron de 90 en términos reales: acciones 50% {under90['C50']}, todo clima {under90['CREV']} (de 96)")
