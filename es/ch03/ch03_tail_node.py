"""Capítulo 3, práctica 3: reescribir en Python la cola de varios días traslapados (tail) y cotejarla con el motor
engine2.js de la pantalla, llamado desde node. Lee data/etf/lab.json (índice, inicio de ventana = 100), risk.json, engine2.js"""
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código del sitio) no está definida. Sin el código, lea la salida guardada en ch03/out/.")
    sys.exit(2)
S = Path(os.environ["ETF_SITE"])
lab = json.loads((S / "data/etf/lab.json").read_text(encoding="utf-8"))
risk = json.loads((S / "data/etf/risk.json").read_text(encoding="utf-8"))
K, H, Q, ANN = "KODEX200", 21, 0.95, 252
c_all = lab["assets"][K]["c"]
dates = lab["dates"][lab["assets"][K]["start"]:]
c = c_all[-ANN - 1:-1]          # la misma muestra que volcone.html: 252 valores hasta el día anterior al último


def quantile(a, q):              # cuantil con interpolación lineal de engine.js
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def tail(c, h, q):
    lr = [math.log(c[i + 1] / c[i]) for i in range(len(c) - 1)]
    s = [math.expm1(sum(lr[i - h + 1:i + 1])) for i in range(h - 1, len(lr))]
    v = quantile(s, 1 - q); bad = [x for x in s if x <= v]
    m, sd = statistics.mean(s), statistics.stdev(s)
    z = statistics.NormalDist().inv_cdf(1 - q)
    return {"n": len(s), "var": v, "cvar": statistics.mean(bad), "exceed": len(bad), "normalVar": m + sd * z, "worst": min(s)}


py = tail(c, H, Q)
print(f"{K}: muestra de {len(c)} valores ({dates[-ANN - 1]} ~ {dates[-2]}), {py['n']} ventanas traslapadas de {H} días")
JS = """
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const [eng, labPath, k, h, q, ann] = process.argv.slice(1);
const X = await import(pathToFileURL(eng).href);
X.CFG.ann = +ann; X.CFG.wins = [5, 10, 21, 63, 126, 252];
const c = JSON.parse(readFileSync(labPath, "utf8")).assets[k].c;
const w = c.slice(-(+ann) - 1, -1);
const t = X.tail(w, +h, +q), cone = X.volCone(c).find(r => r.n === 21);
console.log(JSON.stringify({ tail: t, cone21: cone }));
"""
out = subprocess.run(["node", "--input-type=module", "-e", JS, str(S / "engine/engine2.js"), str(S / "data/etf/lab.json"),
                      K, str(H), str(Q), str(ANN)], capture_output=True, text=True, check=True)
js = json.loads(out.stdout)
print("medida      Python     engine2.js(node)")
for k in ("var", "cvar", "normalVar", "worst"):
    print(f"  {k:<9} {py[k]:8.2%}   {js['tail'][k]:8.2%}")
print(f"  excesos      {py['exceed']} / {py['n']}   {js['tail']['exceed']} / {js['tail']['n']}")
print(f"  razón del VaR real al VaR de la curva normal {py['var'] / py['normalVar']:.2f}")
cn = js["cone21"]
print(f"\nCono de volatilidad, fila de 21 días: 5% {cn['q'][0]:.0%}, 50% {cn['q'][2]:.0%}, 95% {cn['q'][4]:.0%},"
      f" hoy {cn['now']:.0%}, parte del historial por debajo de hoy {cn['rank']:.0%}")

A = risk["assets"][K]
print(f"\nMedidas de un día (risk.json, todo el historial cotizado): VaR95 {A['var95']:.2%}, CVaR95 {A['cvar95']:.2%},"
      f" VaR99 {A['var99']:.2%}, peor día {A['worst_day']:.2%} ({A['worst_day_date']}), peor semana {A['worst_week']:.2%}")
for h in (1, 5, 21, 63):
    t = tail(c, h, Q)
    print(f"  VaR95 {h:>2} d {t['var']:7.1%}  CVaR95 {t['cvar']:7.1%}  curva normal {t['normalVar']:7.1%}  peor {t['worst']:7.1%}")
