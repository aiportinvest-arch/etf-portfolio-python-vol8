"""Capítulo 18: lee las tablas de puntajes de las pruebas de la Parte II (v5) y pone cada receta junto a su variante de siete casillas.
Uso: ETF_BOOK=<carpeta de pruebas del libro> python ch18_scores.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida (carpeta de pruebas del libro). Sin ella, lea las salidas en ch18/out/.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results"
p = pd.read_csv(R / "v5" / "v5_scores_primary.csv", encoding="utf-8-sig")
s = pd.read_csv(R / "v5" / "v5_scores_stand.csv", encoding="utf-8-sig")
v2 = pd.read_csv(R / "v2" / "v2_scores.csv", encoding="utf-8-sig")
NAME = {"AREV-O0-SR20": "Receta A", "AAW-O0-SR20": "Variante A", "AAW-O0-S0": "Var. A sin sat",
        "BREV-O0-S0": "Receta B", "BAW-O0-S0": "Variante B", "D2-O0-S0": "Receta D-2", "DAW-O0-S0": "Variante D",
        "CREV-O0-S0": "Receta C", "AW5-O0-S0": "Clásica 5", "AW7-O0-S0": "Clásica 7"}
ORDER = list(NAME)
WIN = {"design": "Diseño 2007-14", "holdout": "Reserva 2015-19", "live": "En vivo 2020-oct 26"}


def row(df, cand):
    return df[df.cand == cand].iloc[0]


for w, title in WIN.items():
    print(f"[{title}]\n  {'mezcla':<24} anual    vol    CER  MDDdía vs. fija rotación  bajo máx")
    for c in ORDER:
        for tag, df in (("", p), (" (sustituto)", s)):
            if c not in set(df.cand):
                continue
            r = row(df, c)
            ex = (r[f"{w}_ann"] - r[f"{w}_static_ann"]) * 100
            print(f"  {(NAME[c] + tag):<24}{r[f'{w}_ann'] * 100:6.2f} {r[f'{w}_vol'] * 100:6.2f} "
                  f"{r[f'{w}_cer'] * 100:6.2f} {r[f'{w}_mdd_d'] * 100:7.2f} {ex:+7.2f} "
                  f"{r[f'{w}_turn_ann'] * 100:6.0f}% {int(r[f'{w}_underwater_d']):6d}")

print("\nReceta frente a variante de siete casillas: brecha de CER (receta - variante, puntos)")
lower = 0
for pre, var in (("AREV-O0-SR20", "AAW-O0-SR20"), ("BREV-O0-S0", "BAW-O0-S0"), ("D2-O0-S0", "DAW-O0-S0")):
    d = [(row(p, pre)[f"{w}_cer"] - row(p, var)[f"{w}_cer"]) * 100 for w in WIN]
    lower += sum(x > 0 for x in d)
    print(f"  {NAME[pre]:<9}" + "  ".join(f"{x:5.2f}" for x in d))
print(f"  celdas donde la variante tiene menor CER: {lower} / 9")
print("Peso medio en acciones (diseño, reserva, en vivo):",
      {NAME[c]: [int(row(p, c)[f"{w}_avg_eq"]) for w in WIN] for c in ("AREV-O0-SR20", "AAW-O0-SR20", "BREV-O0-S0", "BAW-O0-S0")})

print("\nRecetas repetidas (v5) frente a la segunda prueba (v2): mayor brecha anual")
for c in ("AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0"):
    m = max(abs(row(p, c)[f"{w}_ann"] - row(v2, c)[f"{w}_ann"]) for w in WIN)
    print(f"  {NAME[c]:<9} {m:.2e}")

print("\nExceso sobre la mezcla fija con igual peso en acciones (v2, puntos)")
pos = zero = 0
for c, n in (("AREV-O0-SR20", "A"), ("BREV-O0-S0", "B"), ("CREV-O0-S0", "C"), ("D2-O0-S0", "D-2"), ("D1-O0-S0", "D-1")):
    r = row(v2, c)
    ex = [(r[f"{w}_ann"] - r[f"{w}_static_ann"]) * 100 for w in WIN]
    pos += sum(round(x, 1) > 0 for x in ex); zero += sum(round(x, 1) == 0 for x in ex)
    print(f"  {n:<4}" + "  ".join(f"{x:+6.2f}" for x in ex))
print(f"  positivas a un decimal: {pos} celdas, 0.0: {zero} celdas (de 15)")

print("\nEpisodio de caída máxima en vivo y aporte por casilla (puntos): clásicas y receta C")
cb = pd.read_csv(R / "v5" / "v5_contrib_primary.csv", encoding="utf-8-sig")
SL = ["\uc8fc\uc2dd", "\uc7a5\uae30\ucc44", "\uc911\uae30\ucc44", "\ubb3c\uac00\ucc44", "\uae08", "\uc6d0\uc790\uc7ac", "\ud604\uae08", "\ub9ac\uce20"]  # nombres de casilla tal como están en el CSV
ES = dict(zip(SL, ["acc", "largos", "medios", "infl", "oro", "mat", "efec", "REIT"]))
for c in ("AW5-O0-S0", "AW7-O0-S0", "CREV-O0-S0"):
    r = row(p, c)
    x = cb[(cb.cand == c) & (cb.window == "live") & (cb.kind == "mdd_episode_contrib")].set_index("slot")["value"]
    print(f"  {NAME[c]:<11}{r['live_mdd_peak']}->{r['live_mdd_trough']} "
          + " ".join(f"{ES[s]} {x[s] * 100:+.1f}" for s in SL if s in x) + f" | NAV {x['_nav_mdd_episode'] * 100:.1f}")
