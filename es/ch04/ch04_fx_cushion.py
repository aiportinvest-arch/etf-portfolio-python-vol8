# ch04_fx_cushion.py - volver a medir las caídas de SPY por crisis en USD y en KRW (cotejo con la Figura 4-6)
# Lee: ETF_BOOK/data/us/adjclose.parquet (cierre ajustado de SPY), ETF_BOOK/data/fx/close.parquet (KRW=X, KRW por USD)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de prueba del libro, lea la salida guardada en ch04/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

spy = pd.read_parquet(BOOK / "data" / "us" / "adjclose.parquet")["SPY"].dropna()
fx = pd.read_parquet(BOOK / "data" / "fx" / "close.parquet")["KRW=X"].dropna()
fx = fx.reindex(spy.index).ffill()          # alinear a días de negociación de EE. UU.; llenar huecos con el tipo anterior
krw = spy * fx                              # valor de SPY comprado en KRW

CRISES = [("crisis financiera 2008", "2007-10-01", "2009-12-31"),
          ("desplome COVID 2020", "2020-01-01", "2020-12-31"),
          ("alzas de tasas 2022", "2022-01-01", "2022-12-31")]
BOOK_VALUES = {"crisis financiera 2008": (-55.2, -27.9), "desplome COVID 2020": (-33.7, -30.2),
               "alzas de tasas 2022": (-24.5, -17.6)}


def worst_drawdown(x):
    """Caída máxima dentro del tramo, con las fechas de su pico y su piso"""
    dd = x / x.cummax() - 1
    trough = dd.idxmin()
    peak = x.loc[:trough].idxmax()
    return dd.min(), peak, trough


print("Crisis | caída en USD | caída en KRW | colchón | libro (USD/KRW) | cotejo")
rows = []
for name, a, b in CRISES:
    d_usd, p_usd, t_usd = worst_drawdown(spy[a:b])
    d_krw, p_krw, t_krw = worst_drawdown(krw[a:b])
    cushion = (d_krw - d_usd) * 100
    bu, bk = BOOK_VALUES[name]
    ok = round(d_usd * 100, 1) == bu and round(d_krw * 100, 1) == bk
    print(f"{name} | {d_usd:+.1%} | {d_krw:+.1%} | {cushion:.1f} pp | {bu}/{bk} | {'igual' if ok else 'difiere'}")
    rows.append((name, p_usd, t_usd, p_krw, t_krw))

print()
print("Fechas de pico y piso y movimiento del USD/KRW entre ellas (tramo de la caída en USD)")
for name, p_usd, t_usd, p_krw, t_krw in rows:
    f0, f1 = fx.loc[p_usd], fx.loc[t_usd]
    print(f"{name}: pico USD {p_usd.date()} -> piso {t_usd.date()}, "
          f"USD/KRW {f0:,.0f} -> {f1:,.0f} ({f1 / f0 - 1:+.1%})")
    print(f"{'':>4}pico KRW {p_krw.date()} -> piso {t_krw.date()}")

print()
print("Debilidad del won necesaria si pico y piso cayeran los mismos días = (1+caída KRW)/(1+caída USD)-1")
for name, a, b in CRISES:
    d_usd = worst_drawdown(spy[a:b])[0]
    d_krw = worst_drawdown(krw[a:b])[0]
    print(f"{name}: {(1 + d_krw) / (1 + d_usd) - 1:+.1%}")
