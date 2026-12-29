"""Capítulo 17: validación en el traslape de los ETF virtuales ligados a la inflación y de materias primas
(sustituto antes de cotizar, datos reales después) y la parte de datos reales en cada tramo.
Uso: ETF_BOOK=<carpeta de pruebas del libro> python ch17_virtual.py
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida (carpeta de pruebas del libro). Sin ella, lea las salidas en ch17/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
V5 = BOOK / "results" / "v5"

# 1) tabla guardada de validación en el traslape
val = pd.read_csv(V5 / "virtual_validation.csv", encoding="utf-8-sig")
meta = json.loads((V5 / "virtual_meta.json").read_text(encoding="utf-8"))
print("Validación en el traslape (rendimientos mensuales, cifras anuales)")
for _, r in val.iterrows():
    print(f"  {r.pair[:52]:<52} {r.months:4d} m corr {r["corr"]:6.3f} TE {r.te_ann * 100:5.2f}% "
          f"sust {r.ann_virtual * 100:5.2f}% real {r.ann_real * 100:5.2f}% brecha {r.ann_diff * 100:+5.2f}pp")
print("Cambio a datos reales:", meta["TIPS_live_from"], "(ligado a inflación),", meta["WTI_live_from"], "(inicio de datos petróleo/cobre)")
print(f"468370 solo precio de cierre, brecha anual con el sustituto: {meta['TIPS_clpr_vs_TIPKRW_gap_ann'] * 100:.2f}pp -> se suma la distribución {meta['TIPS_dist_added']}")

# 2) comparar con los valores del libro principal, sección 17.2
book = {"TIPS virtual(TIP KRW) vs 468370 (+TIP dist share)": (0.953, 0.0014),
        "CMDTY virtual blend vs real blend": (0.958, 0.0212),
        "DBC KRW (stand-in) vs real blend (information)": (0.806, 0.0297)}
for k, (c, d) in book.items():
    r = val[val.pair == k].iloc[0]
    ok = abs(r["corr"] - c) < 5e-4 and abs(r.ann_diff - d) < 5e-5
    print(f"  libro {k[:40]:<40} corr {c} brecha {d * 100:.2f}pp -> {'igual' if ok else 'distinto'}")

# 3) series diarias de la prueba: rendimiento anual y parte de datos reales por tramo
d = pd.read_parquet(BOOK / "work" / "daily_v5_ko.parquet")
WIN = {"design": ("2007-01-01", "2014-12-31"), "holdout": ("2015-01-01", "2019-12-31"),
       "live": ("2020-01-01", "2026-10-31")}
live = {"TIPS": pd.Timestamp(meta["TIPS_live_from"]), "CMDTY": pd.Timestamp(meta["WTI_live_from"])}
print("\nRendimiento anual por tramo (KRW) y parte de datos reales")
for col, alt in (("TIPS", "TIPS_S"), ("CMDTY", "CMDTY_S")):
    for wn, (a, b) in WIN.items():
        x = d.loc[a:b]
        yrs = (x.index[-1] - x.index[0]).days / 365.25
        ann = (1 + x[col]).prod() ** (1 / yrs) - 1
        ann_s = (1 + x[alt]).prod() ** (1 / yrs) - 1
        real = (x.index > live[col]).mean()
        print(f"  {col:<6}{ {'design': 'diseño', 'holdout': 'reserva', 'live': 'en vivo'}[wn]:<8} empalmada {ann * 100:6.2f}%  solo sustituto {ann_s * 100:6.2f}%  parte real {real * 100:5.1f}%")
