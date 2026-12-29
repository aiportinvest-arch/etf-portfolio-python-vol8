"""Capítulo 1, práctica 3: releer los veredictos de presupuesto y el espejismo de fin de mes en los archivos de la prueba.
Lee results/v2/v2_scores.csv, v2_static_daily.csv, v2_navs.parquet, results/v2_fee2/v2_scores.csv"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de prueba del libro) no está definida. Sin ella, lea la salida guardada en ch01/out/.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results"
sc = pd.read_csv(R / "v2" / "v2_scores.csv")
fee = pd.read_csv(R / "v2_fee2" / "v2_scores.csv")
PICK = {"A": "AREV-O0-SR20", "B": "BREV-O0-S0", "C": "CREV-O0-S0", "D": "D2-O0-S0"}
WIN = {"design": "diseño", "holdout": "reserva", "live": "en vivo"}

print("Receta y código  Tope    Caída diaria: diseño reserva vivo  Rend. anual: reserva vivo (con costo de fondos: reserva/vivo)")
for p, cand in PICK.items():
    r = sc[(sc.profile == p) & (sc.cand == cand)].iloc[0]
    f = fee[(fee.profile == p) & (fee.cand == cand)].iloc[0]
    over = [f"{WIN[w]} excedido en {(r.budget - r[w + '_mdd_d']) * 100:.1f} pt" for w in WIN if r[w + "_mdd_d"] < r.budget]
    print(f"{p}  {cand:<13} {r.budget:5.0%} {r.design_mdd_d:9.1%} {r.holdout_mdd_d:9.1%} {r.live_mdd_d:10.1%}"
          f" {r.holdout_ann:10.2%} {r.live_ann:11.2%}  ({f.holdout_ann:.2%}/{f.live_ann:.2%})")
    print("   veredicto:", ", ".join(over) if over else "dentro del tope en los tres periodos", "| c1 =", r.c1, "pass =", r["pass"])

st = pd.read_csv(R / "v2" / "v2_static_daily.csv").set_index("static")
print("\nMezclas fijas: caída máxima diaria / caída máxima de fin de mes (brecha)")
for s in ("C50", "C60", "C70", "C75", "C80", "C100"):
    row = st.loc[s]
    cells = [f"{WIN[w]} {row[w + '_mdd_d']:.1%}/{row[w + '_mdd_m']:.1%} ({(row[w + '_mdd_m'] - row[w + '_mdd_d']) * 100:.1f} pt)" for w in WIN]
    print(f"  {s:<5}", "  ".join(cells))

# Trayectoria diaria de la mezcla fija 80% acciones en vivo: ¿cuándo fue el piso y tras cuántos días de negociación?
nav = pd.read_parquet(R / "v2" / "v2_navs.parquet")["A:C80-O0-S0"]
s = nav.loc["2020-01-01":"2026-10-31"]
base = nav.loc[:"2019-12-31"].iloc[-1]
x = pd.concat([pd.Series([base], index=[s.index[0] - pd.Timedelta(days=1)]), s])
dd = x / x.cummax() - 1
t = dd.idxmin()
pk = x.loc[:t].idxmax()
n_days = len(x.loc[pk:t]) - 1
m = x.resample("ME").last()
mdd_m = (m / m.cummax() - 1).min()
print(f"\n80% acciones, en vivo: caída máxima diaria {dd.min():.1%} (pico {pk.date()} -> piso {t.date()}, {n_days} días de negociación), fin de mes {mdd_m:.1%}")
print(f"  rendimiento anual del mismo periodo {st.loc['C80', 'live_ann']:.1%}")
print("  valor de fin de mes del mes del piso (2020-03) frente al pico diario", f"{(m.loc[t.strftime('%Y-%m')].iloc[0] / x.loc[:t].max() - 1):.1%}")
print(f"  Receta D, rend. anual de reserva: solo operación {sc[sc.cand == 'D2-O0-S0'].holdout_ann.iloc[0]:.4%}, con costo de fondos {fee[fee.cand == 'D2-O0-S0'].holdout_ann.iloc[0]:.4%}")

# Cada tramo de caída en vivo más hondo que el tope (pico -> piso; hasta el final si no se recuperó)
print("\nTramos de caída en vivo que rompieron el tope con valores diarios")
allnav = pd.read_parquet(R / "v2" / "v2_navs.parquet")
for p, cand in PICK.items():
    bud = sc[(sc.profile == p) & (sc.cand == cand)].budget.iloc[0]
    y = allnav[f"{p}:{cand}"].loc["2020-01-01":"2026-10-31"]
    d = y / y.cummax() - 1
    seg = (d < 0).astype(int).diff().fillna(0).ne(0).cumsum()   # numerar cada tramo bajo el pico
    hits = [(g.idxmin(), g.min()) for _, g in d[d < 0].groupby(seg[d < 0]) if g.min() < bud]
    print(f"  {p} tope {bud:.0%}:", "; ".join(f"piso {t.date()} {v:.1%}" for t, v in hits) or "ninguno")
