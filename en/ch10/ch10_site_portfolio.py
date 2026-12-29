"""Chapter 10: redo the cross-asset portfolio screen in Python and compare with the site engine (node).

Reads (under the site source root): data/etf/risk.json, data/etf/corr.json, engine/engine.js
Put the site source root in the environment variable ETF_SITE.
"""
import json, os, subprocess, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the saved output in ch10/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
risk = json.loads((SITE / "data/etf/risk.json").read_text(encoding="utf-8"))
C = json.loads((SITE / "data/etf/corr.json").read_text(encoding="utf-8"))
pool = C.get("assets_all") or C["assets"]
M365, M90 = C.get("m365_all") or C["m365"], C.get("m90_all") or C["m90"]

PRESET_A = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20),
            ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)]
OFF_A = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 10),
         ("KTB10", 12), ("GOLDKRX", 8), ("CD91", 20)]


def screen(picks):
    """Same order as portfolio.html lines 37-50: vol/correlation -> covariance -> vol, risk share, stress."""
    names = [a for a, _ in picks]
    w = [x / 100 for _, x in picks]
    vols = [risk["assets"][a].get("vol365") or risk["assets"][a]["vol90"] for a in names]
    ix = [pool.index(a) for a in names]
    corr = [[1.0 if i == j else (M365[ix[i]][ix[j]] if M365[ix[i]][ix[j]] is not None
                                  else M90[ix[i]][ix[j]]) for j in range(len(w))] for i in range(len(w))]
    cov = [[vols[i] * vols[j] * corr[i][j] for j in range(len(w))] for i in range(len(w))]
    s = [sum(w[j] * cov[i][j] for j in range(len(w))) for i in range(len(w))]
    var = sum(w[i] * s[i] for i in range(len(w)))
    rc = [w[i] * s[i] / var for i in range(len(w))]
    stress = sum(wi * (risk["assets"][a].get("worst_week") or 0) for a, wi in zip(names, w))
    return {"names": names, "w": w, "vols": vols, "corr": corr, "cov": cov,
            "vol": var ** 0.5, "rc": rc, "stress": stress}


print("Data as of:", risk.get("asof"))
for title, picks in [("Preset A (satellite on)", PRESET_A), ("Off month (satellite 20 -> CD91)", OFF_A)]:
    r = screen(picks)
    print(f"\n== {title}")
    print(f"{'name':<11}{'wgt':>5}{'1y vol':>10}{'risk sh.':>9}{'worst wk':>9}")
    for a, wi, v, c in zip(r["names"], r["w"], r["vols"], r["rc"]):
        print(f"{a:<11}{wi:>5.0%}{v:>10.1%}{c:>9.0%}{risk['assets'][a].get('worst_week') or 0:>9.1%}")
    print(f"portfolio volatility {r['vol']:.1%}, stress {r['stress']:.2%}"
          f" (on KRW 100 million: {r['stress'] * 100_000_000:,.0f} KRW)")
    sat = sum(c for a, c in zip(r["names"], r["rc"]) if a in ("K200TR", "TIGERSEMI"))
    print(f"K200TR + TIGERSEMI: weight {sum(w for a, w in zip(r['names'], r['w']) if a in ('K200TR', 'TIGERSEMI')):.0%},"
          f" risk share {sat:.0%}")

# Feed the same inputs to the site engine (engine/engine.js)
r = screen(PRESET_A)
js = ("const E = await import(process.argv[1]); const d = JSON.parse(process.argv[2]);"
      "const cov = E.covFrom(d.vols, d.corr);"
      "console.log(JSON.stringify({vol: E.portVol(d.w, cov), rc: E.riskContrib(d.w, cov)}));")
arg = json.dumps({"vols": r["vols"], "corr": r["corr"], "w": r["w"]})
try:
    res = subprocess.run(["node", "--input-type=module", "-e", js, (SITE / "engine/engine.js").as_uri(), arg],
                         capture_output=True, text=True, check=True)
    e = json.loads(res.stdout)
    diff = max([abs(e["vol"] - r["vol"])] + [abs(x - y) for x, y in zip(e["rc"], r["rc"])])
    print(f"\n== vs node engine: volatility {e['vol']:.4%}, largest difference {diff:.1e}")
except (OSError, subprocess.CalledProcessError) as ex:
    print("\nnode failed:", ex)
