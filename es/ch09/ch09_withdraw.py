"""Capítulo 9: reescribir las tres reglas de retiro (fijo real W, salvaguarda de gasto GR, salvaguarda con reserva BKG), trayectoria por trayectoria,
correr las 96 trayectorias históricas de la prueba (work/withdraw_v2_inputs.parquet) e imprimir el resumen de la prueba y el remuestreo.
Variable de entorno ETF_BOOK = carpeta de pruebas del libro."""
import csv
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas del libro, lea los archivos de salida en ch09/out/.")
    sys.exit(2)
import pandas as pd

BOOK = Path(os.environ["ETF_BOOK"])
inp = pd.read_parquet(BOOK / "work" / "withdraw_v2_inputs.parquet")     # mensual: parte de crecimiento G, reserva K, inflación INFL


def path(G, K, INF, rate, rule, bk0):
    """Empieza en 100. Devuelve: ¿agotada?, mínimo real, valor final real, retiro total real, menor retiro real de un año."""
    sp = rate * 100
    bucket = (100 * bk0 if bk0 else 2 * sp) if rule == "BKG" else 0.0
    grow, cpi, peak, frozen = 100 - bucket, 1.0, 100 - bucket, False
    minw, spent, years, cum, ruin = 100.0, 0.0, [], [], False
    for t in range(len(G)):
        if t % 12 == 0 and t > 0:
            y_inf = cum[t - 1] / (cum[t - 13] if t >= 13 else 1.0)          # inflación de los últimos 12 meses
            yr = 1.0
            for x in G[t - 12:t]:
                yr *= 1 + x
            if rule == "W":
                sp *= y_inf
            elif rule == "GR":                                           # fuera de la banda de ±20%, ajustar 10%
                sp *= y_inf
                now = sp / max(grow + bucket, 1e-9)
                sp = sp * 0.9 if now > rate * 1.2 else sp * 1.1 if now < rate * 0.8 else sp
            else:                                                        # BKG: sin alza por inflación tras un año congelado
                sp = sp if frozen else sp * y_inf
                frozen = False
                if yr - 1 > 0.08:                                        # año bueno: rellenar la reserva hasta dos años
                    mv = min(max(2 * sp - bucket, 0), max(grow, 0))
                    grow, bucket = grow - mv, bucket + mv
        cpi *= 1 + INF[t]
        cum.append(cpi)
        grow *= 1 + G[t]
        bucket *= 1 + K[t]
        peak = max(peak, grow)
        m = sp / 12
        if rule == "BKG":
            tr12 = 1.0
            for x in G[max(0, t - 11):t + 1]:
                tr12 *= 1 + x
            bad = grow / peak - 1 < -0.05 or tr12 - 1 < 0                # mal momento: gastar la reserva, no vender acciones
            frozen = frozen or bad
            use_b = min(bucket, m) if bad else 0.0
            bucket -= use_b
            grow -= m - use_b
        else:
            grow -= m
        if grow + bucket <= 0:
            ruin = True
            break
        spent += m / cpi
        years.append(m / cpi)
        minw = min(minw, (grow + bucket) / cpi)
    ann = [sum(years[i:i + 12]) for i in range(0, len(years) // 12 * 12, 12)]
    return ruin, minw, (grow + bucket) / cpi, spent, min(ann)


BK0 = {"C50": None, "CREV": 0.15}
summ = {(r["alloc"], r["rate"], r["rule"]): r for r in csv.DictReader(open(BOOK / "results" / "v2" / "withdraw_v2_hist_summary.csv", encoding="utf-8-sig")) if r["set"] == "main"}
starts = pd.period_range("2007-01", "2014-12", freq="M")
print("Trayectorias históricas: meses de inicio 2007-01~2014-12 (96), cada una hasta 2026-10")
print("mezcla tasa regla| ruina mín. real (peor/med.)  final real (med.)  menor año (peor) | resumen: mín., final")
for alloc in ("C50", "CREV"):
    for rate in (0.04, 0.05):
        for rule in ("W", "GR", "BKG"):
            res = []
            for s in starts:
                x = inp.loc[s:]
                res.append(path(x["G_" + alloc].values, x["K_" + alloc].values, x["INFL"].values, rate, rule, BK0[alloc]))
            mins = sorted(r[1] for r in res)
            ends = sorted(r[2] for r in res)
            ref = summ[(alloc, str(rate), rule)]
            print(f"{alloc:<5} {rate:.0%}   {rule:<3} | {sum(r[0] for r in res):2d}   {mins[0]:6.1f} / {mins[47] / 2 + mins[48] / 2:5.1f}"
                  f"        {ends[47] / 2 + ends[48] / 2:6.1f}        {min(r[4] for r in res):5.2f}"
                  f"       | {float(ref['min_w_worst']):6.1f}  {float(ref['end_w_med']):6.1f}")

print("\nRemuestreo de 30 años (archivo de la prueba, 5,000 trayectorias, bloques medios de 6 meses)")
print("mezcla tasa regla| ruina30  mín. p5  final med final p5 año menor p5 total med")
for r in csv.DictReader(open(BOOK / "results" / "v2" / "boot_v2_out.csv", encoding="utf-8-sig")):
    if r["set"] == "main":
        print(f"{r['alloc']:<5} {float(r['rate']):.0%}   {r['rule']:<3} | {float(r['ruin30']):7.2%}   {float(r['min_w_p05']):8.0f}"
              f"   {float(r['end_w_med']):6.0f} {float(r['end_w_p05']):6.0f}   {float(r['min_y_p05']):8.2f}     {float(r['spend_med']):8.0f}")
    else:
        print(f"[call cubierta, 2013~] {r['alloc']:<10} final med {float(r['end_w_med']):.0f}, final p5 {float(r['end_w_p05']):.0f},"
              f" mín. real p5 {float(r['min_w_p05']):.0f}, total med {float(r['spend_med']):.0f}")
