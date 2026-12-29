"""Capítulo 10: releer las cifras de la receta A en los archivos de resultados de la prueba y cotejarlas con el libro principal.

Lee (carpeta de pruebas del libro): results/v2/v2_scores.csv, results/pocket/pocket.csv,
results/tax_v2c/after_tax_v2.csv, results/v2/v2_navs.parquet, spec/fees_1114b.json.
Requiere la variable de entorno ETF_BOOK.
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch10/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
W = ["design", "holdout", "live"]
CANDS = {"AREV-O0-SR20": "Receta A", "AREV-O0-S0": "Núcleo sin sat.", "C80-O0-S0": "Estático 80%"}
# Valores de la tabla del capítulo 10 del libro principal (%, un decimal)
BOOK = {"AREV-O0-SR20": [10.6, 12.3, 16.2, -15.8, -14.4, -20.7, 11.1],
        "AREV-O0-S0": [10.8, 11.1, 16.6, -20.0, -12.8, -22.3, 11.1],
        "C80-O0-S0": [9.1, 9.7, 15.5, -25.1, -12.8, -25.1, 9.6]}

sc = pd.read_csv(RES / "v2/v2_scores.csv").drop_duplicates(["profile", "cand"])
sc = sc[sc.profile == "A"].set_index("cand")
print("== 1. Tres tramos: rend. anual, caída máxima diaria, CER total (KRW, tras costos, antes de impuestos)")
for c, name in CANDS.items():
    r = sc.loc[c]
    vals = [r[f"{w}_ann"] * 100 for w in W] + [r[f"{w}_mdd_d"] * 100 for w in W] + [r.full_cer * 100]
    same = all(abs(round(v, 1) - b) < 0.05 for v, b in zip(vals, BOOK[c]))
    print(f"{name:<15} rend. " + " / ".join(f"{v:.1f}" for v in vals[:3])
          + "  caída " + " / ".join(f"{v:.1f}" for v in vals[3:6])
          + f"  CER {vals[6]:.1f}  rot. {r.turnover_ann:.2f}  crit. {'O' if r.c1 else 'X'}{'O' if r.c2 else 'X'}{'O' if r.c3 else 'X'}"
          + f"  libro {'igual' if same else 'difiere'}")
a = sc.loc["AREV-O0-SR20"]
print(f"CER en la reserva: A {a.holdout_cer:.2%} frente a estático con igual parte en acciones {a.holdout_static_cer:.2%}")
print(f"Reducción media de la caída en crisis {a.crisis_cut_avg:.1%}, captura al alza en meses encendidos {a.upcap_on:.2f}x")
print(f"Volatilidad anual diseño/reserva/vivo {a.design_vol:.2%} / {a.holdout_vol:.2%} / {a.live_vol:.2%}")

print("\n== 2. Reglas de corto plazo (primera ronda): rendimiento anual (caída máxima)")
pk = pd.read_csv(RES / "pocket/pocket.csv")
tab = pk.pivot(index="rule", columns="window", values="ann")[W] * 100
mdd = pk.pivot(index="rule", columns="window", values="mdd")[W] * 100
for rule in ["BRK", "BRK+STOP", "REV", "REV+STOP", "LEV", "LEV+STOP", "HOLD(same assets)", "HOLD(leveraged)"]:
    print(f"{rule.replace('HOLD(same assets)', 'MANTENER mismos').replace('HOLD(leveraged)', 'MANTENER apalanc.'):<18}" + "".join(f"{tab.loc[rule, w]:>8.1f}({mdd.loc[rule, w]:>4.0f})" for w in W))
hold = tab.loc["HOLD(same assets)"]
wins = [r for r in ["BRK", "REV", "LEV"] if all(tab.loc[r, w] > hold[w] for w in W)]
print("Reglas que superaron a 'mantener los mismos activos' en los tres tramos:", wins or "ninguna")

print("\n== 3. Rendimiento anual después de impuestos por cuenta (KRW 10 millones de una vez)")
tx = pd.read_csv(RES / "tax_v2c/after_tax_v2.csv")
tx = tx[(tx.profile == "A") & (tx.rule == "AREV-O0-SR20")]
for acc, g in tx.groupby("account", sort=False):
    g = g.set_index("window")
    print(f"{acc:<18} 2015~2019 {g.loc['2015~2019', 'ann']:.2%}  2020~2026.10 {g.loc['2020~2026.10', 'ann']:.2%}"
          f"  final KRW {g.loc['2020~2026.10', 'end_\ub9cc\uc6d0'] / 100:.2f}M / impuesto KRW {g.loc['2020~2026.10', 'tax_\ub9cc\uc6d0'] / 100:.2f}M")

print("\n== 4. Dos caídas en la trayectoria diaria y la recuperación")
nav = pd.read_parquet(RES / "v2/v2_navs.parquet")
for c, name in CANDS.items():
    v = nav[f"A:{c}"]
    fall = v["2020-03-23"] / v[:"2020-02-19"].max() - 1
    peak = v[:"2020-03-23"].max()
    after = v["2020-03-24":]
    back = after[after >= peak].index[0]
    days = len(v["2020-03-24":back])
    fall26 = v["2026-10-26"] / v["2026-06-22"] - 1
    print(f"{name:<15} 2020-02-19->03-23 {fall:.1%}, recuperado {back.date()} ({days} días), 2026-06-22->10-26 {fall26:.1%}")

print("\n== 5. Cuotas y costo total (spec/fees_1114b.json, % al año)")
fee = json.loads((RES.parent / "spec/fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
CODE = {"TIGERUS500": "360750", "KODEXNQ100": "379810", "K200TR": "278530", "KTB10": "148070",
        "GOLDKRX": "411060", "TIGERSEMI": "381180", "CD91": "357870"}
PARTS = {"Núcleo 80": [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 10), ("KTB10", 12), ("GOLDKRX", 8)],
         "Satélite 20": [("K200TR", 10), ("TIGERSEMI", 10)]}
for a, code in CODE.items():
    f = fee[code]
    print(f"{a:<11} cuota {f[0]:.4f}  total (TER+operación) {f[2] + f[3]:.3f}")
for part, picks in PARTS.items():
    ter = sum(w / 100 * fee[CODE[a]][0] for a, w in picks)
    allin = sum(w / 100 * fee[CODE[a]][2] + w / 100 * fee[CODE[a]][3] for a, w in picks)
    print(f"{part}: parte de cuotas {ter:.3f}% al año, parte de costo total {allin:.3f}% al año")
