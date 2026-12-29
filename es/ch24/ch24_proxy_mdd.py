"""Cap. 24: mide dos límites de la Parte 2 con los archivos de resultados.
(1) correlación, error de seguimiento y brecha de rendimiento de los sustitutos (ETF virtuales) frente a ETF reales de Corea -> ETF_BOOK/results/v5/virtual_validation.csv
(2) caída máxima diaria frente a fin de mes -> ETF_BOOK/results/v2/v2_static_daily.csv (mezclas fijas)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea las salidas en ch24/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

v = pd.read_csv(BOOK / "results" / "v5" / "virtual_validation.csv")
print("1) Control de sustitutos en el traslape (sin las filas solo informativas)")
main = v[~v.pair.str.contains("information")]
for _, r in main.iterrows():
    print(f"  {r.pair:48s} {r.months:3d} m  corr {r['corr']:.3f}  TE {r.te_ann:5.1%}"
          f"  rend. sust. {r.ann_virtual:6.2%} real {r.ann_real:6.2%}  brecha {r.ann_diff * 100:+.2f}pp")
cm = main[main.pair.str.startswith("CMDTY")].iloc[0]
print(f"\n  Efecto de la brecha de {cm.ann_diff * 100:.2f} puntos del sustituto de materias primas (peso de casilla x brecha):")
for w in (0.02, 0.05, 0.075, 0.10):
    print(f"    peso de la casilla {w:5.1%} -> por año {w * cm.ann_diff * 100:.3f}pp")

# caída máxima de las mezclas fijas por periodo: _mdd_d usa cierres diarios, _mdd_m de fin de mes
d = pd.read_csv(BOOK / "results" / "v2" / "v2_static_daily.csv")
print("\n2) Mezclas fijas: caída máxima diaria / fin de mes (%)")
gaps = []
for _, r in d.iterrows():
    cells = []
    for s, lab in (("design", "diseño"), ("holdout", "reserva"), ("live", "en vivo")):
        dd, mm = r[s + "_mdd_d"] * 100, r[s + "_mdd_m"] * 100
        gaps.append(mm - dd); cells.append(f"{lab} {dd:6.1f}/{mm:6.1f}")
    print(f"  {r.profile} {r.static:4s} " + "  ".join(cells))
print(f"  Fin de mes menos profunda que la diaria en: mín {min(gaps):.1f} puntos, máx {max(gaps):.1f} puntos")

# la brecha por periodo: con crisis (2008, marzo de 2020) frente a sin ella
print("\n3) Brecha por periodo (fin de mes menos diaria, puntos)")
for s, lab in (("design", "diseño 2007-14"), ("holdout", "reserva 2015-19"), ("live", "en vivo 2020-oct 2026")):
    g = (d[s + "_mdd_m"] - d[s + "_mdd_d"]) * 100
    print(f"  {lab:21s} media {g.mean():4.1f}  mín {g.min():4.1f}  máx {g.max():4.1f}")
