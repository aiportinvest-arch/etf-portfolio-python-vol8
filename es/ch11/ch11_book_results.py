"""Capítulo 11: releer las cifras de la receta B en los archivos de resultados de la prueba y cotejarlas con el libro principal.

Lee (carpeta de pruebas del libro): results/v2/v2_scores.csv, results/v2/v2_pick.json,
results/v2/v2_navs.parquet, results/tax_v2c/after_tax_v2.csv, spec/fees_1114b.json.
Requiere la variable de entorno ETF_BOOK.
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch11/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
W = ["design", "holdout", "live"]
CANDS = {"BREV-O0-S0": "Receta B", "BREV-OR2-S0": "B + doble señal", "C70-O0-S0": "Estático 70%"}
BUDGET = -0.18

sc = pd.read_csv(RES / "v2/v2_scores.csv").drop_duplicates(["profile", "cand"]).set_index(["profile", "cand"])
print("== 1. Tres tramos (KRW, tras costos, antes de impuestos, trayectoria diaria)")
for c, name in CANDS.items():
    r = sc.loc[("B", c)]
    over = [w for w in W if r[f"{w}_mdd_d"] < BUDGET]
    print(f"{name:<17} rend. " + " / ".join(f"{r[f'{w}_ann']:.1%}" for w in W)
          + "  caída " + " / ".join(f"{r[f'{w}_mdd_d']:.1%}" for w in W)
          + f"  CER {r.full_cer:.1%}  rotación {r.turnover_ann:.2f}  sobre tope {over or 'ninguno'}")
b = sc.loc[("B", "BREV-O0-S0")]
print(f"Volatilidad anual de B {b.design_vol:.2%} / {b.holdout_vol:.2%} / {b.live_vol:.2%},"
      f" pérdida media en el 5% de peores días en vivo {b.live_cvar95_d:.2%} (estático 70% {sc.loc[('B', 'C70-O0-S0')].live_cvar95_d:.2%})")
print(f"CER en la reserva {b.holdout_cer:.2%} frente a estático con igual parte en acciones {b.holdout_static_cer:.2%},"
      f" reducción media en crisis {b.crisis_cut_avg:.1%}, captura al alza {b.upcap_on:.2f}x")
print("Criterios 1/2/3:", "".join("O" if b[k] else "X" for k in ("c1", "c2", "c3")), " adoptado (pass):", bool(b["pass"]))
print("v2_pick.json:", json.loads((RES / "v2/v2_pick.json").read_text()))

print("\n== 2. A y B con la misma vara (rend. anual sobre estático con igual parte en acciones, pp)")
for p, c in [("A", "AREV-O0-SR20"), ("B", "BREV-O0-S0")]:
    r = sc.loc[(p, c)]
    print(f"{p}: reserva {100 * (r.holdout_ann - r.holdout_static_ann):+.2f}  vivo {100 * (r.live_ann - r.live_static_ann):+.2f}"
          f"  (parte media en acciones: reserva {r.holdout_avg_eq}%, vivo {r.live_avg_eq}%)")

print("\n== 3. El exceso de marzo de 2020, la recuperación y la medida de fin de mes")
nav = pd.read_parquet(RES / "v2/v2_navs.parquet")
for c in ("BREV-O0-S0", "BREV-OR2-S0", "C70-O0-S0"):
    v = nav[f"B:{c}"]
    peak = v[:"2020-02-19"].max()
    fall = v["2020-03-23"] / peak - 1
    after = v["2020-03-24":]
    back = after[after >= peak].index[0]
    live = v["2020-01-01":]
    m = pd.concat([v[:"2019-12-31"].iloc[-1:], live.resample("ME").last()])
    mdd_m = (m / m.cummax() - 1).min()
    fall26 = v["2026-10-26"] / v["2026-06-22"] - 1
    print(f"{CANDS[c]:<17} {fall:.1%} ({100 * (fall - BUDGET):+.1f}pp vs tope)  recuperado {back.date()}"
          f" ({len(v['2020-03-24':back])} días)  caída de fin de mes en vivo {mdd_m:.1%}  2026-06-22->10-26 {fall26:.1%}")

print("\n== 4. Rendimiento anual después de impuestos por cuenta (KRW 10 millones de una vez)")
tx = pd.read_csv(RES / "tax_v2c/after_tax_v2.csv")
tx = tx[(tx.profile == "B") & (tx.rule == "BREV-O0-S0")]
for acc, g in tx.groupby("account", sort=False):
    g = g.set_index("window")
    print(f"{acc:<18} {g.loc['2015~2019', 'ann']:.2%} / {g.loc['2020~2026.10', 'ann']:.2%}"
          f"  bajo antes de imp. {g.loc['2015~2019', 'drag_pp']:.2f} / {g.loc['2020~2026.10', 'drag_pp']:.2f}pp"
          f"  final KRW {g.loc['2020~2026.10', 'end_\ub9cc\uc6d0'] / 100:.2f}M, impuesto KRW {g.loc['2020~2026.10', 'tax_\ub9cc\uc6d0'] / 100:.2f}M")

print("\n== 5. Cuotas y costo total (spec/fees_1114b.json, % al año)")
fee = json.loads((RES.parent / "spec/fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
PICKS = [("TIGERUS500", "360750", 30), ("MSCIDM", "251350", 10), ("K200TR", "278530", 10),
         ("TIGERDIV", "458730", 10), ("KODEXNQ100", "379810", 15), ("KTB10", "148070", 15), ("GOLDKRX", "411060", 10)]
ter = {a: w / 100 * fee[c][0] for a, c, w in PICKS}
allin = {a: w / 100 * (fee[c][2] + fee[c][3]) for a, c, w in PICKS}
for a, c, w in PICKS:
    print(f"{a:<11}{w:>4}%  cuota {fee[c][0]:.4f}  total {fee[c][2] + fee[c][3]:.3f}  parte {ter[a]:.4f} / {allin[a]:.4f}")
print(f"Total: cuota {sum(ter.values()):.3f}% al año (parte de MSCIDM {ter['MSCIDM'] / sum(ter.values()):.0%}),"
      f" costo total {sum(allin.values()):.3f}% al año (parte de GOLDKRX+MSCIDM {(allin['GOLDKRX'] + allin['MSCIDM']) / sum(allin.values()):.0%})")
