"""Capítulo 1, práctica 1: episodios de caída y el espejismo de fin de mes (datos sintéticos, solo biblioteca estándar).
Los precios son una trayectoria inventada con semilla fija. No son el rendimiento de ningún ETF real."""
import math
import random


def make_path(seed=3, years=7, crash_at=1010, crash_len=23):
    """252 días de negociación por año. Un desplome de crash_len días desde el día crash_at y luego un rebote de 30 días."""
    rnd = random.Random(seed)
    c, x = [], 100.0
    for i in range(252 * years):
        mu, sd = 0.0004, 0.007
        if crash_at <= i < crash_at + crash_len:
            mu, sd = -0.30 / crash_len, 0.02
        elif crash_at + crash_len <= i < crash_at + crash_len + 30:
            mu = 0.009
        x *= math.exp(rnd.gauss(mu, sd))
        c.append(x)
    return c


def drawdown(c):
    peak, dd = c[0], []
    for v in c:
        peak = max(peak, v)
        dd.append(v / peak - 1)
    return dd


def episodes(close, k=5):
    """episodes de derive_etf.py llevado a listas (días = filas = días de negociación)."""
    dd, eps, i, n = drawdown(close), [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s = i - 1
            j = i
            while j < n and dd[j] < 0:
                j += 1
            t = min(range(i, j), key=lambda m: dd[m])
            eps.append({"depth": dd[t], "to_trough_days": t - s,
                        "recovery_days": (j - t) if j < n else None,
                        "days_under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    eps.sort(key=lambda e: e["depth"])
    return eps[:k]


def month_end(c, phase, step=21):
    """Conservar un punto cada 21 días de negociación desde el día phase (sustituto del valor de fin de mes)."""
    return c[phase::step]


def gaps(c):
    """Mover el punto de fin de mes por todas las posiciones (phase 0-20): caída de fin de mes menos caída diaria (puntos)."""
    d = min(drawdown(c))
    g = [(min(drawdown(month_end(c, ph))) - d) * 100 for ph in range(21)]
    return d, min(g), sum(g) / len(g), max(g)


def fmt(x):
    return "aún no" if x is None else str(x)


path = make_path()
d, lo, avg, hi = gaps(path)
print(f"Caída máxima diaria {d:.1%}")
print(f"21 posiciones de fin de mes: fin de mes es menos hondo por mín. {lo:.1f} pt, media {avg:.1f} pt, máx. {hi:.1f} pt")
print("núm.  prof. al piso  recuper.  bajo pico")
for r, e in enumerate(episodes(path), 1):
    print(f"{r:>3} {e['depth']:7.1%} {e['to_trough_days']:7d} {fmt(e['recovery_days']):>8} {e['days_under']:5d}")

print("\nSegún la duración del desplome (misma semilla), cuánto menos hondo es fin de mes: mín./media/máx. puntos")
for L in (5, 23, 60, 120):
    d, lo, avg, hi = gaps(make_path(crash_len=L))
    print(f"desplome {L:>3} días: diaria {d:6.1%}  {lo:4.1f} / {avg:4.1f} / {hi:4.1f}")

print("\nGanancia necesaria para recuperar una caída")
for x in (-0.10, -0.20, -0.25, -0.36, -0.47, -0.50):
    print(f"{x:5.0%} -> +{1 / (1 + x) - 1:.1%}")
