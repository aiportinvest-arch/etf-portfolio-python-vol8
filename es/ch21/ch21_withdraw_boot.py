"""Capítulo 21: repite el remuestreo de retiros a 30 años de la receta C (CREV) y de la fija 50% acciones (C50) y compara con lo guardado.
Entrada: ETF_BOOK/work/withdraw_v2_inputs.parquet (rendimientos mensuales: parte de crecimiento G, reserva K, inflación INFL)
Se contrasta con: ETF_BOOK/results/v2/boot_v2_out.csv"""
import os, sys
from pathlib import Path
import numpy as np
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK no está definida. Sin la carpeta de pruebas, lea la salida guardada en ch21/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
inp = pd.read_parquet(BOOK / "work" / "withdraw_v2_inputs.parquet")
main = inp.loc["2007-01":"2026-10", ["G_C50", "K_C50", "G_CREV", "K_CREV", "INFL"]].dropna()
P, T, SEED = 5000, 360, 20261114
rng = np.random.default_rng(SEED)


def paths(n):
    """Bloques estacionarios: cada mes salta a un inicio nuevo con probabilidad 1/6; si no, sigue (bloque medio 6 meses)."""
    ix = np.empty((P, T), int)
    i = rng.integers(n, size=P)
    for k in range(T):
        ix[:, k] = i
        jump = rng.random(P) < 1 / 6
        i = np.where(jump, rng.integers(n, size=P), (i + 1) % n)
    return ix


def withdraw(G, K, INF, rate, rule, bucket0):
    """Inicio 100. W = real fijo, GR = salvaguarda (paso de 10% fuera de ±20%), BKG = salvaguarda con reserva."""
    cp = np.cumprod(1 + INF, axis=1)
    sp = np.full(P, rate * 100)
    bucket = np.full(P, 100 * bucket0 if bucket0 else 2 * rate * 100) if rule == "BKG" else np.zeros(P)
    grow = 100 - bucket
    frozen = np.zeros(P, bool); peak = grow.copy(); ruin = np.full(P, -1); minw = np.full(P, 100.0)
    for t in range(T):
        if t % 12 == 0 and t > 0:
            y_inf = cp[:, t - 1] / (cp[:, t - 13] if t >= 13 else 1.0)
            yr = np.prod(1 + G[:, t - 12:t], axis=1) - 1
            if rule == "W":
                sp = sp * y_inf
            elif rule == "GR":
                sp = sp * y_inf; now = sp / np.maximum(grow + bucket, 1e-9)
                sp = np.where(now > rate * 1.2, sp * 0.9, np.where(now < rate * 0.8, sp * 1.1, sp))
            else:
                sp = np.where(frozen, sp, sp * y_inf); frozen[:] = False
                need = np.clip(2 * sp - bucket, 0, None)
                mv = np.where(yr > 0.08, np.minimum(need, np.maximum(grow, 0)), 0); grow -= mv; bucket += mv
        grow = grow * (1 + G[:, t]); bucket = bucket * (1 + K[:, t]); peak = np.maximum(peak, grow)
        m = sp / 12
        if rule == "BKG":
            tr12 = np.prod(1 + G[:, max(0, t - 11):t + 1], axis=1) - 1
            bad = (grow / peak - 1 < -0.05) | (tr12 < 0); frozen |= bad
            use_b = np.where(bad, np.minimum(bucket, m), 0); bucket -= use_b; grow -= (m - use_b)
        else:
            grow -= m
        tot = grow + bucket; ruin[(tot <= 0) & (ruin < 0)] = t
        minw = np.minimum(minw, tot / cp[:, t])
    return ruin, minw, (grow + bucket) / cp[:, -1]


ix = paths(len(main))
print(f"Muestra {main.index[0]}~{main.index[-1]}, {len(main)} meses; {P} trayectorias x {T} meses; semilla {SEED}")
saved = pd.read_csv(BOOK / "results" / "v2" / "boot_v2_out.csv").query("set == 'main'")
rows = []
for alloc, bk0 in (("CREV", 0.15), ("C50", None)):
    G = main["G_" + alloc].values[ix]; K = main["K_" + alloc].values[ix]; I = main["INFL"].values[ix]
    for rate in (0.04, 0.05):
        for rule in ("W", "GR", "BKG"):
            ru, mw, ew = withdraw(G, K, I, rate, rule, bk0)
            s = saved[(saved.alloc == alloc) & (np.isclose(saved.rate, rate)) & (saved.rule == rule)].iloc[0]
            rows.append([alloc, f"{rate:.0%}", rule, (ru >= 0).mean() * 100, s.ruin30 * 100,
                         np.percentile(mw, 5), s.min_w_p05, np.median(ew), s.end_w_med, np.percentile(ew, 5), s.end_w_p05])
cols = ["mezcla", "tasa", "regla", "ruina%", "guard", "minp5", "guard", "finmed", "guard", "finp5", "guard"]
df = pd.DataFrame(rows, columns=cols)
print(df.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
gap = np.abs(df.iloc[:, [3, 5, 7, 9]].values - df.iloc[:, [4, 6, 8, 10]].values).max()
print(f"Mayor brecha entre la repetición y lo guardado: {gap:.6f}")
