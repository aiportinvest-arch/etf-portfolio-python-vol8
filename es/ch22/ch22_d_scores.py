"""Cap. 22: lee los resultados por periodo de las candidatas del perfil D (D-2, D-1, variantes con cobertura, fija 70% acciones)
de los archivos de resultados de la prueba.
Entrada: ETF_BOOK/results/v2/v2_scores.csv (después de costos de operación)
      ETF_BOOK/results/v2_fee2/v2_scores.csv (después de costos de operación y costos totales de los fondos)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea las salidas en ch22/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
CANDS = {"D2-O0-S0": "Receta D-2", "D2-OT-S0": "D-2 + tendencia", "D2-OG-S0": "D-2 + escalera",
         "D1-O0-S0": "D-1", "CDC-O0-S0": "Fija 70% acciones"}
SEG = {"design": "diseño 2007-14", "holdout": "reserva 2015-19", "live": "en vivo 2020-oct 2026"}


def load(sub):
    d = pd.read_csv(BOOK / "results" / sub / "v2_scores.csv")
    return d[(d.profile == "D") & d.cand.isin(CANDS)].set_index("cand")


v2, fee = load("v2"), load("v2_fee2")
print("1) Rendimiento anual % por periodo (tras costos de operación / también tras costos totales)")
for c, name in CANDS.items():
    cells = [f"{v2.loc[c, s + '_ann'] * 100:5.2f}/{fee.loc[c, s + '_ann'] * 100:5.2f}" for s in SEG]
    print(f"  {name:19s} " + "  ".join(cells))

print("\n2) D-2 y D-1: cifras de riesgo (archivo con costos de operación)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    for s, lab in SEG.items():
        r = v2.loc[c]
        print(f"  {CANDS[c]:10s} {lab:21s} vol {r[s + '_vol'] * 100:5.1f}%  MDD diaria {r[s + '_mdd_d'] * 100:6.1f}%"
              f"  MDD mes {r[s + '_mdd_m'] * 100:6.1f}%  bajo máximo {r[s + '_underwater_d']:4.0f}d  CER {r[s + '_cer'] * 100:5.2f}")

print("\n3) Exceso sobre la mezcla fija con igual peso en acciones (puntos, archivo con costos totales)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    r = fee.loc[c]
    ex = [(r[s + "_ann"] - r[s + "_static_ann"]) * 100 for s in SEG]
    st = [r[s + "_static_ann"] * 100 for s in SEG]
    print(f"  {CANDS[c]:10s} rend. fija " + "/".join(f"{x:.2f}" for x in st) + "  exceso " + "/".join(f"{x:+.2f}" for x in ex))

print("\n4) Rotación anual y peso medio en acciones")
for c in ("D2-O0-S0", "D1-O0-S0", "CDC-O0-S0"):
    r = fee.loc[c]
    print(f"  {CANDS[c]:17s} rotación {r.turnover_ann:4.2f}  peso medio en acciones: diseño {r.design_avg_eq:.0f}% en vivo {r.live_avg_eq:.0f}%")

print("\n5) Rendimiento que quitan los costos totales (puntos, archivo con costos totales - solo operación)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    print(f"  {CANDS[c]:10s} " + "  ".join(f"{SEG[s].rsplit(' ', 1)[0].split(' 20')[0]} {(fee.loc[c, s + '_ann'] - v2.loc[c, s + '_ann']) * 100:+.2f}" for s in SEG))

print("\n6) Crisis en que la fija cayó más de -15% (su caída entre paréntesis); recorte medio de la receta")
for c in ("D2-O0-S0", "D1-O0-S0"):
    print(f"  {CANDS[c]:10s} {v2.loc[c, 'crisis_eps']}  en promedio {v2.loc[c, 'crisis_cut_avg'] * 100:.0f}% menos profunda")
