"""Capítulo 7: rehace la prueba de encendido y la elección de dos del satélite de régimen y la compara con el motor (engine_v2.py).
Variable de entorno ETF_BOOK = carpeta de pruebas del libro (sim/, work/, data/). No se escribe nada en ella."""
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea los archivos de salida en ch07/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(BOOK / "sim"))
import numpy as np
import pandas as pd
import engine_v2 as E          # motor de pruebas (solo lectura): para cotejar las decisiones

r = pd.read_parquet(BOOK / "work" / "daily_v2.parquet").fillna(0.0)          # rendimientos diarios en KRW por activo
spy = pd.read_parquet(BOOK / "data" / "us" / "adjclose.parquet")["SPY"].reindex(r.index).ffill()   # cierre ajustado en USD
me = pd.DatetimeIndex(r.groupby(r.index.to_period("M")).apply(lambda x: x.index[-1]).values)      # último día hábil del mes
mret = (1 + r).groupby(r.index.to_period("M")).prod() - 1
mret.index = me
POOL = ("NQ", "SOX", "TECH", "GROW", "KR_EQ")      # las cinco canastas de crecimiento


def regime_on(t):
    s = spy.loc[:t]
    if len(s) < 260:
        return False
    above = s.iloc[-1] > s.iloc[-200:].mean()                       # (1) sobre la media de 200 días
    su = s.resample("ME").last().pct_change().dropna()
    mom = (1 + su.iloc[-12:-1]).prod() - 1                           # (2) rendimiento 12-1 en USD > 0
    vol = s.pct_change().iloc[-60:].std() * np.sqrt(252)            # (3) volatilidad de 60 días < 25%
    return bool(above and mom > 0 and vol < 0.25), above, mom > 0, vol < 0.25


def pick2(t):
    m = mret.loc[:t, list(POOL)]
    score = {a: ((1 + m[a].iloc[-12:-1]).prod() - 1 + (1 + m[a].iloc[-6:-1]).prod() - 1) / 2 for a in POOL}
    return tuple(sorted(sorted(score, key=score.get, reverse=True)[:2])), score


D = E.DataV2()
months = [t for t in me if pd.Timestamp("2007-01") <= t.to_period("M").to_timestamp() <= pd.Timestamp("2026-10")]
decide = [me[list(me).index(months[0]) - 1]] + months[:-1]          # cada mes se decide con el cierre del mes anterior
rows, names, diff = [], None, 0
for d, t in zip(decide, months):
    on, c1, c2, c3 = regime_on(d)
    if names is None or d.month % 3 == 0:
        names, _ = pick2(d)
    diff += on != E.regime_on(D, d)
    rows.append((t, on, c1, c2, c3, names))
df = pd.DataFrame(rows, columns=["t", "on", "ma200", "mom", "vol", "names"]).set_index("t")
print(f"Meses evaluados: {len(df)}; meses en que el encendido difiere del motor de pruebas: {diff}")
for wn, (a, b) in {"Diseño 2007-2014": ("2007", "2014"), "Reserva 2015-2019": ("2015", "2019"),
                   "En vivo 2020-2026.10": ("2020", "2026"), "Todo": ("2007", "2026")}.items():
    x = df.loc[a:b]
    print(f"{wn:<18} meses encendido {x.on.sum():3d}/{len(x):3d} ({x.on.mean():.0%})")
print("\nPor qué hubo meses apagados (meses que fallan cada condición, con traslapes)")
off = df[~df.on]
print(f"  bajo la media de 200 días {(~off.ma200).sum()}, 12-1 negativo {(~off.mom).sum()}, volatilidad de 60 días 25% o más {(~off.vol).sum()}")
spells = (df.on != df.on.shift()).cumsum()
runs = df.groupby(spells).on.agg(["first", "size"])
print(f"Rachas encendidas: {int(runs['first'].sum())} (media {runs[runs['first']]['size'].mean():.1f} meses), "
      f"apagadas: {int((~runs['first']).sum())} (media {runs[~runs['first']]['size'].mean():.1f} meses)")
print("\nLos dos puestos elegidos cada trimestre (solo meses encendidos)")
for k, v in Counter(df[df.on].names).most_common():
    print(f"  {'+'.join(k):<12} {v} meses")
print("\nÚltimos seis meses")
for t, x in df.tail(6).iterrows():
    print(f"  {t.date()} on={x.on!s:<5} condiciones(200d,12-1,vol)={x.ma200!s:<5}{x.mom!s:<6}{x.vol!s:<6} satélite={'+'.join(x.names)}")
last = me[-1]
on, *_ = regime_on(last)
nm, sc = pick2(last)
print(f"\nAl cierre del {last.date()}: on={on}, puntajes " + ", ".join(f"{a} {v:+.1%}" for a, v in sorted(sc.items(), key=lambda kv: -kv[1])))
print("Dos puestos para el próximo trimestre:", "+".join(nm))
