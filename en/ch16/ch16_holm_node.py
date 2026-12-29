"""Chapter 16: run the Holm correction of the site engine (engine/engine2.js) with node, match it in Python,
and apply the same idea to the family the research screen corrects (weekday and month tests) and to the
size of the book's test ledger (N = 239).
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set (site source root). Without it, read the output files in ch16/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
ENGINE2 = (SITE / "engine" / "engine2.js").resolve().as_uri()


def holm_node(ps):
    js = (f"import {{ holm }} from '{ENGINE2}';"
          f"console.log(JSON.stringify(holm({json.dumps(ps)})));")
    out = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def holm_py(ps):
    """engine2.js lines 184-188: from the smallest p, multiply by (m - r) and keep a running maximum."""
    idx = sorted((p, i) for i, p in enumerate(ps) if p is not None)
    m, out, run = len(idx), [None] * len(ps), 0.0
    for r, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p))
        out[i] = run
    return out


print("== 1. Seven synthetic p-values (one missing)")
ps = [0.004, 0.011, 0.020, 0.030, 0.045, 0.200, None]
a, b = holm_node(ps), holm_py(ps)
print(f"{'raw p':>8}{'node':>8}{'python':>8}  below 5%?")
for p, x, y in zip(ps, a, b):
    if p is None:
        print(f"{'none':>8}{'null':>8}{'None':>8}")
        continue
    print(f"{p:>8.3f}{x:>8.3f}{y:>8.3f}  {'yes' if x < 0.05 else 'no'}")
print("node and python agree:", all((x is None and y is None) or abs(x - y) < 1e-15 for x, y in zip(a, b)))

print("\n== 2. Research screen family: weekday + month tests (data/etf/seasonality.json)")
S = json.loads((SITE / "data" / "etf" / "seasonality.json").read_text(encoding="utf-8"))
print("Method written by the batch in the public file:", S["method"].split(";")[1].strip())
for k, v in S["assets"].items():
    allp = [x["p"] for x in v["dow"].values()] + [x["p"] for x in v["month"].values()]
    adj = holm_node(allp)
    live = [(d, p, q) for d, p, q in zip(list(v["dow"]) + [f"m{m}" for m in v["month"]], allp, adj) if p is not None]
    print(f"{k}: {len(live)} tests with a value, smallest p {min(p for _, p, _ in live):.3f}, "
          f"smallest corrected p {min(q for _, _, q in live):.3f}, below 5%: {sum(q < 0.05 for _, _, q in live)}")

print("\n== 3. N tests with no real effect, judged at 5%")
for n in (5, 12, 239):
    print(f"N = {n:>3}: chance 'passes' on average {0.05 * n:>5.2f}, probability of at least one {1 - 0.95 ** n:.4f}, "
          f"Bonferroni threshold {0.05 / n:.6f}")
k_star = next(k for k in range(240) if sum(math.comb(239, j) * 0.05 ** j * 0.95 ** (239 - j) for j in range(k + 1)) >= 0.95)
print(f"At N = 239, P(chance passes <= k) first exceeds 95% at k = {k_star}")
