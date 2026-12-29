"""Capítulo 2, práctica 1: cuente usted mismo la lista de 140 candidatos de la prueba y el archivo de comparación de sustitutos.
Lee data/kr/selected.csv, data/kr/_universe_list_*.csv, work/overlap_check.json, work/daily_v2_src.json"""
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de prueba del libro) no está definida. Sin ella, lea la salida guardada en ch02/out/.")
    sys.exit(2)
B = Path(os.environ["ETF_BOOK"])
KR = B / "data" / "kr"

print("Filas del archivo de ETF cotizados (por fecha)")
for f in sorted(KR.glob("_universe_list_*.csv")):
    with f.open(encoding="utf-8-sig") as fh:
        print(f"  {f.stem[-8:]}: {sum(1 for _ in csv.DictReader(fh))} ETFs")

with (KR / "selected.csv").open(encoding="utf-8-sig") as fh:
    rows = list(csv.DictReader(fh))
print(f"\nElegidos {len(rows)}, ya en la lista del 2020-01-02: {sum(r['in2020'] == 'True' for r in rows)}")
for col in ("asset_class", "structure", "region"):
    print(f"  {col}:", dict(Counter(r[col] for r in rows).most_common()))
print("  18 buckets (categorías):")
for b, n in Counter(r["bucket"] for r in rows).most_common():
    print(f"    {b:<22} {n}")

# Comparar la cuota por categoría (Q en scripts/kr_step2.py) con lo realmente elegido
Q = {"kr_broad_size": 11, "kr_sector_theme": 13, "kr_div_factor": 7, "us_broad": 11, "us_sector_theme": 7,
     "us_div_factor": 5, "dev_global": 6, "em_country": 11, "foreign_div_factor": 2, "kr_bond": 11,
     "money_market": 7, "us_bond": 11, "other_bond": 3, "gold_commodity": 8, "reit_infra": 5, "fx": 3,
     "income": 9, "multi_asset": 6, "lev_inv": 8}
got = Counter(r["bucket"] for r in rows)
print(f"\nCuota total {sum(Q.values())}, elegidos {len(rows)}; categorías por debajo de la cuota:",
      {b: f"{got.get(b, 0)}/{q}" for b, q in Q.items() if got.get(b, 0) < q})
# Dentro de una categoría, ¿cuántos ETF del mismo índice (con cobertura aparte) quedaron como máximo?
same = Counter((r["bucket"], r["bssIdxIdxNm"] or r["srtnCd"], r["structure"] == "fx_hedged(H)") for r in rows)
print("Grupo mayor con la misma categoría e índice:", max(same.values()),
      "| grupos de dos:", sum(v == 2 for v in same.values()))
print("Ejemplo de motivo de selección:", rows[0]["reason"])

ov = json.loads((B / "work" / "overlap_check.json").read_text(encoding="utf-8"))
src = json.loads((B / "work" / "daily_v2_src.json").read_text(encoding="utf-8"))
print(f"\nAjuste por dividendos de acciones de Corea: mensual {ov['div_adj_month']:.5f}, anual {ov['div_adj_ann']:.2%} ({ov['div_overlap_months']} meses de traslape)")
print("Sustituto frente al ETF real (rendimientos mensuales)")
for k, v in ov.items():
    if isinstance(v, dict) and "corr" in v:
        print(f"  {k:<18} código {v['code']}  {v['months']:>3} meses  corr {v['corr']:.3f}"
              f"  dif. de seguimiento anual {v['te_ann']:.1%}  dif. media anual {v['mean_diff_ann']:+.2%}  (desde {v['from']})")
m = src["mix_twin_vs_284430"]
print(f"  {'MIX_vs_284430':<18} {m['months']:>3} meses  corr {m['corr']:.3f}  dif. de seguimiento anual {m['te_ann']:.1%}  dif. media anual {m['mean_diff_ann']:+.2%}")
print("Fecha en que cada tramo pasa al ETF real:", src["live_from"])
print("Datos diarios de la prueba:", src["first"], "~", src["last"], f"({src['rows']} filas)")

# Primer año del historial, del archivo diario de precios de cada ETF elegido (data/kr/hist/<code>.parquet)
import pandas as pd
first = {r["srtnCd"]: pd.read_parquet(KR / "hist" / f"{r['srtnCd']}.parquet", columns=["date"])["date"].min() for r in rows}
print("\nAño en que empieza el historial de precios:", dict(sorted(Counter(d.year for d in first.values()).items())))
late = sorted((d, r["itmsNm"], c) for r in rows for c, d in first.items() if c == r["srtnCd"] and d.year >= 2023)
print("Con inicio en 2023 o después (códigos de bolsa):", [f"{c}({d.date()})" for d, n, c in late])

# Archivo de divulgación de cuotas: costo total = TER (A+B) + comisiones de intermediación (D)
fee = json.loads((B / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))
cost = {c: (v[2], v[2] + v[3], v[0]) for c, v in fee["kr_cost_pct"].items()}
print(f"\nDivulgación de cuotas de {len(cost)} ETF (% al año): cuota total {min(v[2] for v in cost.values())}~{max(v[2] for v in cost.values())},"
      f" costo total {min(v[1] for v in cost.values()):.3f}~{max(v[1] for v in cost.values()):.3f}")
for c in ("360750", "379810", "357870", "381180"):
    print(f"  {c}: cuota total {cost[c][2]}  TER {cost[c][0]}  costo total {cost[c][1]:.3f}")
