"""Capítulo 9: llevar a Python simulateRebalance (engine/engine.js), que usa la pantalla de rebalanceo (app/rebalance.html),
recalcular los cinco métodos con los rendimientos mensuales del sitio (data/etf/monthly.json) y, si hay node, revisar el motor JavaScript.
Variable de entorno ETF_SITE = raíz del código del sitio (con app/, engine/, data/)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea los archivos de salida en ch09/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))


def common_window(series):                   # commonWindow de engine.js: inicio del último tramo continuo con todos los valores
    s = len(series[0])
    for t in range(len(series[0]) - 1, -1, -1):
        if all(x[t] is not None for x in series):
            s = t
        else:
            break
    return s


def simulate(rets, target, mode, band=0.05, cost_bps=10):
    hold, values, turnover, trades = list(target), [1.0], 0.0, 0
    T = len(rets[0])
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold)
        w = [h / V for h in hold]
        m = t + 1
        due = mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0) \
            or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w)))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2      # compras = ventas
            cost = traded * 2 * cost_bps / 1e4
            V -= cost
            hold = [wi * V for wi in target]
            turnover += traded / (V + cost)
            trades += 1
        values.append(V)
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    r = [values[k + 1] / values[k] - 1 for k in range(T)]
    mu = sum(r) / T
    vol = (sum((x - mu) ** 2 for x in r) / (T - 1)) ** 0.5 * 12 ** 0.5
    return {"end": values[-1], "cagr": values[-1] ** (12 / T) - 1, "vol": vol, "mdd": mdd, "turn": turnover / (T / 12), "trades": trades}


MODES = {"none": "nunca", "monthly": "mensual", "quarterly": "trimestral", "annual": "anual", "band": "banda"}


def run(picks, band):
    names = [a for a, _ in picks]
    tw = sum(w for _, w in picks)
    target = [w / tw for _, w in picks]
    series = [M["returns"][a] for a in names]
    s0 = common_window(series)
    rets = [x[s0:] for x in series]
    print(f"\n{' '.join(f'{a} {w}' for a, w in picks)} | {M['months'][s0]}~{M['months'][-1]} ({len(rets[0])} meses), 10 pb por lado, banda ±{band * 100:.0f}pp")
    print("  método       final  rend.   vol.  caída máx. rotación  operaciones")
    out = {}
    for m, lab in MODES.items():
        x = simulate(rets, target, m, band)
        out[m] = x["end"]
        print(f"  {lab:<11} {x['end']:5.2f}x {x['cagr']:+6.1%}  {x['vol']:5.0%}  {x['mdd']:+6.0%}  {x['turn']:7.0%}  {x['trades']:6d}")
    return names, target, s0, out


picks1 = [("KODEX200", 40), ("TIGERUS500", 40), ("KODEXGOLD", 20)]
picks2 = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20), ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)]   # botón de la receta A del libro
r1 = run(picks1, 0.05)
r2 = run(picks2, 0.05)

node = shutil.which("node")
if node:
    eng = (SITE / "engine" / "engine.js").resolve().as_uri()
    for names, target, s0, out in (r1, r2):
        js = (f"import {{ simulateRebalance }} from '{eng}';"
              f"const M = {json.dumps({a: M['returns'][a][s0:] for a in names})};"
              f"const R = {json.dumps(names)}.map(a => M[a]);"
              f"console.log(JSON.stringify(['none','monthly','quarterly','annual','band'].map(m => simulateRebalance(R, {json.dumps(target)}, {{mode: m, band: 0.05, costBps: 10}}).end)));")
        ends = json.loads(subprocess.run([node, "--input-type=module", "-e", js], capture_output=True, text=True, check=True).stdout)
        gap = max(abs(a - b) for a, b in zip(ends, out.values()))
        print(f"motor node, mayor diferencia en el múltiplo final ({names[0]} y otros): {gap:.2e}")
else:
    print("node no encontrado, se omite la revisión del motor JavaScript")
