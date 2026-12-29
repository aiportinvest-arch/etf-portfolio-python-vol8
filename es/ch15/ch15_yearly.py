"""Capítulo 15: arma de antemano la tabla de 'años de acierto y de error' que se publicará (valores diarios de v2_fee2).

Para cada receta: el rendimiento de cada año, el de la base del mismo perfil y si la caída diaria de ese año rompió el presupuesto.
"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de pruebas del libro) no está definida. Sin ella, lea la salida guardada en ch15/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
P = {"A": ("A:AREV-O0-SR20", "A:C80-O0-S0", -0.25), "B": ("B:BREV-O0-S0", "B:C70-O0-S0", -0.18),
     "C": ("C:CREV-O0-S0", "C:C50-O0-S0", -0.12), "D-2": ("D:D2-O0-S0", "D:CDC-O0-S0", -0.15)}


def year_table(rx, bx, budget):
    s, b = nav[rx], nav[bx]
    ye_s, ye_b = s.groupby(s.index.year).last(), b.groupby(b.index.year).last()
    rows = []
    for y in ye_s.index:
        prev_s = ye_s.get(y - 1, s.iloc[0])
        prev_b = ye_b.get(y - 1, b.iloc[0])
        part = s.loc[str(y)]
        path = pd.concat([pd.Series([prev_s]), part.reset_index(drop=True)])
        mdd = float((path / path.cummax() - 1).min())   # caída máxima diaria medida dentro del año
        rows.append((y, ye_s[y] / prev_s - 1, ye_b[y] / prev_b - 1, mdd, mdd < budget))
    return rows


print("== 1. Receta contra base por año (%, 2007 desde el 3 de enero, 2026 hasta fin de octubre)")
summary = {}
for k, (rx, bx, bud) in P.items():
    rows = year_table(rx, bx, bud)
    win = sum(r[1] > r[2] for r in rows)
    over = [r[0] for r in rows if r[4]]
    summary[k] = (win, len(rows), over)
    if k == "D-2":
        print(f"{'año':<5}{'D-2':>7}{'estat70':>8}{'dif':>7}{'caída año':>11}  excede")
        for y, a, b, m, o in rows:
            print(f"{y:<5}{a * 100:>7.1f}{b * 100:>8.1f}{(a - b) * 100:>7.1f}{m * 100:>11.1f}  {'sí' if o else ''}")

print("\n== 2. Resumen por receta: años arriba de la base y años con caída diaria sobre el presupuesto")
for k, (win, n, over) in summary.items():
    print(f"{k:<4} arriba en {win}/{n} años, sobre presupuesto: {over if over else 'ninguno'}")

print("\n== 3. Punto de partida (reserva y en vivo, recuperación tras el fondo del 2020-03-23)")
scores = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv", encoding="utf-8-sig").drop_duplicates("cand").set_index("cand")
cols = {"A": "A:AREV-O0-SR20", "B": "B:BREV-O0-S0", "C": "C:CREV-O0-S0", "D-2": "D:D2-O0-S0", "D-1": "D:D1-O0-S0",
        "estat80": "A:C80-O0-S0", "estat70": "D:CDC-O0-S0", "estat50": "C:C50-O0-S0"}
print(f"{'':<7}{'resvDD':>8}{'vivoDD':>9}{'resv/a':>7}{'vivo/a':>8}  recuperación")
for k, c in cols.items():
    sc = scores.loc[c.split(":")[1]]
    s = nav[c].loc["2020-01-01":]
    low = s.loc["2020-03-01":"2020-03-31"].idxmin()
    after = s.loc[low:]
    rec = after[after >= s.loc[:low].max()].index[0]
    print(f"{k:<7}{sc.holdout_mdd_d:>8.1%}{sc.live_mdd_d:>9.1%}{sc.holdout_ann:>7.1%}{sc.live_ann:>8.1%}"
          f"  {len(after.loc[:rec]) - 1} días hábiles ({rec.date()})")
