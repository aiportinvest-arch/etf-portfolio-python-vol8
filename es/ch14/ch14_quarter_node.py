"""Capítulo 14: corre simulateRebalance del motor del sitio (engine/engine.js) en node y lo coteja con una versión en Python.

La versión en Python anota los meses con operación: ¿'trimestral' cae en mar/jun/sep/dic del calendario y la rotación es de un lado?
Los rendimientos son sintéticos (semilla 7), no cifras reales del mercado.
"""
import json
import os
import random
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código fuente del sitio) no está definida. Sin él, lea la salida guardada en ch14/out/.")
    sys.exit(2)
ENGINE = (Path(os.environ["ETF_SITE"]) / "engine" / "engine.js").resolve().as_uri()

rnd = random.Random(7)
T = 24
rets = [[rnd.gauss(0.008, 0.045) for _ in range(T)],     # casilla que oscila como acciones
        [rnd.gauss(0.003, 0.012) for _ in range(T)],     # casilla más calmada, como bonos
        [rnd.gauss(0.004, 0.035) for _ in range(T)]]     # casilla que va por su lado, como el oro
target = [0.6, 0.3, 0.1]


def node_run(mode, band=0.05, cost=10):
    js = (f"import {{ simulateRebalance }} from '{ENGINE}';"
          f"const r = simulateRebalance({json.dumps(rets)}, {json.dumps(target)}, "
          f"{{ mode: '{mode}', band: {band}, costBps: {cost} }});"
          "console.log(JSON.stringify({ end: r.end, turn: r.turnoverPerYear, trades: r.trades, mdd: r.mdd }));")
    out = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def py_run(mode, band=0.05, cost=10, start_month=1):
    """Líneas 48-66 de engine.js trasladadas. Devuelve además los meses del calendario con operación."""
    hold, V, turnover, months = list(target), 1.0, 0.0, []
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold)
        w = [h / V for h in hold]
        m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w))))
        if due:
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2   # compras = ventas (un lado)
            c = traded * 2 * cost / 1e4
            V -= c
            hold = [wi * V for wi in target]
            turnover += traded / (V + c)
            months.append((start_month - 1 + t) % 12 + 1)
    return {"end": V, "turn": turnover / (T / 12), "trades": len(months)}, months


print("== 1. node (engine.js) contra la versión en Python")
for mode in ("quarterly", "band", "monthly", "annual"):
    a = node_run(mode)
    b, months = py_run(mode)
    same = abs(a["end"] - b["end"]) < 1e-12 and abs(a["turn"] - b["turn"]) < 1e-12 and a["trades"] == b["trades"]
    print(f"{mode:<9} node final {a['end']:.6f} rot {a['turn']:.4f} ops {a['trades']:>2} | "
          f"python {b['end']:.6f} {b['turn']:.4f} {b['trades']:>2}  {'igual' if same else 'difiere'}")

print("\n== 2. Meses en que opera 'quarterly' (depende del primer mes de la ventana común)")
for label, start in [("inicio 2022-01 (recetas A, D)", 1), ("inicio 2023-07 (recetas B, C)", 7), ("inicio 2023-08 (supuesto)", 8)]:
    _, months = py_run("quarterly", start_month=start)
    print(f"{label:<28} -> {sorted(set(months))}")

print("\n== 3. Base de rotación: la pantalla cuenta un lado (media de compras más ventas), el motor del libro los dos")
q, _ = py_run("quarterly")
print(f"trimestral sintético: base de pantalla {q['turn']:.1%} al año -> dos lados {2 * q['turn']:.1%} al año")
