"""Capítulo 12: releer en los archivos de resultados los puntajes de tres tramos de la receta C, la recuperación de marzo de 2020 y lo posterior a impuestos.

Lee (carpeta de pruebas del libro): results/v2/v2_scores.csv, results/v2/v2_navs.parquet,
results/tax_v2c/after_tax_v2.csv, spec/fees_1114b.json. Requiere la variable de entorno ETF_BOOK.
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch12/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
W = ["design", "holdout", "live"]
CANDS = {"CREV-O0-S0": "Todo clima + 15 efec.", "CREV-OV-S0": "Igual + obj. volat.", "C50-O0-S0": "Estático 50% acc."}
BUDGET = -0.12

sc = pd.read_csv(RES / "v2/v2_scores.csv").drop_duplicates(["profile", "cand"])
sc = sc[sc.profile == "C"].set_index("cand")
print("== 1. Rend. anual / caída máxima diaria / volatilidad, tres tramos (KRW, tras costos, antes de impuestos)")
for c, name in CANDS.items():
    r = sc.loc[c]
    print(f"{name:<23} rend. " + " / ".join(f"{r[f'{w}_ann']:.1%}" for w in W)
          + "  caída " + " / ".join(f"{r[f'{w}_mdd_d']:.1%}" for w in W)
          + "  vol " + " / ".join(f"{r[f'{w}_vol']:.1%}" for w in W)
          + f"  CER {r.full_cer:.1%}  rotación {r.turnover_ann:.2f}")
c = sc.loc["CREV-O0-S0"]
print(f"{'Estático 40% acciones':<23} rend. " + " / ".join(f"{c[f'{w}_static_ann']:.1%}" for w in W)
      + "  caída " + " / ".join(f"{c[f'{w}_static_mdd_d']:.1%}" for w in W))
print(f"Parte media en acciones {c.design_avg_eq}/{c.holdout_avg_eq}/{c.live_avg_eq}%,"
      f" CER en vivo {c.live_cer:.2%} frente a estático 40% {c.live_static_cer:.2%}")
print(f"Rend. anual de todo clima sobre estático 40% (pp): " + " / ".join(f"{100 * (c[f'{w}_ann'] - c[f'{w}_static_ann']):+.2f}" for w in W))
print(f"En vivo, mayor tramo bajo un pico {c.live_underwater_d} días, caída máx. de fin de mes {c.live_mdd_m:.1%}")
print("Tramos sobre el tope de -12%:", [{"design": "diseño", "holdout": "reserva", "live": "vivo"}[w] for w in W if c[f"{w}_mdd_d"] < BUDGET],
      " criterios 1/2/3:", "".join("O" if c[k] else "X" for k in ("c1", "c2", "c3")), " adoptado:", bool(c["pass"]))

print("\n== 2. Marzo de 2020: caída y recuperación (trayectoria diaria)")
nav = pd.read_parquet(RES / "v2/v2_navs.parquet")
for k in ("CREV-O0-S0", "CREV-OV-S0", "C50-O0-S0"):
    v = nav[f"C:{k}"]
    low_day = v["2020-02-01":"2020-04-30"].idxmin()
    peak_day = v["2020-01-01":low_day].idxmax()          # the highest day before the low
    peak = v[peak_day]
    after = v[low_day:].iloc[1:]
    back = after[after >= peak].index[0]
    print(f"{CANDS[k]:<23} pico {peak_day.date()} -> piso {low_day.date()} {v[low_day] / peak - 1:.1%},"
          f" recuperado {back.date()} ({len(v[low_day:back]) - 1} días)")

print("\n== 3. Rendimiento anual y valor final después de impuestos por cuenta (KRW 10 millones de una vez)")
tx = pd.read_csv(RES / "tax_v2c/after_tax_v2.csv")
tx = tx[(tx.profile == "C") & (tx.rule == "CREV-O0-S0")]
for acc, g in tx.groupby("account", sort=False):
    g = g.set_index("window")
    print(f"{acc:<18} {g.loc['2015~2019', 'ann']:.2%} / {g.loc['2020~2026.10', 'ann']:.2%}"
          f"  final KRW {g.loc['2020~2026.10', 'end_\ub9cc\uc6d0'] / 100:.2f}M, impuesto KRW {g.loc['2020~2026.10', 'tax_\ub9cc\uc6d0'] / 100:.2f}M")

print("\n== 4. Cuotas y costo total (spec/fees_1114b.json, % al año)")
fee = json.loads((RES.parent / "spec/fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
PICKS = [("TIGERUS500", "360750", 20), ("TIGERDIV", "458730", 10), ("K200TR", "278530", 10),
         ("KTB10", "148070", 20), ("UST30H", "453850", 10), ("GOLDKRX", "411060", 10),
         ("REITKR", "329200", 5), ("CD91", "357870", 10), ("KTB3", "114260", 5)]
for a, c, w in PICKS:
    print(f"{a:<11}{w:>4}%  cuota {fee[c][0]:.4f}  total {fee[c][2] + fee[c][3]:.3f}")
print(f"Total: cuota {sum(w / 100 * fee[c][0] for _, c, w in PICKS):.3f}% al año,"
      f" costo total {sum(w / 100 * (fee[c][2] + fee[c][3]) for _, c, w in PICKS):.3f}% al año")
