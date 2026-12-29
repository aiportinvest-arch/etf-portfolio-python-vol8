"""Capítulo 20: captura al alza guardada (v5_upcap), aportes por casilla y después de impuestos de la receta B y su variante, resumen de retiros.
Uso: ETF_BOOK=<carpeta de pruebas del libro> python ch20_bvariant.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas, lea la salida guardada en ch20/out/.")
    sys.exit(2)
V5 = Path(os.environ["ETF_BOOK"]) / "results" / "v5"
up = pd.read_csv(V5 / "v5_upcap_primary.csv", encoding="utf-8-sig")
cb = pd.read_csv(V5 / "v5_contrib_primary.csv", encoding="utf-8-sig")
tax = pd.read_csv(V5 / "tax" / "after_tax_v2.csv", encoding="utf-8-sig")
wd = pd.read_csv(V5 / "withdraw_v5_boot.csv", encoding="utf-8-sig")

print("Captura al alza (meses encendidos, frente a fija con el peso medio en acciones de todo el periodo)")
v2def = up[up["def"].str.startswith("v2")]
ES = {"full": "todo", "design": "dis.", "holdout": "res.", "live": "vivo"}
for cand in ["AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0", "AAW-O0-SR20", "AAW-O0-S0",
             "BAW-O0-S0", "DAW-O0-S0", "AW5-O0-S0", "AW7-O0-S0"]:
    x = v2def[v2def.cand == cand].set_index("window")
    print(f"  {cand:<14} fija {int(x.loc['full', 'static_eq'])}%  "
          + "  ".join(f"{ES[w]} {x.loc[w, 'value']:.2f}({int(x.loc[w, 'on_months'])})" for w in ("full", "design", "holdout", "live")))

SLOTS = ["\uc8fc\uc2dd", "\uc7a5\uae30\ucc44", "\uc911\uae30\ucc44", "\ubb3c\uac00\ucc44", "\uae08", "\uc6d0\uc790\uc7ac", "\ud604\uae08"]
print("\nReceta B y variante, episodio de caída máxima (pp)\n" + " " * 22 + "   acc largo medio  infl   oro   mat  efec")
for w in ("design", "holdout", "live"):
    for c in ("BREV-O0-S0", "BAW-O0-S0"):
        x = cb[(cb.cand == c) & (cb.window == w) & (cb.kind == "mdd_episode_contrib")].set_index("slot")["value"]
        print(f"  {ES[w]:<8}{c:<12}" + "".join("     —" if s not in x else f"{x[s] * 100:6.1f}" for s in SLOTS)
              + f"   NAV {x['_nav_mdd_episode'] * 100:6.1f}")

print("\nAnual después de imp. (%): antes general EEUU_directo ISA pensión13.2 pensión16.5 sin_crédito (montos en KRW)")
ACC = ["pretax", "general", "us_direct", "ISA", "pension_credit132", "pension_credit165", "pension_no_credit"]
for win in ("2015~2019", "2020~2026.10"):
    for c in ("BREV-O0-S0", "BAW-O0-S0"):
        t = tax[(tax.rule == c) & (tax.window == win)].set_index("account")
        print(f"  {win:<13}{c:<12}" + "".join(f"{t.loc[a, 'ann'] * 100:7.2f}" for a in ACC)
              + f"   gravable: final {t.loc['general', 'end_\ub9cc\uc6d0'] / 100:.2f} M, impuesto {t.loc['general', 'tax_\ub9cc\uc6d0'] / 100:.2f} M")

print("\nPrueba de retiros (5,000 trayectorias remuestreadas de 30 años, inicio 100)")
for alloc in ("A", "B", "D"):
    for rate in (0.04, 0.05):
        r = wd[(wd.alloc == alloc) & (wd.rate == rate) & (wd.rule == "W")].iloc[0]
        print(f"  {alloc} real fijo {rate * 100:.0f}%: ruina en 30 años {r.ruin30 * 100:.2f}%  mediana real del patrimonio final {r.end_w_med:,.0f}")
