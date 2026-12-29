"""Capítulo 10: recalcular el juicio de régimen (regime_on) y la selección del satélite (pick2) del motor del libro.

Lee (carpeta de pruebas del libro): work/daily_v2.parquet (rendimientos diarios en KRW), data/us/adjclose.parquet (cierre de SPY en USD)
Las reglas se copian de las líneas 37-47 del motor de pruebas sim/engine_v2.py. Requiere la variable de entorno ETF_BOOK.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch10/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
r = pd.read_parquet(BOOK / "work/daily_v2.parquet").fillna(0.0)
spy = pd.read_parquet(BOOK / "data/us/adjclose.parquet")["SPY"].reindex(r.index).ffill()
me = pd.DatetimeIndex(r.groupby(r.index.to_period("M")).apply(lambda x: x.index[-1]).values)
mret = (1 + r).groupby(r.index.to_period("M")).prod() - 1
mret.index = me
SAT_POOL = ("NQ", "SOX", "TECH", "GROW", "KR_EQ")


def regime(t):
    """Encendido = SPY (USD) sobre su media de 200 días + rendimiento 12-1 > 0 + volatilidad de 60 días < 25%."""
    s = spy.loc[:t]
    if len(s) < 260:
        return False, np.nan, np.nan, np.nan
    su = s.resample("ME").last().pct_change().dropna()
    mom = (1 + su.iloc[-12:-1]).prod() - 1
    vol = s.pct_change().iloc[-60:].std() * np.sqrt(252)
    gap = s.iloc[-1] / s.iloc[-200:].mean() - 1
    return bool(gap > 0 and mom > 0 and vol < 0.25), gap, mom, vol


def scores(t):
    """(rendimiento 12-1 + rendimiento 6-1) / 2 de las cinco canastas de crecimiento, en KRW."""
    m = mret.loc[:t, list(SAT_POOL)]
    return {a: (((1 + m[a].iloc[-12:-1]).prod() - 1) + ((1 + m[a].iloc[-6:-1]).prod() - 1)) / 2
            for a in SAT_POOL}


print("== Juicio de régimen en los días de decisión (fin de mes). Fija las tenencias del mes siguiente")
print(f"{'fecha':<12}{'vs 200d':>10}{'rend.12-1':>10}{'vol. 60d':>11}  juicio")
for a, b in [("2020-01-01", "2020-07-31"), ("2026-03-01", "2026-09-30")]:
    for t in me[(me >= a) & (me <= b)]:
        on, gap, mom, vol = regime(t)
        print(f"{t.date()!s:<12}{gap:>10.1%}{mom:>10.1%}{vol:>11.1%}  {'on' if on else 'off'}")
    print("-" * 52)

t = me[me <= "2026-09-30"][-1]
sc = scores(t)
print(f"\n== {t.date()} puntajes de las canastas de crecimiento (fin de trimestre: se vuelven a elegir los nombres)")
for a, v in sorted(sc.items(), key=lambda kv: -kv[1]):
    print(f"{a:<6} {v:+.1%}")
top2 = sorted(sorted(sc, key=sc.get, reverse=True)[:2])
print("2 primeras:", top2, "-> en Corea se mantienen como K200TR (KR_EQ) y TIGERSEMI (SOX)")

print("\n== Meses con el régimen encendido, meses de tenencia 2007-01 a 2026-10")
dec = me[(me >= "2006-12-01") & (me <= "2026-09-30")]
hold = (dec.to_period("M") + 1)                     # el mes siguiente al día de decisión es el mes de tenencia
flags = pd.Series([regime(t)[0] for t in dec], index=hold)
print(f"encendido {flags.sum()} de {len(flags)} meses ({flags.mean():.0%})")
switch = int((flags != flags.shift()).iloc[1:].sum())
print(f"cambios on<->off: {switch} ({switch / (len(flags) / 12):.1f} al año en promedio)")
for y0, y1 in [(2007, 2014), (2015, 2019), (2020, 2026)]:
    f = flags[(flags.index.year >= y0) & (flags.index.year <= y1)]
    print(f"  {y0}-{y1}: encendido {f.sum()} de {len(f)} meses ({f.mean():.0%})")
