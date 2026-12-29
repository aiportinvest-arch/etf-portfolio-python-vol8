"""Ch 24: the common window the site uses when a book plan is loaded, and the limits the data files state
about themselves.
Input: ETF_SITE/data/etf/monthly.json, meta.json, seasonality.json, ETF_SITE/app/preset.js"""
import json, os, re, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the output files in ch24/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda n: json.loads((SITE / "data" / "etf" / n).read_text(encoding="utf-8"))
M, meta, sea = load("monthly.json"), load("meta.json"), load("seasonality.json")

# read only the Korean-view plans (PRESETS_KR) out of preset.js
js = (SITE / "app" / "preset.js").read_text(encoding="utf-8")
block = js[js.index("const PRESETS_KR"):js.index("};", js.index("const PRESETS_KR"))]
presets = {k: re.findall(r'\["(\w+)", (\d+)\]', body) for k, body in re.findall(r"(\w): \[(.*?)\],\n", block)}


def common_window(keys):  # commonWindow in engine.js: the run, counted from the end, in which every ETF has a value
    T = len(M["months"]); s = T
    for t in range(T - 1, -1, -1):
        if all(M["returns"][k][t] is not None for k in keys):
            s = t
        else:
            break
    return s


print(f"Monthly data: {M['months'][0]} to {M['months'][-1]} ({len(M['months'])} months); daily data as of {meta['asof']}")
for k, picks in presets.items():
    keys = [a for a, _ in picks]
    s = common_window(keys)
    first = {a: next(i for i, x in enumerate(M["returns"][a]) if x is not None) for a in keys}
    late = max(first, key=first.get)
    print(f"  {k}: {len(keys)} ETFs, total {sum(int(w) for _, w in picks)}%, window {M['months'][s]} to {M['months'][-1]}"
          f" ({len(M['months']) - s} mo), latest start {late} ({M['months'][first[late]]})")

print("\nShort-history ETFs (meta.short_history, trading days):", meta.get("short_history"))
print("Method note of the seasonality statistics (seasonality.json):")
print("  " + sea["method"])
print("Start of the data source note (meta.attribution):")
print("  " + meta["attribution"][:150])
