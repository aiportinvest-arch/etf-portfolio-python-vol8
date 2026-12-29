"""Cap. 23: pasa a Python la tabla de la pantalla de compra escalonada (dcaVsLump en engine/engine.js), la corre con
los datos mensuales del sitio
y entrega los mismos datos al motor con node para ver que ambos coinciden.
Entrada: ETF_SITE/data/etf/monthly.json, ETF_SITE/engine/engine.js"""
import json, os, shutil, subprocess, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea las salidas en ch23/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))
AMT = 12_000_000  # KRW 12 millones


def quantile(a, q):  # interpolación lineal, igual que quantile en engine.js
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
    for t in range(len(r) - 1, -1, -1):  # commonWindow: el tramo sin huecos contado desde el final
        if r[t] is None: break
        s0 = t
    return r[s0:], M["months"][s0:]


won = lambda x: f"{AMT * x:,.0f}"
for asset, H in (("TIGERUS500", 12), ("TIGERUS500", 36), ("KODEX200", 12)):
    r, months = window(asset)
    d = dca_vs_lump(r, H)
    print(f"[{asset}, {H} meses] datos {months[0]} a {months[-1]}: escalonada arriba en {d['win']:.0%} de {d['n']} meses de inicio")
    print(f"  KRW mediana: de golpe {won(d['lm'])}, escal. {won(d['dm'])} | pct 10: de golpe {won(d['l10'])}, escal. {won(d['d10'])}"
          f" | peor: de golpe {won(d['lmin'])}, escal. {won(d['dmin'])}")
    if asset == "TIGERUS500" and H == 12:
        wins = [months[s] for s, l, dd in d["out"] if dd > l]
        print("  Meses de inicio en que ganó la escalonada: " + ", ".join(wins))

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
    print(f"\nControl con node (TIGERUS500, 12 meses): {n_js} inicios, proporción ganada {win_js:.4f} / Python {d['win']:.4f}, "
          f"mayor brecha de cuantiles {gap:.2e}")
else:
    print("\nno se encontró node: se omite el control con el motor.")
