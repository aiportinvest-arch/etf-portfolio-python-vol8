"""Chapter 2, hands-on 2: read the site's universe table and liquidity/tracking files against the code's rules.
Reads pipeline/etf_universe_kr.json, data/etf/meta.json, liquidity.json, tracking.json"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (site source root) is not set. Without the source, read the saved output in ch02/out/.")
    sys.exit(2)
S = Path(os.environ["ETF_SITE"])
rd = lambda p: json.loads((S / p).read_text(encoding="utf-8-sig"))
uni, meta = rd("pipeline/etf_universe_kr.json"), rd("data/etf/meta.json")
liq, trk = rd("data/etf/liquidity.json"), rd("data/etf/tracking.json")

syms = uni["symbols"]
print(f"Universe {len(syms)} ETFs, reference {uni['ref']}, 1 year = {uni['ann']} trading days, windows {uni['wins']}, minimum rows {uni['min_rows']}")
print("same_session true:", sum(s.get("same_session", False) for s in syms), "/ false:", sum(not s.get("same_session", False) for s in syms))
print("Short history flag (meta.short_history):", meta.get("short_history"))

# Tier counts and thresholds (won amounts: x / 1300 in derive_etf.py)
A = liq["assets"]
print(f"\nLiquidity as of {liq['asof']}, {liq['n_assets']} assets, tier counts:", dict(sorted(Counter(v["tier"] for v in A.values()).items())))
for t, usd in (("A", 1e9), ("B", 1e8), ("C", 1e7)):
    print(f"  Tier {t} threshold: 30-day median traded value USD {usd:,.0f} = KRW {usd * 1300 / 1e8:,.0f} x 100 million or more")

# If percentile = 'number of smaller values / (total - 1)', it matches the rank exactly when there are no ties
N = liq["n_assets"]
bad = [k for k, v in A.items() if abs(v["qv_pct"] - round(100 * (N - v["qv_rank"]) / (N - 1), 1)) > 0.05]
print(f"\nAssets whose percentile and rank do not match: {bad if bad else 'none'}")
top = sorted(A.items(), key=lambda kv: kv[1]["qv_rank"])[:5]
print("Top 5 by traded-value rank:", [(k, v["tier"], v["qv_pct"]) for k, v in top])
hi = sorted(A.items(), key=lambda kv: -(kv[1]["amihud_pct"] or -1))[:5]
print("Top 5 price-impact percentile (higher = price moves more per amount traded):", [(k, v["amihud_pct"]) for k, v in hi])
print("Trade count and buy-ratio fields all empty:", all(v["trades_med30"] is None and v["taker_buy30"] is None for v in A.values()))

# Tracking file: tracking error if same_session, otherwise premium only plus a reason
T = trk["assets"]
print(f"\nTracking file {len(T)} assets, by reason:", dict(Counter(v.get("reason", "tracking error computed") for v in T.values())))
for k in ("KODEX200", "KTB3", "TIGERUS500", "KODEXGOLD"):
    v = T[k]
    te = v.get("tracking", {}).get("252", {})
    lag = v.get("tracking_lag", {}).get("252", {}) if isinstance(v.get("tracking_lag"), dict) else {}
    print(f"  {k:<11} same session {v['same_session']!s:<5} premium mean {v['prem']['mean']:+.2f}% mean abs {v['prem']['mean_abs']:.2f}%"
          f"  tracking error(252) {te.get('te', '-')}  lag-adjusted {lag.get('te', '-')}")
