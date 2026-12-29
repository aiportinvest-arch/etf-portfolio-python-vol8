"""Capítulo 12: revisar cuál fue en realidad el rendimiento mensual de entrada de la prueba de retiros.

Lee (carpeta de pruebas del libro): work/withdraw_v2_inputs.parquet (entrada de la prueba), work/daily_v2.parquet (rendimientos diarios en KRW)
Las líneas 7-9 de sim/run_withdraw_v2.py separan todo clima (CREV) en reserva (CASH+KTB3) y resto, y reescalan cada parte.
Requiere la variable de entorno ETF_BOOK.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch12/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
inp = pd.read_parquet(BOOK / "work/withdraw_v2_inputs.parquet")
r = pd.read_parquet(BOOK / "work/daily_v2.parquet").fillna(0.0)
m = (1 + r).groupby(r.index.to_period("M")).prod() - 1
m = m.reindex(inp.index)

CREV = {"US_EQ": .20, "DIV": .10, "KR_EQ": .10, "KTB10": .20, "UST30H": .10,
        "GOLD": .10, "REIT": .05, "CASH": .10, "KTB3": .05}          # spec_v2.json línea 39
BUCKET = ("CASH", "KTB3")


def mix(w):
    return sum(m[a] * x for a, x in w.items()) / sum(w.values())


rest = {a: x for a, x in CREV.items() if a not in BUCKET}
cands = {"nueve casillas (15 adentro)": mix(CREV),
         "siete sin reserva, a 1": mix(rest),
         "solo reserva (CASH10+KTB3 5)": mix({a: CREV[a] for a in BUCKET})}
print("Periodo de entrada:", inp.index[0], "a", inp.index[-1], f"({len(inp)} meses)")
print("\n== 1. Qué mezcla iguala las columnas G_CREV y K_CREV de la entrada (mayor diferencia)")
for name, s in cands.items():
    print(f"{name:<28} G_CREV {np.abs(inp['G_CREV'] - s).max():.1e}   K_CREV {np.abs(inp['K_CREV'] - s).max():.1e}")
eq = sum(rest[a] for a in ("US_EQ", "DIV", "KR_EQ")) / sum(rest.values())
print(f"Parte en acciones de las siete casillas sin reserva: {eq:.1%}")

print("\n== 2. Tres mezclas con rendimientos mensuales 2007-01 a 2026-10 (reajuste mensual, sin costo de operación, KRW, antes de impuestos)")
win = slice(pd.Period("2007-01", "M"), pd.Period("2026-10", "M"))
rows = {"G_CREV (usada en fijo/salvag.)": inp["G_CREV"],
        "todo clima, nueve casillas": cands["nueve casillas (15 adentro)"],
        "G_C50 (estático 50% acciones)": inp["G_C50"]}
for name, s in rows.items():
    x = s[win]
    ann = (1 + x).prod() ** (12 / len(x)) - 1
    vol = x.std() * 12 ** 0.5
    nav = (1 + x).cumprod()
    mdd = (nav / nav.cummax() - 1).min()
    print(f"{name:<33} anual {ann:.2%}  vol {vol:.2%}  caída máx. fin de mes {mdd:.1%}")
print("\nSolo la regla de reserva (BKG) empieza con 15 apartados (run_withdraw_v2.py línea 12, wcore.py línea 7).")
