"""Cap. 24: la ventana común que usa el sitio al cargar una receta del libro y los límites que los archivos de datos
declaran sobre sí mismos.
Entrada: ETF_SITE/data/etf/monthly.json, meta.json, seasonality.json, ETF_SITE/app/preset.js"""
import json, os, re, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea las salidas en ch24/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda n: json.loads((SITE / "data" / "etf" / n).read_text(encoding="utf-8"))
M, meta, sea = load("monthly.json"), load("meta.json"), load("seasonality.json")

# leer de preset.js solo las recetas de la vista coreana (PRESETS_KR)
js = (SITE / "app" / "preset.js").read_text(encoding="utf-8")
block = js[js.index("const PRESETS_KR"):js.index("};", js.index("const PRESETS_KR"))]
presets = {k: re.findall(r'\["(\w+)", (\d+)\]', body) for k, body in re.findall(r"(\w): \[(.*?)\],\n", block)}


def common_window(keys):  # commonWindow de engine.js: el tramo, contado desde el final, en que todos los ETF tienen valor
    T = len(M["months"]); s = T
    for t in range(T - 1, -1, -1):
        if all(M["returns"][k][t] is not None for k in keys):
            s = t
        else:
            break
    return s


print(f"Datos mensuales: {M['months'][0]} a {M['months'][-1]} ({len(M['months'])} meses); diarios al {meta['asof']}")
for k, picks in presets.items():
    keys = [a for a, _ in picks]
    s = common_window(keys)
    first = {a: next(i for i, x in enumerate(M["returns"][a]) if x is not None) for a in keys}
    late = max(first, key=first.get)
    print(f"  {k}: {len(keys)} ETF, total {sum(int(w) for _, w in picks)}%, ventana {M['months'][s]} a {M['months'][-1]}"
          f" ({len(M['months']) - s} m), último en cotizar {late} ({M['months'][first[late]]})")

print("\nETF con historia corta (meta.short_history, días hábiles):", meta.get("short_history"))
print("Nota de método de la estacionalidad (seasonality.json):")
print("  " + sea["method"])
print("Inicio de la nota de fuente de datos (meta.attribution):")
print("  " + meta["attribution"][:150])
