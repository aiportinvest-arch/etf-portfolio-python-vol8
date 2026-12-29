"""Capítulo 19: rendimientos por año y dos grandes caídas de la receta A, el mismo núcleo sin satélite y la mezcla fija 80% acciones.
Lee los valores diarios de la segunda prueba (v2_navs). Uso: ETF_BOOK=<carpeta de pruebas del libro> python ch19_years.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas, lea la salida guardada en ch19/out/.")
    sys.exit(2)
navs = pd.read_parquet(Path(os.environ["ETF_BOOK"]) / "results" / "v2" / "v2_navs.parquet")
COLS = {"A:AREV-O0-SR20": "Receta A", "A:AREV-O0-S0": "Solo núcleo", "A:C80-O0-S0": "Fija 80%"}
nv = navs[list(COLS)].dropna()

# 1) rendimientos por año calendario (2026 hasta fin de octubre)
ye = nv.resample("YE").last()
first = nv.iloc[[0]].copy(); first.index = [nv.index[0] - pd.Timedelta(days=1)]
first.iloc[0] = 1.0                                    # los valores empiezan en 1
yr = pd.concat([first, ye]).pct_change().dropna()
yr.index = yr.index.year
print("Rendimiento por año calendario (%)")
print("año   " + "  ".join(f"{v:>11}" for v in COLS.values()))
for y, r in yr.iterrows():
    print(f"{y}  " + "  ".join(f"{r[c] * 100:11.1f}" for c in COLS))
TRAMO = {"design": "diseño", "holdout": "reserva", "live": "en vivo"}
for name, (a, b) in {"design": (2007, 2014), "holdout": (2015, 2019), "live": (2020, 2026)}.items():
    s = yr.loc[a:b, "A:AREV-O0-SR20"]
    print(f"Peor año de la receta A, tramo {TRAMO[name]}: {s.idxmin()} {s.min() * 100:+.1f}%")


# 2) profundidad de máximo a mínimo y días hábiles del mínimo al máximo anterior
def episode(x, peak_day, trough_day):
    pk = x.loc[:peak_day].max()
    depth = x.loc[trough_day] / pk - 1
    after = x.loc[trough_day:]
    back = after[after >= pk]
    days = len(after.loc[:back.index[0]]) - 1 if len(back) else None
    return depth, days


print("\nCaída desde el máximo anterior y días hábiles para recuperar")
for a, b in (("2020-02-19", "2020-03-23"), ("2026-06-22", "2026-10-26")):
    cells = []
    for c, n in COLS.items():
        d, k = episode(nv[c], a, b)
        cells.append(f"{n} {d * 100:6.1f}% / {'sin recuperar' if k is None else str(k) + ' días'}")
    print(f"{a} → {b}: " + " | ".join(cells))

# 3) fechas de la caída máxima diaria en vivo (máximo tomado dentro del tramo)
for c, n in COLS.items():
    x = nv[c].loc["2020-01-01":]
    dd = x / x.cummax() - 1
    t = dd.idxmin()
    print(f"{n}: caída máxima en vivo {dd.min() * 100:.1f}% (máximo {x.loc[:t].idxmax().date()}, mínimo {t.date()})")
