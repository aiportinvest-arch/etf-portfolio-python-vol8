"""Capítulo 13: con valores diarios (v2_fee2/v2_navs.parquet), lista por episodio las caídas en vivo de D-2, D-1 y estática 70%.

Para cada episodio que pasa el presupuesto de -15%: pico, fondo, profundidad y recuperación; además, días hasta recuperar tras el 2020-03-23.
"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de pruebas del libro) no está definida. Sin ella, lea la salida guardada en ch13/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
COLS = {"D-2": "D:D2-O0-S0", "D-1": "D:D1-O0-S0", "estát. 70%": "D:CDC-O0-S0"}
BUDGET = -0.15


def live(s):
    """Corta el periodo en vivo (2020-01 a 2026-10) y antepone el último valor de 2019 como partida."""
    base = s.loc[:"2019-12-31"].iloc[-1:]
    return pd.concat([base, s.loc["2020-01-01":"2026-10-31"]])


def episodes(s, thr):
    """Por cada caída bajo el pico más honda que thr: (fecha del pico, del fondo, profundidad, recuperación)."""
    dd = s / s.cummax() - 1
    out, peak, i = [], s.index[0], 0
    while i < len(s):
        if dd.iloc[i] == 0:
            peak = s.index[i]
        elif dd.iloc[i] < thr:
            j = i
            while j < len(s) and dd.iloc[j] < 0:
                j += 1
            seg = dd.iloc[i:j]
            rec = s.index[j] if j < len(s) else None
            out.append((peak, seg.idxmin(), float(seg.min()), rec))
            i = j
            continue
        i += 1
    return out


def longest_underwater(s):
    dd, run, best = s / s.cummax() - 1, 0, 0
    for v in dd:
        run = run + 1 if v < 0 else 0
        best = max(best, run)
    return best


print("== 1. Episodios en vivo más allá del presupuesto de -15%")
for name, col in COLS.items():
    s = live(nav[col])
    for p, t, d, r in episodes(s, BUDGET):
        rec = f"recuperado {r.date()}" if r is not None else "sin recuperar a 2026-10"
        last_day = s.index.to_series().groupby(s.index.to_period("M")).transform("max")
        ms = s[s.index == last_day].loc[:r if r is not None else s.index[-1]]   # último día hábil de cada mes
        mdd_m = (ms / ms.cummax() - 1).loc[p:].min()
        print(f"{name:<10} pico {p.date()} -> fondo {t.date()}  diaria {d:.1%}  fin de mes {mdd_m:.1%}  {rec}")

print("\n== 2. Del fondo del 2020-03-23 de vuelta al pico anterior")
for name, col in COLS.items():
    s = live(nav[col])
    low = s.loc["2020-03-01":"2020-03-31"].idxmin()
    peak_val = s.loc[:low].max()
    after = s.loc[low:]
    rec = after[after >= peak_val].index[0]
    days = len(after.loc[:rec]) - 1
    print(f"{name:<10} fondo {low.date()}  recuperado {rec.date()}  {days} días hábiles")

print("\n== 3. Tramo más largo bajo un pico (en vivo, días hábiles)")
for name, col in COLS.items():
    print(f"{name:<9} {longest_underwater(live(nav[col]))}")

print("\n== 4. Caídas más hondas de D-1 después de 2020-03")
s = live(nav[COLS["D-1"]])
eps = [e for e in episodes(s, -0.10) if not (e[0] <= pd.Timestamp("2020-03-23") <= e[1])]
for p, t, d, r in eps:
    print(f"D-1 pico {p.date()} -> fondo {t.date()}  {d:.1%}")
