"""Cap. 22: recalcula en Python la etiqueta, la volatilidad, los aportes al riesgo y la cifra de estrés
de la pantalla de portafolio (app/portfolio.html).
Entrada: ETF_SITE/data/etf/risk.json (vol365, vol90, worst_week por ETF), corr.json (m365_all, m90_all)
Las mezclas se copian de PRESETS_KR y la lista de activos seguros de SAFE_KR en app/preset.js."""
import json, os, sys
from pathlib import Path
import numpy as np

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea las salidas en ch22/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda n: json.loads((SITE / "data" / "etf" / n).read_text(encoding="utf-8"))
risk, C = load("risk.json"), load("corr.json")
pool, M365, M90 = C["assets_all"], C["m365_all"], C["m90_all"]
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
PRESETS = {
    "D (D-2)": [("TIGERUS500", 30), ("MSCIDM", 15), ("KODEXNQ100", 15), ("GOLDKRX", 10), ("MIX5050", 25), ("CD91", 5)],
    "D-1 (editada a mano)": [("TIGERUS500", 30), ("MSCIDM", 15), ("KODEXNQ100", 15), ("GOLDKRX", 10), ("KTB10", 20), ("CD91", 10)],
    "A": [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20), ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)],
}


def corr(a, b):
    if a == b:
        return 1.0
    i, j = pool.index(a), pool.index(b)
    return M365[i][j] if M365[i][j] is not None else M90[i][j]


def screen(picks, amount=100_000_000):
    names = [a for a, _ in picks]
    w = np.array([x / 100 for _, x in picks])
    vols = np.array([risk["assets"][a].get("vol365") or risk["assets"][a]["vol90"] for a in names])
    R = np.array([[corr(a, b) for b in names] for a in names])
    cov = np.outer(vols, vols) * R
    var = w @ cov @ w
    rc = w * (cov @ w) / var
    risky = 1 - sum(wi for a, wi in zip(names, w) if a in SAFE_KR) / w.sum()
    stress = sum(wi * (risk["assets"][a].get("worst_week") or 0) for a, wi in zip(names, w))
    return names, w, vols, rc, np.sqrt(var), risky, stress * amount


print(f"Datos al: riesgo {risk['asof']}, corr {C['asof']}")
for label, picks in PRESETS.items():
    names, w, vols, rc, v, risky, st = screen(picks)
    flag = f"supera el tope de 70% en {risky - 0.70:.0%}" if risky > 0.70 + 1e-9 else "dentro del tope"
    print(f"\n[{label}] etiqueta: riesgo {risky:.0%} ({flag}), volatilidad {v:.1%}, estrés sobre KRW 100 M: KRW {st / 1e6:,.2f} M")
    for a, wi, vi, r in zip(names, w, vols, rc):
        print(f"  {a:11s} peso {wi:4.0%}  vol365 {vi:5.1%}  parte del riesgo {r:5.1%}")
    eq = sum(r for a, r in zip(names, rc) if a in ("TIGERUS500", "MSCIDM", "KODEXNQ100", "K200TR", "TIGERSEMI"))
    print(f"  casillas de acciones, parte total del riesgo {eq:.1%}")

print("\nvol365 y correlaciones principales del ETF mixto y el bono a 10 años (m365; si falta, m90):")
for a in ("MIX5050", "KTB10"):
    print(f"  {a:8s} vol365 {risk['assets'][a]['vol365']:.1%}, corr TIGERUS500 {corr(a, 'TIGERUS500'):+.2f},"
          f" KODEXNQ100 {corr(a, 'KODEXNQ100'):+.2f}, K200TR {corr(a, 'K200TR'):+.2f}")
