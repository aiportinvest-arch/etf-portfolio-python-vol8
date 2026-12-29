"""Cap. 23: reúne en una tabla el remuestreo de retiros a 30 años de las cuatro recetas y de la fija 50% acciones.
Entrada: ETF_BOOK/results/v5/withdraw_v5_boot.csv (A·B·D-2), ETF_BOOK/results/v2/boot_v2_out.csv (C todo clima, 50% acciones)
Ambos usan la misma semilla (20261114) y trayectorias: 5,000 x 360 meses, inicio 100, valores reales."""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea las salidas en ch23/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
v5 = pd.read_csv(BOOK / "results" / "v5" / "withdraw_v5_boot.csv")
v2 = pd.read_csv(BOOK / "results" / "v2" / "boot_v2_out.csv")
v2 = v2[v2["set"] == "main"].drop(columns="set")
both = pd.concat([v5, v2], ignore_index=True)
both["alloc"] = both["alloc"].replace({"D": "D-2", "CREV": "C todo clima", "C50": "50% acciones"})
ORDER = ["A", "B", "D-2", "C todo clima", "50% acciones"]
RULE = {"W": "real fijo", "GR": "salvaguarda", "BKG": "reserva+salv"}

for rate in (0.04, 0.05):
    print(f"\nRetiro {rate:.0%}  (ruina%, mínimo p5, final mediano, final p5, año flaco p5, total retirado mediano)")
    for rule in ("W", "GR", "BKG"):
        for a in ORDER:
            r = both[(both.alloc == a) & (both.rate.round(2) == rate) & (both.rule == rule)].iloc[0]
            print(f"  {RULE[rule]:12s} {a:13s} {r.ruin30 * 100:5.2f}% {r.min_w_p05:6.1f} {r.end_w_med:7.0f} {r.end_w_p05:6.0f}"
                  f" {r.min_y_p05:5.2f} {r.spend_med:5.0f}")

print("\nCeldas con ruina mayor que cero (30 años / 20 años):")
nz = both[both.ruin30 > 0].sort_values(["rate", "ruin30"])
for _, r in nz.iterrows():
    print(f"  {r.alloc:13s} {r.rate:.0%} {RULE[r.rule]:12s} {r.ruin30 * 100:.2f}% / {r.ruin20 * 100:.2f}%")

print("\nPrecio de la reserva (4%): salvaguarda con reserva frente a real fijo")
for a in ORDER:
    w = both[(both.alloc == a) & (both.rate.round(2) == 0.04) & (both.rule == "W")].iloc[0]
    b = both[(both.alloc == a) & (both.rate.round(2) == 0.04) & (both.rule == "BKG")].iloc[0]
    print(f"  {a:13s} final p5 {w.end_w_p05:4.0f} -> {b.end_w_p05:4.0f}, año flaco {w.min_y_p05:4.2f} -> {b.min_y_p05:4.2f},"
          f" total retirado {w.spend_med:3.0f} -> {b.spend_med:3.0f}")

# Probabilidades de ruina (%) con 5% real fijo del capítulo 23 del libro principal, frente al archivo
BOOK_RUIN = {"A": 0.12, "B": 0.12, "D-2": 0.24, "C todo clima": 0.6, "50% acciones": 2.5}
print("\nControl con el libro principal (ruina con 5% real fijo):")
for a, v in BOOK_RUIN.items():
    r = both[(both.alloc == a) & (both.rate.round(2) == 0.05) & (both.rule == "W")].iloc[0]
    print(f"  {a:13s} libro {v:.2f}% / archivo {r.ruin30 * 100:.2f}% -> {'igual' if abs(r.ruin30 * 100 - v) < 0.05 else 'distinto'}")
print("\nNota: la reserva de C todo clima empieza con el 15% en efectivo de la receta (CD 10 + bono 3 años 5); "
      "las demás empiezan con dos años del retiro del primer año.")
