"""Capítulo 12: releer los resultados de la prueba de retiros (96 trayectorias históricas, 5,000 remuestreadas).

Lee (carpeta de pruebas del libro): results/v2/withdraw_v2_hist.csv, results/v2/boot_v2_out.csv
CREV = todo clima + 15 en efectivo (receta C), C50 = 50% acciones estático. W fijo real, GR salvaguarda, BKG salvaguarda con reserva.
Requiere la variable de entorno ETF_BOOK.
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea la salida guardada en ch12/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results/v2"
NAME = {"CREV": "Todo clima", "C50": "Acciones 50%", "W": "Fijo real", "GR": "Salvaguarda", "BKG": "Salv.+reserva"}

h = pd.read_csv(RES / "withdraw_v2_hist.csv")
h = h[h.set == "main"]
print("== 1. Trayectorias históricas: mes de inicio", h.start.min(), "a", h.start.max(), f"({h.start.nunique()}), inicio 100, real")
print(f"{'mezcla':<13}{'regla':<14}{'tasa':>4}{'ruina':>7}{'mín.(peor)':>11}{'fin med':>8}{'fin mín':>8}{'gasto año mín':>14}{'años':>9}")
for (al, rule, rate), g in h.groupby(["alloc", "rule", "rate"]):
    if (al, rule) in (("C50", "GR"), ("C50", "BKG")) or (rule != "W" and rate != 0.04):
        continue
    print(f"{NAME[al]:<13}{NAME[rule]:<14}{rate:>4.0%}{f'{g.ruined.sum()}/{len(g)}':>7}{g.min_real_w.min():>10.0f}"
          f"{g.end_real_w.median():>8.0f}{g.end_real_w.min():>8.0f}{g.min_y.min():>12.2f}"
          f"{g.years.min():>5.1f}~{g.years.max():.1f}")

print("\n== 2. El mes de inicio decide el resultado (4% fijo real)")
for al in ("C50", "CREV"):
    g = h[(h.alloc == al) & (h.rule == "W") & (h.rate == 0.04)].set_index("start")
    for s in ("2007-11", "2009-03"):
        print(f"{NAME[al]:<13} inicio {s}: mínimo real {g.loc[s, 'min_real_w']:.1f}, final real {g.loc[s, 'end_real_w']:.0f}")
    worst, best = g.end_real_w.idxmin(), g.end_real_w.idxmax()
    print(f"{'':<13} menor final desde {worst} ({g.end_real_w.min():.0f}),"
          f" mayor desde {best} ({g.end_real_w.max():.0f})")

b = pd.read_csv(RES / "boot_v2_out.csv")
m = b[b.set == "main"]
print("\n== 3. Remuestreo de 30 años (5,000 trayectorias, inicio 100, real)")
print(f"{'mezcla':<13}{'regla':<14}{'tasa':>4}{'ruina30':>8}{'mín p5':>7}{'fin med':>8}{'fin p5':>7}{'año p5':>7}{'gasto med':>10}")
for _, r in m.sort_values(["alloc", "rate", "rule"], ascending=[False, True, False]).iterrows():
    print(f"{NAME[r.alloc]:<13}{NAME[r.rule]:<14}{r.rate:>4.0%}{r.ruin30:>8.2%}{r.min_w_p05:>7.0f}"
          f"{r.end_w_med:>8.0f}{r.end_w_p05:>7.0f}{r.min_y_p05:>7.2f}{r.spend_med:>10.0f}")
c4 = m[(m.alloc == "CREV") & (m.rate == 0.04)].set_index("rule")
print(f"Todo clima 4% fijo real, trayectorias en ruina: {c4.loc['W', 'ruin30'] * 5000:.0f} / 5000")
print(f"Precio de la reserva: final p5 {c4.loc['W', 'end_w_p05']:.0f} -> {c4.loc['BKG', 'end_w_p05']:.0f},"
      f" gasto total mediano {c4.loc['W', 'spend_med']:.0f} -> {c4.loc['BKG', 'spend_med']:.0f},"
      f" año flaco p5 {c4.loc['W', 'min_y_p05']:.2f} -> {c4.loc['BKG', 'min_y_p05']:.2f}")

print("\n== 4. Solo pagos de call cubierta frente a todo clima + reserva 4% (datos desde 2013-07)")
s = pd.read_csv(RES / "withdraw_v2_hist_summary.csv").set_index("alloc")
cc = b[b.set == "cc_2013span"].set_index("alloc")
for k, lab in (("XYLD_DIST", "Solo pagos de call cubierta"), ("CREV_BKG4", "Todo clima + reserva 4%")):
    print(f"{lab:<28} historia ({s.loc[k, 'n']} inicios): fin med {s.loc[k, 'end_w_med']:.0f}, gasto med {s.loc[k, 'spend_med']:.0f}"
          f" | remuestreo: fin med {cc.loc[k, 'end_w_med']:.0f}, fin p5 {cc.loc[k, 'end_w_p05']:.0f},"
          f" gasto med {cc.loc[k, 'spend_med']:.0f}, mín p5 {cc.loc[k, 'min_w_p05']:.0f}")
