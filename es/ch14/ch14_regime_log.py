"""Capítulo 14: llama al motor de pruebas del libro (sim/engine_v2.py) tal cual, arma el registro mensual de las cinco recetas y
separa los meses con operación en cierres de trimestre y cambios de régimen. No escribe nada en la carpeta de pruebas.
"""
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK (carpeta de pruebas del libro) no está definida. Sin ella, lea la salida guardada en ch14/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
os.environ["V2_DATA"] = "daily_v2_fee2.parquet"      # mismos datos que la corrida con costo total (v2_fee2)
sys.dont_write_bytecode = True
sys.path.insert(0, str(BOOK / "sim"))
import engine_v2 as E  # noqa: E402
import pandas as pd    # noqa: E402

D = E.DataV2()
RULES = [("A", "AREV", "O0", "SR20"), ("B", "BREV", "O0", "S0"), ("C", "CREV", "O0", "S0"),
         ("D-1", "D1", "O0", "S0"), ("D-2", "D2", "O0", "S0")]
scores = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv", encoding="utf-8-sig").drop_duplicates("cand").set_index("cand")

print(f"{'rec.':<5}{'mes':>4}{'enc':>5}{'cam':>5}{'opera':>7}{'f-trm':>6}{'solo-c':>8}"
      f"{'rot(f-trm)':>12}{'rot(cam)':>9}{'rot/a':>7}{'arch':>6}")
logs = {}
for name, core, ovl, sat in RULES:
    nav, log = E.run(name[0], core, ovl, sat, D)
    lg = pd.DataFrame(log)
    lg["t"] = pd.to_datetime(lg["t"])               # t = mes mantenido; se decide al último cierre del mes anterior
    lg["decide"] = lg["t"].shift(1)
    lg["switch"] = lg["on"] != lg["on"].shift(1)
    lg.loc[0, "switch"] = False                      # el primer mes es la compra inicial
    lg["qend"] = lg["decide"].dt.month.isin([3, 6, 9, 12])   # ¿el día de decisión fue fin de trimestre (mar, jun, sep, dic)?
    traded = lg["turn"] > 0
    first = lg.index == 0
    q_turn = lg.loc[traded & lg.qend & ~first, "turn"].sum()
    s_turn = lg.loc[traded & ~lg.qend & ~first, "turn"].sum()
    yrs = len(lg) / 12
    ann = lg["turn"].sum() / yrs
    book = scores.loc[f"{core}-{ovl}-{sat}", "turnover_ann"]
    print(f"{name:<5}{len(lg):>4}{int(lg.on.sum()):>5}{int(lg.switch.sum()):>5}{int(traded.sum()):>6}"
          f"{int((traded & lg.qend).sum()):>6}{int((traded & ~lg.qend & ~first).sum()):>6}"
          f"{q_turn / yrs:>11.2f}{s_turn / yrs:>10.2f}{ann:>7.2f}{book:>7.2f}")
    logs[name] = lg

print("\nLa compra inicial del primer mes (2007-01), rotación 1.00, está en rot/a (0.05 al año en 238 meses).")

print("\n== Meses de cambio de régimen de D-2 (en vivo, 2020-01 a 2026-10)")
lg = logs["D-2"]
sw = lg[lg.switch & (lg.t >= "2020-01-01")]
for _, row in sw.iterrows():
    w = row["w"]
    state = "encendido" if row["on"] else "apagado"
    print(f"{row.decide.date()} decidido -> {state}: NQ {w.get('NQ', 0):.2f}  MIX {w.get('MIX', 0):.2f}  "
          f"KTB10 {w.get('KTB10', 0):.2f}  CASH {w.get('CASH', 0):.2f}  rot {row.turn:.2f}")

print("\n== Últimas seis filas del registro mensual de D-2")
for _, row in lg.tail(6).iterrows():
    print(f"decidido {row['decide'].date()}, hasta {row['t'].date()}  encendido={'sí' if row['on'] else 'no'}  acciones {row['eq']:.3f}  rot {row['turn']:.2f}")
