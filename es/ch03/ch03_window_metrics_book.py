"""Capítulo 3, práctica 2: trasladar sin cambios la función de puntuación del motor de prueba (window_metrics), volver a correrla
sobre las trayectorias guardadas y comparar con la tabla de puntuación. Lee results/v2/v2_navs.parquet, v2_scores.csv"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de prueba del libro) no está definida. Sin ella, lea la salida guardada en ch03/out/.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results" / "v2"


def window_metrics(nav: pd.Series, a, b):  # el mismo cálculo que la función de este nombre en sim/engine_v2.py
    s = nav.loc[a:b]; prev = nav.loc[:a].iloc[:-1]
    base = prev.iloc[-1] if len(prev) else s.iloc[0]
    x = pd.concat([pd.Series([base], index=[s.index[0] - pd.Timedelta(days=1)]), s]); dr = x.pct_change().dropna()
    m = x.resample("ME").last(); mr = m.pct_change().dropna()
    mr.iloc[0] = m.iloc[1] / base - 1 if len(m) > 1 else mr.iloc[0]
    dd = x / x.cummax() - 1; ddm = (m / m.cummax() - 1)
    uw, mx = 0, 0
    for v in dd: uw = uw + 1 if v < 0 else 0; mx = max(mx, uw)
    q = dr.quantile(0.05); yrs = (x.index[-1] - x.index[0]).days / 365.25
    return {"ann": float((x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1), "cer": float((mr.mean() - 1.5 * mr.var()) * 12), "mdd_d": float(dd.min()), "mdd_m": float(ddm.min()),
            "underwater_d": mx, "cvar95_d": float(dr[dr <= q].mean()), "vol": float(dr.std() * np.sqrt(252))}


WIN = {"design": ("2007-01-01", "2014-12-31"), "holdout": ("2015-01-01", "2019-12-31"), "live": ("2020-01-01", "2026-10-31")}
NAME = {"A:C100-O0-S0": "Acc. 100%", "A:C80-O0-S0": "Acc. 80%", "B:C70-O0-S0": "Acc. 70%", "C:C50-O0-S0": "Acc. 50%",
        "A:AREV-O0-S0": "Núcleo A", "A:AREV-O0-SR20": "Receta A", "C:CREV-O0-S0": "Receta C"}
navs = pd.read_parquet(R / "v2_navs.parquet")
sc = pd.read_csv(R / "v2_scores.csv")
worst = 0.0
for w, (a, b) in WIN.items():
    print(f"\n[{ {"design": "diseño", "holdout": "reserva", "live": "en vivo"}[w]} {a[:7]}~{b[:7]}] anual   CER  MDDdía  MDDmes bajo(días) CVaR95día")
    for col, nm in NAME.items():
        m = window_metrics(navs[col], a, b)
        p, c = col.split(":")
        row = sc[(sc.profile == p) & (sc.cand == c)].iloc[0]
        for k in ("ann", "cer", "mdd_d", "mdd_m", "underwater_d", "cvar95_d"):
            worst = max(worst, abs(m[k] - row[f"{w}_{k}"]))
        print(f"  {nm:<10} {m['ann']:7.1%} {m['cer']:6.1%} {m['mdd_d']:7.1%} {m['mdd_m']:7.1%} {m['underwater_d']:8d} {m['cvar95_d']:10.2%}")
print(f"\nMayor diferencia con la tabla guardada: {worst:.2e}")

full = {nm: window_metrics(navs[col], "2007-01-01", "2026-10-31") for col, nm in NAME.items()}
print("CER de todo 2007-01~2026-10:", {nm: f"{v['cer']:.1%}" for nm, v in full.items()})

# Leído como seguro: Receta A (con satélite) frente a su núcleo, y las pruebas 1-3 de run_v2.py
for c in ("AREV-O0-S0", "AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0"):
    r = sc[sc.cand == c].iloc[0]
    prem = (r.holdout_static_cer - r.holdout_cer) * 100
    cut = "ninguna" if pd.isna(r.crisis_cut_avg) else f"{r.crisis_cut_avg:.1%}"
    print(f"{r.profile} {c:<13} diseño MDDdía {r.design_mdd_d:6.1%} reserva anual {r.holdout_ann:5.1%} rotación {r.turnover_ann:4.2f}"
          f" | prima reserva {prem:+.2f} pt cobertura en crisis {cut} captura al alza {r.upcap_on:.2f}"
          f" | c1 {r.c1!s:<5} c2 {r.c2!s:<5} c3 {r.c3!s:<5} pass {r['pass']}")
