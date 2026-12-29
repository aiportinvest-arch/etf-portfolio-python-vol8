"""Capítulo 19: aporte por casilla (anual y en el episodio de caída máxima) y rendimiento después de impuestos por cuenta.
Uso: ETF_BOOK=<carpeta de pruebas del libro> python ch19_contrib.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas, lea la salida guardada en ch19/out/.")
    sys.exit(2)
V5 = Path(os.environ["ETF_BOOK"]) / "results" / "v5"
cb = pd.read_csv(V5 / "v5_contrib_primary.csv", encoding="utf-8-sig")
sc = pd.read_csv(V5 / "v5_scores_primary.csv", encoding="utf-8-sig")
tax = pd.read_csv(V5 / "tax" / "after_tax_v2.csv", encoding="utf-8-sig")
SLOTS = ["\uc8fc\uc2dd", "\uc7a5\uae30\ucc44", "\uc911\uae30\ucc44", "\ubb3c\uac00\ucc44", "\uae08", "\uc6d0\uc790\uc7ac", "\ud604\uae08"]
HEAD = ["acc", "largos", "medios", "infl", "oro", "mat", "efec"]
CANDS = {"AREV-O0-SR20": "Receta A", "AAW-O0-SR20": "Variante", "AAW-O0-S0": "Variante sin sat"}
WIN = {"design": "diseño", "holdout": "reserva", "live": "en vivo"}

for kind, title, tot in (("annual_contrib", "Aporte anual (pp)", "_nav_ann"),
                         ("mdd_episode_contrib", "Aporte en el episodio de caída máxima (pp)", "_nav_mdd_episode")):
    print(f"[{title}]\n" + " " * 26 + "".join(f"{s:>7}" for s in HEAD) + "   suma    NAV")
    for w, wn in WIN.items():
        for c, n in CANDS.items():
            x = cb[(cb.cand == c) & (cb.window == w) & (cb.kind == kind)].set_index("slot")["value"]
            vals = [x.get(s) for s in SLOTS]
            cells = "".join("      —" if v is None else f"{v * 100:7.2f}" for v in vals)
            total = sum(v for v in vals if v is not None)
            print(f"  {wn:<8}{n:<16}{cells} {total * 100:6.2f} {x[tot] * 100:6.2f}")
    print()

print("Episodio de caída máxima (máximo → mínimo)")
for c, n in CANDS.items():
    r = sc[sc.cand == c].iloc[0]
    print(f"  {n:<18}" + "  ".join(f"{WIN[w]} {r[w + '_mdd_peak']}→{r[w + '_mdd_trough']}" for w in WIN))

print("\nRendimiento anual después de impuestos (%, KRW 10 millones de una vez, todo retirado al final)")
ACC = ["pretax", "general", "us_direct", "ISA", "pension_credit132", "pension_credit165", "pension_no_credit"]
print("  " + " " * 29 + "".join(f"{a:>11}" for a in ["antes", "general", "EEUU_dir", "ISA", "pens13.2", "pens16.5", "sin_créd"]))
for win in ("2015~2019", "2020~2026.10"):
    for c, n in CANDS.items():
        t = tax[(tax.rule == c) & (tax.window == win)].set_index("account")["ann"]
        print(f"  {win:<13}{n:<16}" + "".join(f"{t[a] * 100:11.2f}" for a in ACC))
g = tax[(tax.rule == "AREV-O0-SR20")].pivot(index="window", columns="account", values="ann")
print("Receta A, cuenta gravable por debajo de antes de impuestos (pp):", (g["pretax"] - g["general"]).mul(100).round(2).to_dict())
