"""Capítulo 16: vuelve a medir los tres límites cuyo tamaño se lee en los archivos de resultados.

(1) caída diaria contra fin de mes (results/v2/v2_static_daily.csv)
(2) cuánto se parecen las series sustitutas a los ETF reales de Corea (work/overlap_check.json)
(3) sensibilidad de la primera prueba cuando el dividendo sumado a las acciones de Corea baja de 4.87% a 1.8%
    (results/design_sealed contra design_sens_div0.018)
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de pruebas del libro) no está definida. Sin ella, lea las salidas en ch16/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

print("== (1) Mezclas fijas: caída máxima diaria contra fin de mes (%)")
st = pd.read_csv(BOOK / "results" / "v2" / "v2_static_daily.csv", encoding="utf-8-sig").set_index("static")
st = st.loc[["C50", "C60", "C70", "C75", "C80", "C100"]]
print(f"{'mezcla':<6}" + "".join(f"{w + ' D':>10}{w + ' M':>10}" for w in ("diseño", "reserva", "vivo")))
for k, r in st.iterrows():
    print(f"{k:<6}" + "".join(f"{r[w + '_mdd_d'] * 100:>10.1f}{r[w + '_mdd_m'] * 100:>10.1f}" for w in ("design", "holdout", "live")))
gap = (st["live_mdd_m"] - st["live_mdd_d"]) * 100
print(f"Ventana en vivo: la diaria es más honda en {gap.min():.1f} a {gap.max():.1f} puntos")

print("\n== (2) Sustituta contra ETF real de Corea (correlación mensual, error de seguimiento anual)")
ov = json.loads((BOOK / "work" / "overlap_check.json").read_text(encoding="utf-8"))
print(f"Dividendo sumado, acciones de Corea: {ov['div_adj_month']:.5f} al mes, {ov['div_adj_ann']:.2%} al año (ajustado en {ov['div_overlap_months']} meses comunes)")
for key, v in ov.items():
    if key.endswith(tuple("0123456789")) and isinstance(v, dict):
        print(f"{key:<18} corr {v['corr']:.2f}  error de seg. {v['te_ann']:.1%}  brecha media {v['mean_diff_ann']:+.1%}"
              f"  {v['months']} meses (desde {v['from']})")

print("\n== (3) Sensibilidad al dividendo sumado (primera prueba, periodo de diseño, 111 combinaciones)")
cols = ["profile", "core", "overlay", "sat", "ann", "cer", "rank_cer"]
base = pd.read_csv(BOOK / "results" / "design_sealed" / "design_all.csv", encoding="utf-8-sig")[cols]
sens = pd.read_csv(BOOK / "results" / "design_sens_div0.018" / "design_all.csv", encoding="utf-8-sig")[cols]
m = base.merge(sens, on=["profile", "core", "overlay", "sat"], suffixes=("", "_18"))
m["name"] = m.core + "-" + m.overlay + "-" + m.sat
m["d_ann"] = (m.ann_18 - m.ann) * 100
for prof, g in m.groupby("profile"):
    top = g.sort_values("rank_cer").iloc[0]["name"]
    top18 = g.sort_values("rank_cer_18").iloc[0]["name"]
    print(f"{prof}: 1.º a 4.87% {top:<12} a 1.8% {top18:<12} {'igual' if top == top18 else 'difiere'}  "
          f"cambio rend. anual {g.d_ann.min():+.2f} a {g.d_ann.max():+.2f} pts")
print(f"Todas las combinaciones: cambio medio {m.d_ann.mean():+.2f} pts, rango {m.d_ann.min():+.2f} a {m.d_ann.max():+.2f} pts")
