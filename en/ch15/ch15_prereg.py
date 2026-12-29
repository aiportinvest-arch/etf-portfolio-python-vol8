"""Chapter 15: read the site's pre-registration record (data/etf/prereg.json), recompute its status, and compare the screen
wording (i18n/en.json), the registered parameters and the registry file in the source. Then run both price-leak checks.
"""
import json
import os
import re
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (site source root) is not set. Without the site source, read the saved output in ch15/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
pre = json.loads((SITE / "data" / "etf" / "prereg.json").read_text(encoding="utf-8"))
reg = pre["registry"]

print("== 1. Registry and status in the published file")
print("data as of", pre["asof"], "/ registered", reg["registered"], "/ evaluation period", reg["evaluation_months"], "months")
need = reg["evaluation_months"] * 21                      # same conversion as derive_etf.py:249
oos = pre["out_of_sample_days_so_far"]
print(f"out-of-sample days {oos} / needed {need} -> recomputed status: {'evaluation pending' if oos < need else 'due'}"
      f" (file says: {pre['status']})")
for s in reg["studies"]:
    print(f"  {s['id']} {s['asset']:<9} {s['rule']:<9} {s['metric']:<22} {s['params']}")
print("In-sample exploratory results sit under a separate key (exploratory_in_sample)")
for k, o in pre["exploratory_in_sample"].items():
    for tk, r in o.items():
        a, b = r["strategy"], r["buy_hold"]
        print(f"  {k:<10} {tk}: rule {a['cagr']:+.1%}/y dd {a['mdd']:.1%} Sharpe {a['sharpe0']:.2f}"
              f" | hold {b['cagr']:+.1%}/y dd {b['mdd']:.1%} Sharpe {b['sharpe0']:.2f}  ({r['from']}~{r['to']})")
keys = sorted({tk for o in pre["exploratory_in_sample"].values() for tk in o})
print("Keys of the exploratory results:", keys, "/ research.html:35 adds the hold row for key t40 ->", "present" if "t40" in keys else "absent")

print("\n== 2. Screen wording and registered parameters")
ko = json.loads((SITE / "i18n" / "en.json").read_text(encoding="utf-8"))
for key in ("res.h.H1", "res.h.H3"):
    nums = re.findall(r"(\d+)(%|-day)", ko[key])
    print(f"{key}: numbers in the wording {nums}")
print("registered: H1 target =", reg["studies"][0]["params"]["target"], "/ H3 vol_window =", reg["studies"][2]["params"]["vol_window"])

print("\n== 3. Registry file in the source (pipeline/registry_etf.json) and registry in the published file")
src_reg = json.loads((SITE / "pipeline" / "registry_etf.json").read_text(encoding="utf-8"))
print("source file:   ", src_reg["registered"], [s["asset"] for s in src_reg["studies"]])
print("published file:", reg["registered"], [s["asset"] for s in reg["studies"]])
print("same registry:", src_reg == reg)

print("\n== 4. Leak check 1, values: the regex of derive_etf.py:414 (made-up last price 241.93)")
px = 241.93
pat = rf"(?<![\d.])({re.escape(f'{px:.2f}')}|{round(px)}\.0+)(?![\d])"
print("regex:", pat)
for txt in ['{"cur_dd":-0.432}', '{"x":241.93}', '{"x":242.0}', '{"x":1241.93}', '{"x":241.935}', '{"x":242}']:
    print(f"{txt:<20} {'caught as leak' if re.search(pat, txt) else 'passes'}")

print("\n== 5. Leak check 2, names: forbidden keys of build.py:117 applied to the published data/etf/*.json")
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
print(f"{len(files)} files, {len(found)} forbidden keys", found[:5])
