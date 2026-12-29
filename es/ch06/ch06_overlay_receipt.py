# ch06_overlay_receipt.py - recalcula la prima (rendimiento cedido) y la cobertura (menor caída diaria) de cada superposición
# Lee: ETF_BOOK/results/design_sealed/design_all.csv (1.ª ronda), results/v2/v2_scores.csv, v2_navs.parquet (2.ª ronda)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch06/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
NAME = {"O0": "Ninguna", "OV": "Obj. volatilidad", "OT": "Tendencia", "OD": "Escalones caída (r1)", "OG": "Escalones caída (r2)", "OR2": "Doble señal"}

# 1) 1.ª ronda, tramo de diseño, núcleo 80% acciones (base de fin de mes)
d = pd.read_csv(RES / "design_sealed" / "design_all.csv")
c80 = d[(d.core == "C80") & (d.sat == "S0")].drop_duplicates("overlay").set_index("overlay")
base = c80.loc["O0"]
print("[1.ª ronda, diseño] superposición | rend. | CER | caída máx. | rotación/año | prima | cobertura")
print(f"Ninguna | {base.ann:.1%} | {base.cer:.2%} | {base.mdd:.1%} | {base.turnover_ann:.2f} | - | -")
for o, r in c80.drop(index="O0").iterrows():
    print(f"{NAME[o]} | {r.ann:.1%} | {r.cer:.2%} | {r.mdd:.1%} | {r.turnover_ann:.2f} | "
          f"{(base.ann - r.ann) * 100:+.1f}%p | {(base.mdd - r.mdd) / base.mdd:.0%}")
print("CER medio por superposición (111 mezclas):", ", ".join(f"{NAME[k]} {v:.2%}" for k, v in d.groupby("overlay").cer.mean().items()))

# 2) 2.ª ronda, trayectorias diarias, tres tramos: frente a 'sin superposición' con igual núcleo y satélite
va = pd.read_csv(RES / "v2" / "v2_scores.csv")          # algunos candidatos aparecen en dos perfiles
parts = va.cand.str.split("-", expand=True); va["core"], va["ov"], va["sat"] = parts[0], parts[1], parts[2]
v = va.drop_duplicates("cand")
P = (("design", "Diseño"), ("holdout", "Reserva"), ("live", "En vivo"))
for core in ("C80", "BREV"):
    b = v[(v.core == core) & (v.ov == "O0") & (v.sat == "S0")].iloc[0]
    print(f"\n[2.ª ronda {core}] superposición | " + " | ".join(f"{lab} prima·cobertura" for _, lab in P) + " | rotación")
    for _, r in v[(v.core == core) & (v.sat == "S0") & (v.ov != "O0")].iterrows():
        cells = []
        for p, _ in P:
            prem = (b[p + "_ann"] - r[p + "_ann"]) * 100
            cover = max(0.0, (b[p + "_mdd_d"] - r[p + "_mdd_d"]) / b[p + "_mdd_d"])
            cells.append(f"{prem:+.1f}%p·{cover:.0%}")
        print(f"{NAME[r.ov]} | " + " | ".join(cells) + f" | {r.turnover_ann:.2f}")

# 3) Cuántas filas tienen en el tramo real la misma caída máxima diaria que 'sin superposición'
same, diff = 0, []
for _, r in va[va.ov != "O0"].iterrows():
    b = va[(va.profile == r.profile) & (va.core == r.core) & (va.sat == r.sat) & (va.ov == "O0")]
    if b.empty: continue
    gap = (r.live_mdd_d - b.live_mdd_d.iloc[0]) * 100
    if abs(gap) < 0.05: same += 1
    else: diff.append(f"{r.profile}:{r.cand} {gap:+.1f}%p")
print(f"\nFilas con superposición en el archivo: {same + len(diff)}; con igual caída máxima diaria real que sin ella: {same}")
print("Distintas:", "; ".join(diff))

# 4) Solo el desplome del 2020-02-19 al 03-23 (trayectorias diarias de valor)
nav = pd.read_parquet(RES / "v2" / "v2_navs.parquet")
seg = nav.loc["2020-02-19":"2020-03-23"]
print("\nCaída del 2020-02-19 al 03-23 (mínimo frente al primer día del tramo)")
for col in ("A:C80-O0-S0", "A:C80-OV-S0", "B:C80-OT-S0", "A:C80-OG-S0", "B:BREV-O0-S0", "B:BREV-OR2-S0",
            "A:C100-O0-S0", "A:C100-OV-S0", "C:C50-O0-S0", "C:C50-OV-S0"):
    s = seg[col]
    print(f"  {col}: {s.min() / s.iloc[0] - 1:+.1%}, mínimo el {s.idxmin().date()}")

# 5) Reserva y tramo real de 1.ª ronda (fin de mes): frente a la mezcla estática con igual peso medio en acciones
for f, lab in (("holdout/holdout.csv", "Reserva 2015~2019"), ("live/live.csv", "En vivo 2020~2026.10")):
    t = pd.read_csv(RES / f, encoding="utf-8-sig").drop_duplicates("cand")
    print(f"\n[1.ª ronda, {lab}] candidato | rend. | CER | caída máx. | estática (rend./caída) | prima | cobertura")
    for _, r in t.iterrows():
        print(f"{r.cand} | {r.ann:.1%} | {r.cer:.2%} | {r.mdd:.1%} | {r.static} {r.s_ann:.1%}/{r.s_mdd:.1%} | "
              f"{(r.s_ann - r.ann) * 100:+.1f}%p | {r.mdd_cut:+.0%}")

# 6) Otoño de 2008: rendimientos mensuales con y sin la superposición de tendencia (2.ª ronda)
mon = nav[["B:C80-OT-S0", "A:C80-O0-S0"]].resample("ME").last().pct_change().loc["2008-08":"2008-11"]
print("\nMes | 80% acciones + tendencia (r2) | 80% acciones, sin superposición")
for i, r in mon.iterrows():
    print(f"{i:%Y-%m} | {r.iloc[0]:+.1%} | {r.iloc[1]:+.1%}")
