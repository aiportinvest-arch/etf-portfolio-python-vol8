"""Capítulo 2, práctica 3: probar con datos inventados la revisión OHLC del cargador, el relleno del monto negociado y la fórmula de niveles.
Todos los números son inventados (solo biblioteca estándar)."""
import statistics


def to_frame(rows):
    """Solo las reglas de to_frame de etf_loader_kr.py: hay OHLC si apertura, máximo y mínimo son positivos en más del 90% de los días.
    Un monto negociado (qv) ausente o no positivo se rellena con cierre x volumen."""
    ok = sum(1 for r in rows if r["o"] > 0 and r["h"] > 0 and r["l"] > 0) / len(rows)
    has_ohlc = ok > 0.9
    out = []
    for r in rows:
        o, h, l = ((r[k] if r[k] > 0 else r["c"]) for k in "ohl") if has_ohlc else (None, None, None)
        qv = r["qv"] if r["qv"] and r["qv"] > 0 else r["c"] * r["v"]
        out.append({"c": r["c"], "o": o, "h": h, "l": l, "qv": qv})
    return has_ohlc, ok, out


def tier(m30, ccy="KRW"):
    """Fórmula de niveles de derive_etf.py: wones / 1300, comparado con umbrales en dólares (1,000 millones, 100 millones, 10 millones)."""
    x = m30 / 1300.0 if ccy == "KRW" else m30
    return "A" if x >= 1e9 else "B" if x >= 1e8 else "C" if x >= 1e7 else "D"


def pctrank(vals, v):
    """Cantidad de valores menores que el propio / (total - 1) x 100."""
    return round(100.0 * sum(1 for x in vals if x < v) / max(1, len(vals) - 1), 1)


# 1) Un ETF inventado con muchas aperturas faltantes: solo 4 de 6 días tienen OHLC completo (67%)
rows = [
    {"o": 100, "h": 101, "l": 99, "c": 100.5, "v": 1000, "qv": 100500},
    {"o": 0, "h": 0, "l": 0, "c": 100.7, "v": 0, "qv": 0},
    {"o": 101, "h": 102, "l": 100, "c": 100.7, "v": 800, "qv": None},
    {"o": 0, "h": 101, "l": 100, "c": 100.2, "v": 900, "qv": 90000},
    {"o": 100, "h": 101, "l": 99, "c": 100.9, "v": 700, "qv": 70600},
    {"o": 101, "h": 102, "l": 100, "c": 101.3, "v": 650, "qv": 65800},
]
has, ok, fr = to_frame(rows)
print(f"Proporción de días con OHLC completo {ok:.0%} -> has_ohlc = {has}")
print("Monto negociado rellenado:", [round(r["qv"], 1) for r in fr])
for extra in (40, 60):
    has2, ok2, _ = to_frame(rows * 3 + [rows[0]] * extra)
    print(f"Sumar {extra} días completos: proporción {ok2:.1%} -> has_ohlc = {has2}")

# 2) Nivel según la mediana del monto negociado de 30 días (5 ETF inventados, wones)
rnd_days = lambda base: [base * (0.7 + 0.02 * i) for i in range(30)]
etfs = {"Índice grande (inventado)": 16000e8, "Índice EE. UU. (inventado)": 2000e8, "Sector (inventado)": 400e8,
        "Bonos (inventado)": 90e8, "Tema pequeño (inventado)": 6e8}
m30 = {k: statistics.median(rnd_days(v)) for k, v in etfs.items()}
vals = list(m30.values())
print("\nETF inventado            mediana KRW 100m  USD (millón) nivel  percentil")
for k, v in m30.items():
    print(f"{k:<22} {v / 1e8:14,.0f} {v / 1300 / 1e6:15,.1f}    {tier(v)}   {pctrank(vals, v):5.1f}")

# 3) ¿Los mismos montos contra umbrales en wones (A: KRW 100,000 millones o más, B: 10,000 millones, C: 1,000 millones)?
won = lambda x: "A" if x >= 1000e8 else "B" if x >= 100e8 else "C" if x >= 10e8 else "D"
print("\nNiveles con umbrales en wones:", {k: won(v) for k, v in m30.items()})
print("Percentil con empates:", [pctrank([1, 2, 2, 3], x) for x in (1, 2, 2, 3)])
