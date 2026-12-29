"""Ch 23: port the table of the spread-buying screen (dcaVsLump in engine/engine.js) to Python, run it on the
site's monthly data,
and feed the same data to the engine itself through node to see that the two agree.
Input: ETF_SITE/data/etf/monthly.json, ETF_SITE/engine/engine.js"""
import json, os, shutil, subprocess, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the output files in ch23/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))
AMT = 12_000_000  # KRW 12 million


def quantile(a, q):  # linear interpolation, same as quantile in engine.js
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def dca_vs_lump(r, H):
    out = []
    for s in range(0, len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H; lump *= 1 + r[s + k]; dca *= 1 + r[s + k]
        out.append((s, lump, dca))
    L, D = [o[1] for o in out], [o[2] for o in out]
    return dict(n=len(out), win=sum(d > l for _, l, d in out) / len(out), lm=quantile(L, .5), dm=quantile(D, .5),
                l10=quantile(L, .1), d10=quantile(D, .1), lmin=min(L), dmin=min(D), out=out)


def window(asset):
    r = M["returns"][asset]; s0 = len(r)
    for t in range(len(r) - 1, -1, -1):  # commonWindow: the unbroken run of values counted from the end
        if r[t] is None: break
        s0 = t
    return r[s0:], M["months"][s0:]


won = lambda x: f"{AMT * x:,.0f}"
for asset, H in (("TIGERUS500", 12), ("TIGERUS500", 36), ("KODEX200", 12)):
    r, months = window(asset)
    d = dca_vs_lump(r, H)
    print(f"[{asset}, {H} months] data {months[0]} to {months[-1]}: spread ahead in {d['win']:.0%} of {d['n']} start months")
    print(f"  KRW median: lump {won(d['lm'])}, spread {won(d['dm'])} | 10th pct: lump {won(d['l10'])}, spread {won(d['d10'])}"
          f" | worst: lump {won(d['lmin'])}, spread {won(d['dmin'])}")
    if asset == "TIGERUS500" and H == 12:
        wins = [months[s] for s, l, dd in d["out"] if dd > l]
        print("  Start months where spreading was ahead: " + ", ".join(wins))

node = shutil.which("node")
if node:
    r, _ = window("TIGERUS500")
    js = ("import { dcaVsLump } from '" + (SITE / "engine" / "engine.js").as_uri() + "';"
          "let s='';process.stdin.on('data',c=>s+=c).on('end',()=>{const r=JSON.parse(s);"
          "const d=dcaVsLump(r,12);console.log(JSON.stringify([d.windows.length,d.dcaWinShare,d.lumpMedian,d.dcaMedian,d.lumpP10,d.dcaP10]));});")
    res = subprocess.run([node, "--input-type=module", "-e", js], input=json.dumps(r), capture_output=True, text=True, check=True)
    n_js, win_js, *q_js = json.loads(res.stdout)
    d = dca_vs_lump(r, 12)
    gap = max(abs(a - b) for a, b in zip(q_js, [d["lm"], d["dm"], d["l10"], d["d10"]]))
    print(f"\nnode check (TIGERUS500, 12 months): {n_js} start months, spread win share {win_js:.4f} / Python {d['win']:.4f}, "
          f"largest quantile gap {gap:.2e}")
else:
    print("\nnode not found: the engine check is skipped.")
