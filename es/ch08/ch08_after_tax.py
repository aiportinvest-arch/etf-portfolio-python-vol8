"""Capítulo 8: lee los resultados después de impuestos por cuenta (results/tax_v2c) y los puntajes antes y después de costos totales (results/v2, v2_fee2).
Variable de entorno ETF_BOOK = carpeta de pruebas del libro."""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea los archivos de salida en ch08/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))

# 1) diferencia de rendimiento anual antes (v2) y después (v2_fee2) de los costos totales
PRES = {"A": ("A", "AREV-O0-SR20"), "B": ("B", "BREV-O0-S0"), "C": ("C", "CREV-O0-S0"),
        "D-2": ("D", "D2-O0-S0"), "D-1": ("D", "D1-O0-S0")}
base = {(r["profile"], r["cand"]): r for r in read(RES / "v2" / "v2_scores.csv")}
fee = {(r["profile"], r["cand"]): r for r in read(RES / "v2_fee2" / "v2_scores.csv")}
print("Con costos totales - sin ellos (rendimiento anual, %p)")
print("mez.  dise.  hold   real  CERtot | control de riesgo c1 (antes/después)")
for name, key in PRES.items():
    d = [(float(fee[key][k]) - float(base[key][k])) * 100 for k in ("design_ann", "holdout_ann", "live_ann", "full_cer")]
    print(f"{name:<5}" + "".join(f"{x:+7.2f}" for x in d) + f"  | {base[key]['c1']}/{fee[key]['c1']}")

# 2) rendimiento anual después de impuestos por cuenta
rows = read(RES / "tax_v2c" / "after_tax_v2.csv")
ACC = {"pretax": "Antes de impuestos", "general": "General (ETF de Corea)", "us_direct": "General (acciones en EE. UU.)", "ISA": "ISA",
       "pension_credit132": "Pensión (crédito 13.2%)", "pension_credit165": "Pensión (crédito 16.5%)", "pension_no_credit": "Pensión (sin crédito)"}
NAME = {"A": "A", "B": "B", "C": "C", "D": "D-2"}
tab = {(r["profile"], r["window"], r["account"]): r for r in rows}
wins = ("2015~2019", "2020~2026.10")
print("\nRendimiento anual después de impuestos (%): KRW 10 millones una vez, retiro total al final")
print(f"{'cuenta':<30}{'tramo':<14}" + "".join(f"{NAME[p]:>8}" for p in "ABCD"))
for ac, lab in ACC.items():
    for w in wins:
        print(f"{lab:<30}{w:<14}" + "".join(f"{float(tab[(p, w, ac)]['ann']) * 100:8.2f}" for p in "ABCD"))

drag = defaultdict(list)
for (p, w, ac), r in tab.items():
    drag[ac].append(-float(r["drag_pp"]))
print("\nDiferencia de rendimiento anual frente a antes de impuestos (%p), rango de cuatro mezclas y dos tramos")
for ac, lab in ACC.items():
    if ac != "pretax":
        print(f"  {lab:<30} {min(drag[ac]):+.2f} ~ {max(drag[ac]):+.2f}")
print("\nImpuesto en la cuenta general (ETF de Corea) y valor final, en KRW 10,000")
for p in "ABCD":
    for w in wins:
        g, pre = tab[(p, w, "general")], tab[(p, w, "pretax")]
        print(f"  {NAME[p]:<4}{w:<14} imp. {int(g['tax_\uB9CC\uC6D0']):4d}  valor final {int(g['end_\uB9CC\uC6D0']):5d} (antes de imp. {int(pre['end_\uB9CC\uC6D0'])})")

# 3) Costos de ETF de Corea usados en las pruebas (spec/fees_1114b.json): total = comisiones + otros + corretaje
fees = json.loads((RES.parent / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))
print("\nCostos de ETF de Corea (% al año): código  comis.  otros   corret.  total  total/comis.")
for code, (a, b, ter, d) in sorted(fees["kr_cost_pct"].items(), key=lambda kv: kv[1][2] + kv[1][3]):
    print(f"  {code}  {a:7.4f}  {b:7.4f}  {d:7.4f}  {ter + d:6.3f}  {(ter + d) / a:6.1f}x")
print("Comisiones de ETF listados en EE. UU. (% al año):", ", ".join(f"{k} {v}" for k, v in fees["us_er_pct"].items()))
