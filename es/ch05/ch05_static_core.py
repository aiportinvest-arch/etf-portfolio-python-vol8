# ch05_static_core.py - rehace las tablas de núcleos con los archivos de resultados de las pruebas del libro
# Lee: ETF_BOOK/results/design_sealed/design_all.csv (1.ª ronda, mensual, tramo de diseño)
#      ETF_BOOK/results/v2/v2_static_daily.csv, v2_scores.csv (2.ª ronda, trayectorias diarias, tres tramos)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch05/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
pct = lambda x: f"{x * 100:.1f}"

# 1) 1.ª ronda: núcleos sin superposición ni satélite (diseño 2007-01~2014-12, 96 meses, caída a fin de mes)
d = pd.read_csv(RES / "design_sealed" / "design_all.csv")
core = d[(d.overlay == "O0") & (d.sat == "S0")].drop_duplicates("core")
order = ["C30", "C50", "C60", "C70", "C80", "C100", "CAW", "CPP", "CRP", "CMV", "CTDF"]
core = core.set_index("core").loc[[c for c in order if c in set(core.core)]]
print("[1.ª ronda, diseño] núcleo | rend. anual | volatilidad | CER | caída máx. (fin de mes) | rotación/año | acciones")
for c, r in core.iterrows():
    print(f"{c} | {pct(r.ann)} | {pct(r.vol)} | {r.cer * 100:.2f} | {pct(r.mdd)} | {r.turnover_ann:.2f} | {r.avg_eq:.0%}")
a, b = core.loc["C70"], core.loc["C100"]
print(f"C70->C100: rendimiento {(b.ann - a.ann) * 100:+.1f}pp, CER {a.cer * 100:.2f}->{b.cer * 100:.2f}, "
      f"múltiplo de caída {b.mdd / a.mdd:.2f}x")

# 2) 2.ª ronda: núcleos estáticos medidos de nuevo con trayectorias diarias (tres tramos)
s = pd.read_csv(RES / "v2" / "v2_static_daily.csv").drop_duplicates("static")
s["eq"] = s.static.str[1:].astype(int)
s = s.sort_values("eq")
print("\n[Núcleos estáticos, 2.ª ronda] rendimiento / caída diaria / caída a fin de mes")
for _, r in s.iterrows():
    cells = [f"{pct(r[p + '_ann'])} / {pct(r[p + '_mdd_d'])} / {pct(r[p + '_mdd_m'])}"
             for p in ("design", "holdout", "live")]
    print(f"{r.static} | " + " | ".join(cells))
c70, c100 = s.set_index("static").loc["C70"], s.set_index("static").loc["C100"]
for p, lab in (("design", "Diseño"), ("holdout", "Reserva"), ("live", "En vivo")):
    print(f"  {lab}: C70->C100 múltiplo de caída diaria {c100[p + '_mdd_d'] / c70[p + '_mdd_d']:.2f}x, "
          f"rendimiento {(c100[p + '_ann'] - c70[p + '_ann']) * 100:+.1f}pp")

# 3) Núcleos de 2.ª ronda vs. estáticos con el mismo peso medio en acciones (CER, caída diaria, tres tramos)
v = pd.read_csv(RES / "v2" / "v2_scores.csv")
rev = v[v.cand.isin(["AREV-O0-S0", "BREV-O0-S0", "CREV-O0-S0", "D1-O0-S0", "D2-O0-S0"])]
print("\n[Núcleos, 2.ª ronda] mezcla | CER diseño/holdout/real | CER estática igual | caída diaria | caída estática igual | CER total")
win = 0
for _, r in rev.iterrows():
    P = ("design", "holdout", "live")
    cer = "/".join(f"{r[p + '_cer'] * 100:.1f}" for p in P)
    scer = "/".join(f"{r[p + '_static_cer'] * 100:.1f}" for p in P)
    mdd = "/".join(f"{r[p + '_mdd_d'] * 100:.1f}" for p in P)
    smdd = "/".join(f"{r[p + '_static_mdd_d'] * 100:.1f}" for p in P)
    win += sum(r[p + "_cer"] > r[p + "_static_cer"] for p in P)
    print(f"{r.cand.split('-')[0]} | {cer} | {scer} | {mdd} | {smdd} | {r.full_cer * 100:.1f}")
print(f"Celdas en que el CER superó a la estática de igual peso: {win} de 15")
for cand in ("C80-O0-S0", "C70-O0-S0", "C50-O0-S0"):
    print(f"Referencia {cand}, CER del periodo completo {v[v.cand == cand].full_cer.iloc[0] * 100:.1f}%")
