"""Capítulo 11: rehacer la ventana (commonWindow) y la tabla de cinco reglas (simulateRebalance) de la pantalla de rebalanceo.

Lee (bajo la raíz del código del sitio): data/etf/monthly.json, engine/engine.js. Requiere la variable de entorno ETF_SITE.
"""
import json, os, subprocess, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea la salida guardada en ch11/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data/etf/monthly.json").read_text(encoding="utf-8"))
months, R = M["months"], M["returns"]
SETS = {
    "B": [("TIGERUS500", 30), ("MSCIDM", 10), ("K200TR", 10), ("TIGERDIV", 10),
          ("KODEXNQ100", 15), ("KTB10", 15), ("GOLDKRX", 10)],
    "B (TIGERUS500 40, sin TIGERDIV)": [("TIGERUS500", 40), ("MSCIDM", 10), ("K200TR", 10),
                                     ("KODEXNQ100", 15), ("KTB10", 15), ("GOLDKRX", 10)],
    "A": [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20), ("KTB10", 12),
          ("GOLDKRX", 8), ("TIGERSEMI", 10)],
}


def common_window(series):
    """engine.js líneas 85-89: retroceder desde el final mientras todos los nombres tengan valor."""
    s = len(series[0])
    for t in range(len(series[0]) - 1, -1, -1):
        if all(x[t] is not None for x in series):
            s = t
        else:
            break
    return s


def simulate(rets, target, mode, band=0.05, cost_bps=10):
    """engine.js líneas 48-66: avanzar con rendimientos mensuales y volver al objetivo en los meses fijados (o al salir de la banda)."""
    hold, values, turnover = list(target), [1.0], 0.0
    T = len(rets[0])
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold)
        w = [h / V for h in hold]
        m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - ti) > band for wi, ti in zip(w, target))))
        if due:
            traded = sum(abs(h - ti * V) for h, ti in zip(hold, target)) / 2
            cost = traded * 2 * cost_bps / 1e4
            V -= cost
            hold = [ti * V for ti in target]
            turnover += traded / (V + cost)
        values.append(V)
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    r = [values[i + 1] / values[i] - 1 for i in range(T)]
    mu = sum(r) / T
    vol = (sum((x - mu) ** 2 for x in r) / (T - 1)) ** 0.5 * 12 ** 0.5
    return {"end": values[-1], "cagr": values[-1] ** (12 / T) - 1, "vol": vol, "mdd": mdd, "turn": turnover / (T / 12)}


MODES = [("none", "Nunca"), ("monthly", "Mensual"), ("quarterly", "Trimestral"), ("annual", "Anual"), ("band", "Banda ±5pp")]
print("Datos:", months[0], "a", months[-1], f"({len(months)} meses)")
ends = {}
for name, picks in SETS.items():
    series = [R[a] for a, _ in picks]
    first = {a: months[next(i for i, x in enumerate(R[a]) if x is not None)] for a, _ in picks}
    s0 = common_window(series)
    tot = sum(w for _, w in picks)
    target = [w / tot for _, w in picks]
    rets = [x[s0:] for x in series]
    print(f"\n== {name}: ventana común de datos {months[s0]} a {months[-1]} ({len(months) - s0} meses)")
    print("   primer mes por nombre:", ", ".join(f"{a} {m}" for a, m in sorted(first.items(), key=lambda kv: kv[1])))
    for mode, label in MODES:
        x = simulate(rets, target, mode)
        ends[(name, mode)] = x["end"]
        print(f"   {label:<11} {x['end']:.2f}x  anual {x['cagr']:+.1%}  vol {x['vol']:.0%}"
              f"  caída máx. {x['mdd']:.0%}  rotación {x['turn']:.0%}")
    print(f"   banda frente a no rebalancear {ends[(name, 'band')] / ends[(name, 'none')] - 1:+.0%}")

js = ("const E = await import(process.argv[1]); const fs = await import('node:fs');"
      "const M = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const p = JSON.parse(process.argv[3]);"
      "const tw = p.reduce((s, x) => s + x[1], 0), series = p.map(x => M.returns[x[0]]), s0 = E.commonWindow(series);"
      "const rets = series.map(r => r.slice(s0)), tg = p.map(x => x[1] / tw);"
      "console.log(JSON.stringify({s0, ends: ['none','monthly','quarterly','annual','band'].map(m => E.simulateRebalance(rets, tg, {band: 0.05, costBps: 10, mode: m}).end)}));")
print("\n== frente al motor node")
for name, picks in SETS.items():
    try:
        out = subprocess.run(["node", "--input-type=module", "-e", js, (SITE / "engine/engine.js").as_uri(),
                              str(SITE / "data/etf/monthly.json"), json.dumps(picks)],
                             capture_output=True, text=True, check=True)
        e = json.loads(out.stdout)
        d = max(abs(a - ends[(name, m)]) for a, (m, _) in zip(e["ends"], MODES))
        print(f"{name}: inicio {months[e['s0']]}, mayor diferencia en el valor final {d:.1e}")
    except (OSError, subprocess.CalledProcessError) as ex:
        print(name, "node falló:", ex)
