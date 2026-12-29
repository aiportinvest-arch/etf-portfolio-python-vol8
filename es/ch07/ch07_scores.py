"""Capítulo 7: lee los 18 candidatos del perfil A de la tabla de puntajes (v2_scores.csv) y resume el efecto del satélite.
Variable de entorno ETF_BOOK = carpeta de pruebas del libro (contiene sim/, results/)."""
import csv
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea los archivos de salida en ch07/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
rows = list(csv.DictReader(open(BOOK / "results" / "v2" / "v2_scores.csv", encoding="utf-8-sig")))
A = [r for r in rows if r["profile"] == "A"]
f = lambda r, k: float(r[k])
pc = lambda x: f"{x * 100:5.1f}"

print(f"Candidatos del perfil A: {len(A)}, presupuesto (caída máxima diaria) {A[0]['budget']}")
print("candidato      dise.   hold  real | cdDis  cdHold  cdReal     | CERtot  rot.  capt  recor | c1-3  pasa")
for r in A:
    ok = "".join("O" if r[c] == "True" else "x" for c in ("c1", "c2", "c3"))
    print(f"{r['cand']:<14} {pc(f(r, 'design_ann'))} {pc(f(r, 'holdout_ann'))} {pc(f(r, 'live_ann'))} |"
          f" {pc(f(r, 'design_mdd_d'))}  {pc(f(r, 'holdout_mdd_d'))}   {pc(f(r, 'live_mdd_d'))}   |"
          f" {pc(f(r, 'full_cer'))}  {f(r, 'turnover_ann'):5.2f} {f(r, 'upcap_on'):5.2f} {pc(f(r, 'crisis_cut_avg'))} | {ok}  {r['pass']}")

passed = sorted([r for r in A if r["pass"] == "True"], key=lambda r: -f(r, "full_cer"))
print("\nPasan los tres criterios:", len(passed), "->", ", ".join(r["cand"] for r in passed))
print("Mayor CER del periodo completo (mezcla del libro):", passed[0]["cand"])

# antes y después del satélite: empareja igual núcleo y superposición y resta
print("\nIgual núcleo y superposición: con satélite (SR20) - sin satélite (S0)")
print("núcl.-sup. rend. holdout  caída dis. diaria rotación  captura")
by = {r["cand"]: r for r in A}
for c in ("AREV", "C80", "C100"):
    for o in ("O0", "OV", "OG"):
        s, n = by[f"{c}-{o}-SR20"], by[f"{c}-{o}-S0"]
        print(f"{c}-{o:<6} {(f(s, 'holdout_ann') - f(n, 'holdout_ann')) * 100:+11.2f}%p"
              f" {(f(s, 'design_mdd_d') - f(n, 'design_mdd_d')) * 100:+12.2f}%p"
              f" {f(s, 'turnover_ann') - f(n, 'turnover_ann'):+10.2f} {f(s, 'upcap_on') - f(n, 'upcap_on'):+8.2f}")

# compara con los números de la tabla del capítulo 7 del libro principal
book = {"AREV-O0-SR20": (10.6, 12.3, 16.2, 11.1, -15.8, -14.4, -20.7, 1.11),
        "AREV-O0-S0": (10.8, 11.1, 16.6, 11.1, -20.0, -12.8, -22.3, 0.22),
        "C80-O0-S0": (9.1, 9.7, 15.5, 9.6, -25.1, -12.8, -25.1, 0.22)}
keys = ("design_ann", "holdout_ann", "live_ann", "full_cer", "design_mdd_d", "holdout_mdd_d", "live_mdd_d")
print("\nCotejo con la tabla del libro principal (redondeo a un decimal)")
for cand, vals in book.items():
    got = tuple(round(f(by[cand], k) * 100, 1) for k in keys) + (round(f(by[cand], "turnover_ann"), 2),)
    print(f"{cand:<14} {'igual' if got == vals else 'DIFF '} {got}")
r = by["AREV-O0-SR20"]
print("\nReceta A, ventanas de crisis (la base estática cayó más de 15%):")
for e in r["crisis_eps"].split(";"):
    print("  ", e)
print(f"Más días bajo un pico en el diseño: satélite {r['design_underwater_d']}, sin satélite {by['AREV-O0-S0']['design_underwater_d']},"
      f" 80% acciones {by['C80-O0-S0']['design_underwater_d']}")

# 1.ª ronda (sellada), tramo de diseño: satélites SM (3 mejores) y SD (dual) frente a S0 (ninguno)
d1 = list(csv.DictReader(open(BOOK / "results" / "design_sealed" / "design_all.csv", encoding="utf-8-sig")))
print(f"\nDiseño de 1.ª ronda (2007-2014), {len(d1)} candidatos")
for s in ("S0", "SM", "SD"):
    g = [r for r in d1 if r["sat"] == s]
    print(f"  {s}: {len(g)} candidatos, CER medio {sum(f(r, 'cer') for r in g) / len(g):.2%}, rotación media {sum(f(r, 'turnover_ann') for r in g) / len(g):.2f},"
          f" meses encendido {max(f(r, 'sat_on_share') for r in g):.0%}")
for p in "ABCD":
    top = [r for r in d1 if r["profile"] == p and r["rank_ok"] and float(r["rank_ok"]) == 1.0]
    print(f"  {p} primer lugar: " + ", ".join(f"{r['core']}-{r['overlay']}-{r['sat']}" for r in top))
