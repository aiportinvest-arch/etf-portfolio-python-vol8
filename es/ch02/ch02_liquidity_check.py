"""Capítulo 2, práctica 2: leer la tabla del universo del sitio y los archivos de liquidez y seguimiento contra las reglas del código.
Lee pipeline/etf_universe_kr.json, data/etf/meta.json, liquidity.json, tracking.json"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (raíz del código del sitio) no está definida. Sin el código, lea la salida guardada en ch02/out/.")
    sys.exit(2)
S = Path(os.environ["ETF_SITE"])
rd = lambda p: json.loads((S / p).read_text(encoding="utf-8-sig"))
uni, meta = rd("pipeline/etf_universe_kr.json"), rd("data/etf/meta.json")
liq, trk = rd("data/etf/liquidity.json"), rd("data/etf/tracking.json")

syms = uni["symbols"]
print(f"Universo {len(syms)} ETF, referencia {uni['ref']}, 1 año = {uni['ann']} días de negociación, ventanas {uni['wins']}, mínimo de filas {uni['min_rows']}")
print("same_session verdadero:", sum(s.get("same_session", False) for s in syms), "/ falso:", sum(not s.get("same_session", False) for s in syms))
print("Marca de historial corto (meta.short_history):", meta.get("short_history"))

# Conteo y umbrales por nivel (montos en wones: x / 1300 en derive_etf.py)
A = liq["assets"]
print(f"\nLiquidez al {liq['asof']}, {liq['n_assets']} activos, conteo por nivel:", dict(sorted(Counter(v["tier"] for v in A.values()).items())))
for t, usd in (("A", 1e9), ("B", 1e8), ("C", 1e7)):
    print(f"  Umbral del nivel {t}: mediana de 30 días del monto negociado USD {usd:,.0f} = KRW {usd * 1300 / 1e8:,.0f} x 100 millones o más")

# Si percentil = 'cantidad de valores menores / (total - 1)', coincide exactamente con el lugar cuando no hay empates
N = liq["n_assets"]
bad = [k for k, v in A.items() if abs(v["qv_pct"] - round(100 * (N - v["qv_rank"]) / (N - 1), 1)) > 0.05]
print(f"\nActivos cuyo percentil y lugar no coinciden: {bad if bad else 'ninguno'}")
top = sorted(A.items(), key=lambda kv: kv[1]["qv_rank"])[:5]
print("5 primeros por monto negociado:", [(k, v["tier"], v["qv_pct"]) for k, v in top])
hi = sorted(A.items(), key=lambda kv: -(kv[1]["amihud_pct"] or -1))[:5]
print("5 mayores percentiles de impacto en precio (más alto = el precio se mueve más por monto negociado):", [(k, v["amihud_pct"]) for k, v in hi])
print("Campos de número de operaciones y proporción compradora, todos vacíos:", all(v["trades_med30"] is None and v["taker_buy30"] is None for v in A.values()))

# Archivo de seguimiento: error de seguimiento si same_session; si no, solo la prima y el motivo
T = trk["assets"]
print(f"\nArchivo de seguimiento, {len(T)} activos, por motivo:", dict(Counter(v.get("reason", "error de seguimiento calculado") for v in T.values())))
for k in ("KODEX200", "KTB3", "TIGERUS500", "KODEXGOLD"):
    v = T[k]
    te = v.get("tracking", {}).get("252", {})
    lag = v.get("tracking_lag", {}).get("252", {}) if isinstance(v.get("tracking_lag"), dict) else {}
    print(f"  {k:<11} misma sesión {v['same_session']!s:<5} prima media {v['prem']['mean']:+.2f}% abs. media {v['prem']['mean_abs']:.2f}%"
          f"  error de seguim.(252) {te.get('te', '-')}  ajustado por rezago {lag.get('te', '-')}")
