"""Capítulo 20: un colchón de efectivo: ¿cuánto recorta un 20% a tasa corta la caída de marzo de 2020?
Mezcla el valor diario de la receta B (v5_navs) con el rendimiento diario de tasa corta de la prueba (CASH). Sin rebalanceo.
Uso: ETF_BOOK=<carpeta de pruebas del libro> python ch20_buffer.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas, lea la salida guardada en ch20/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v5" / "v5_navs_primary.parquet")["B:BREV-O0-S0"].dropna()
cash = pd.read_parquet(BOOK / "work" / "daily_v5_ko.parquet")["CASH"]

a, b = "2020-01-01", "2020-12-31"
x = nav.loc[a:b] / nav.loc[:a].iloc[-1]                     # último día de 2019 = 1
c = (1 + cash.loc[a:b]).cumprod()
c = c.reindex(x.index).ffill()


def mdd(s):
    dd = s / s.cummax() - 1
    t = dd.idxmin()
    return dd.min(), s.loc[:t].idxmax().date(), t.date()


print("2020: reparto al cierre de 2019, sin tocarlo después")
for share in (1.0, 0.9, 0.8, 0.7):
    blend = share * x + (1 - share) * c
    d, pk, tr = mdd(blend)
    print(f"  receta B {share * 100:3.0f}% + tasa corta {100 - share * 100:3.0f}%: caída máxima {d * 100:6.2f}% ({pk} → {tr})")
d0, _, _ = mdd(x)
print(f"Multiplicación simple 0.8 × {d0 * 100:.1f}% = {0.8 * d0 * 100:.2f}%")
print(f"Rendimiento acumulado de la tasa corta en 2020: {(c.iloc[-1] - 1) * 100:.2f}%")
print("Frente al presupuesto de −18% de la receta B, la mezcla de 80% queda", "dentro" if mdd(0.8 * x + 0.2 * c)[0] > -0.18 else "fuera")

# mismo método para la caída al final del tramo en vivo (2026): reparto al cierre de 2025
a2, b2 = "2026-01-01", "2026-10-31"
x2 = nav.loc[a2:b2] / nav.loc[:a2].iloc[-1]
c2 = (1 + cash.loc[a2:b2]).cumprod().reindex(x2.index).ffill()
print("\nEnero a octubre de 2026: reparto al cierre de 2025, sin tocarlo después")
for share in (1.0, 0.8):
    d, pk, tr = mdd(share * x2 + (1 - share) * c2)
    print(f"  receta B {share * 100:3.0f}% + tasa corta {100 - share * 100:3.0f}%: caída máxima {d * 100:6.2f}% ({pk} → {tr})")
