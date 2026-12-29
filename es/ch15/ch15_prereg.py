"""Capítulo 15: lee el prerregistro del sitio (data/etf/prereg.json), recalcula su estado y compara el texto de pantalla
(i18n/es.json), los parámetros registrados y el archivo de registro del código. Luego corre las dos revisiones de fuga de precios.
"""
import json
import os
import re
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código fuente del sitio) no está definida. Sin él, lea la salida guardada en ch15/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
pre = json.loads((SITE / "data" / "etf" / "prereg.json").read_text(encoding="utf-8"))
reg = pre["registry"]

print("== 1. Registro y estado en el archivo publicado")
print("datos al", pre["asof"], "/ registrado", reg["registered"], "/ periodo de evaluación", reg["evaluation_months"], "meses")
need = reg["evaluation_months"] * 21                      # same conversion as derive_etf.py:249
oos = pre["out_of_sample_days_so_far"]
print(f"días fuera de muestra {oos} / necesarios {need} -> estado recalculado: {'evaluation pending' if oos < need else 'due'}"
      f" (el archivo dice: {pre['status']})")
for s in reg["studies"]:
    print(f"  {s['id']} {s['asset']:<9} {s['rule']:<9} {s['metric']:<22} {s['params']}")
print("Lo exploratorio dentro de muestra va en una clave aparte (exploratory_in_sample)")
for k, o in pre["exploratory_in_sample"].items():
    for tk, r in o.items():
        a, b = r["strategy"], r["buy_hold"]
        print(f"  {k:<10} {tk}: regla {a['cagr']:+.1%}/a cd {a['mdd']:.1%} Sharpe {a['sharpe0']:.2f}"
              f" | mantener {b['cagr']:+.1%}/a cd {b['mdd']:.1%} Sharpe {b['sharpe0']:.2f}  ({r['from']}~{r['to']})")
keys = sorted({tk for o in pre["exploratory_in_sample"].values() for tk in o})
print("Claves de lo exploratorio:", keys, "/ research.html:35 agrega la fila de mantener para la clave t40 ->", "presente" if "t40" in keys else "ausente")

print("\n== 2. Texto de pantalla y parámetros registrados")
ko = json.loads((SITE / "i18n" / "es.json").read_text(encoding="utf-8"))
for key in ("res.h.H1", "res.h.H3"):
    nums = re.findall(r"(\d+)(%| días)", ko[key])
    print(f"{key}: cifras en el texto {nums}")
print("registrado: H1 target =", reg["studies"][0]["params"]["target"], "/ H3 vol_window =", reg["studies"][2]["params"]["vol_window"])

print("\n== 3. Registro en el código (pipeline/registry_etf.json) y en el archivo publicado")
src_reg = json.loads((SITE / "pipeline" / "registry_etf.json").read_text(encoding="utf-8"))
print("archivo fuente:   ", src_reg["registered"], [s["asset"] for s in src_reg["studies"]])
print("archivo publicado:", reg["registered"], [s["asset"] for s in reg["studies"]])
print("mismo registro:", src_reg == reg)

print("\n== 4. Fuga 1, valores: la expresión de derive_etf.py:414 (último precio inventado 241.93)")
px = 241.93
pat = rf"(?<![\d.])({re.escape(f'{px:.2f}')}|{round(px)}\.0+)(?![\d])"
print("expresión:", pat)
for txt in ['{"cur_dd":-0.432}', '{"x":241.93}', '{"x":242.0}', '{"x":1241.93}', '{"x":241.935}', '{"x":242}']:
    print(f"{txt:<20} {'detectado como fuga' if re.search(pat, txt) else 'pasa'}")

print("\n== 5. Fuga 2, nombres: claves vetadas de build.py:117 sobre los data/etf/*.json publicados")
FORBID = {"close", "price", "ohlc", "open", "high", "low", "o", "h", "l", "qv_med30", "qv_med365", "amihud90", "adj_close", "last_price"}


def walk(o, found, where):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in FORBID:
                found.append(f"{where}:{k}")
            walk(v, found, where)
    elif isinstance(o, list):
        for v in o:
            walk(v, found, where)


files = sorted((SITE / "data" / "etf").glob("*.json"))
found = []
for f in files:
    walk(json.loads(f.read_text(encoding="utf-8")), found, f.name)
print(f"{len(files)} archivos, {len(found)} claves vetadas", found[:5])
