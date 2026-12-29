"""Cap. 24: lee los rendimientos anuales de reserva y en vivo de las cuatro recetas, aplica descuentos para ver el monto
en 20 años y busca los peores años calendario.
Entrada: ETF_BOOK/results/v2_fee2/v2_scores.csv, v2_fee2/v2_navs.parquet (tras costos de operación y costos totales)
      ETF_BOOK/results/v2/v2_scores.csv (solo operación), ETF_BOOK/spec/ledger.jsonl (libro de registro)"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea las salidas en ch24/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
PICK = {"A": "AREV-O0-SR20", "B": "BREV-O0-S0", "C": "CREV-O0-S0", "D-2": "D2-O0-S0"}
fee = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv").set_index(["profile", "cand"])
v2 = pd.read_csv(BOOK / "results" / "v2" / "v2_scores.csv").set_index(["profile", "cand"])
key = lambda p: (p[0], PICK[p])

print("1) Rendimiento anual % en reserva y en vivo (con costos totales / solo operación)")
R = {}
for p in PICK:
    f, v = fee.loc[key(p)], v2.loc[key(p)]
    R[p] = (f.holdout_ann, f.live_ann)
    print(f"  {p:4s} reserva {f.holdout_ann * 100:5.2f} / {v.holdout_ann * 100:5.2f}   en vivo {f.live_ann * 100:5.2f} / {v.live_ann * 100:5.2f}"
          f"   en vivo vs. fija igual {(f.live_ann - f.live_static_ann) * 100:+.2f}pp")

print("\n2) KRW 100 millones a 20 años: descuentos al promedio de dos periodos (unidad: KRW 100 millones)")
for p, (h, l) in R.items():
    m = (h + l) / 2
    cells = [f"{('-%.1fpp' % cut) if cut else 'sin desc.'} {(1 + m - cut / 100) ** 20:5.1f}" for cut in (0.0, 0.5, 1.0, 1.5)]
    print(f"  {p:4s} prom. {m * 100:5.2f}%  " + "  ".join(cells))

print("\n3) Peores años calendario (con los valores de fin de año de la serie diaria de la cuenta)")
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
for p in PICK:
    s = nav[f"{p[0]}:{PICK[p]}"]
    ye = s.groupby(s.index.year).last()
    yr = ye / ye.shift(1).fillna(s.iloc[0]) - 1
    w2 = yr.nsmallest(2)
    print(f"  {p:4s} " + ", ".join(f"{y}: {r * 100:+.1f}%" for y, r in w2.items())
          + f"  (año 2008 {yr.loc[2008] * 100:+.1f}%, año 2022 {yr.loc[2022] * 100:+.1f}%)")

print("\n4) Número de pruebas N en el libro de registro (spec/ledger.jsonl)")
for line in (BOOK / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
    e = json.loads(line)
    n = e.get("N", e.get("N_total", e.get("N_after")))
    if n is not None and e["event"] != "spec_v5_ko_results":
        print(f"  seq {e['seq']:2d} {e['event']:34s} N={n}" + (f" (nuevas {e['N_new']})" if "N_new" in e else ""))
