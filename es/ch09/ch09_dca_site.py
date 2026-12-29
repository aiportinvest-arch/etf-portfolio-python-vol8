"""Capítulo 9: llevar a Python dcaVsLump (engine/engine.js) de la pantalla de compra escalonada (app/dca.html) y comparar
la inversión única y la escalonada en cada mes de inicio, con los rendimientos mensuales del sitio (data/etf/monthly.json).
Variable de entorno ETF_SITE = raíz del código del sitio."""
import json
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE no está definida. Sin el código del sitio, lea los archivos de salida en ch09/out/.")
    sys.exit(2)
M = json.loads((Path(os.environ["ETF_SITE"]) / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))


def quantile(a, q):                          # quantile de engine.js (interpolación lineal)
    s = sorted(a)
    p = (len(s) - 1) * q
    i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def dca_vs_lump(r, H):
    out = []
    for s in range(len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H                      # 1/H entra al inicio de cada mes; el dinero en espera gana 0
            lump *= 1 + r[s + k]
            dca *= 1 + r[s + k]
        out.append((s, lump, dca))
    return out


def start_of(r):                              # commonWindow([r])
    s = len(r)
    for t in range(len(r) - 1, -1, -1):
        if r[t] is None:
            break
        s = t
    return s


AMT = 12_000_000
for asset in ("TIGERUS500", "KODEX200", "KODEXGOLD", "KTB10"):
    raw = M["returns"][asset]
    s0 = start_of(raw)
    r = raw[s0:]
    print(f"\n{asset}: {M['months'][s0]}~{M['months'][-1]} ({len(r)} meses), total KRW {AMT:,}")
    print("  plazo  inicios  gana escalon.  única mediana  escal. mediana  única p10     escal. p10")
    for H in (6, 12, 24):
        w = dca_vs_lump(r, H)
        L, D = [x[1] for x in w], [x[2] for x in w]
        win = sum(d > l for _, l, d in w) / len(w)
        print(f"  {H:2d} m    {len(w):5d}   {win:8.0%}      {AMT * quantile(L, .5):12,.0f} {AMT * quantile(D, .5):12,.0f}"
              f" {AMT * quantile(L, .1):12,.0f} {AMT * quantile(D, .1):12,.0f}")

r = M["returns"]["TIGERUS500"]
r = r[start_of(r):]
w = dca_vs_lump(r, 12)
lose = [(M["months"][start_of(M["returns"]["TIGERUS500"]) + s], l, d) for s, l, d in w if d > l]
print("\nTIGERUS500, 12 meses: meses de inicio en que ganó la compra escalonada")
for m, l, d in lose:
    print(f"  {m}  única {l:.3f}x  escalonada {d:.3f}x")
gap = sorted((d - l) for _, l, d in w)
print(f"Escalonada - única (múltiplo): mín. {gap[0]:+.3f}, mediana {quantile(gap, .5):+.3f}, máx. {gap[-1]:+.3f}")
