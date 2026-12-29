"""Chapter 2, hands-on 3: test the loader's OHLC check, traded-value fill and tier formula on made-up data.
Every number is invented (standard library only)."""
import statistics


def to_frame(rows):
    """Only the to_frame rules of etf_loader_kr.py: OHLC exists if open, high, low are all positive on over 90% of days.
    A missing or non-positive traded value (qv) is filled with close x volume."""
    ok = sum(1 for r in rows if r["o"] > 0 and r["h"] > 0 and r["l"] > 0) / len(rows)
    has_ohlc = ok > 0.9
    out = []
    for r in rows:
        o, h, l = ((r[k] if r[k] > 0 else r["c"]) for k in "ohl") if has_ohlc else (None, None, None)
        qv = r["qv"] if r["qv"] and r["qv"] > 0 else r["c"] * r["v"]
        out.append({"c": r["c"], "o": o, "h": h, "l": l, "qv": qv})
    return has_ohlc, ok, out


def tier(m30, ccy="KRW"):
    """Tier formula of derive_etf.py: won / 1300, compared with dollar thresholds (1bn, 100m, 10m)."""
    x = m30 / 1300.0 if ccy == "KRW" else m30
    return "A" if x >= 1e9 else "B" if x >= 1e8 else "C" if x >= 1e7 else "D"


def pctrank(vals, v):
    """Number of values smaller than mine / (total - 1) x 100."""
    return round(100.0 * sum(1 for x in vals if x < v) / max(1, len(vals) - 1), 1)


# 1) A made-up ETF with many missing opens: only 4 of 6 days have complete OHLC (67%)
rows = [
    {"o": 100, "h": 101, "l": 99, "c": 100.5, "v": 1000, "qv": 100500},
    {"o": 0, "h": 0, "l": 0, "c": 100.7, "v": 0, "qv": 0},
    {"o": 101, "h": 102, "l": 100, "c": 100.7, "v": 800, "qv": None},
    {"o": 0, "h": 101, "l": 100, "c": 100.2, "v": 900, "qv": 90000},
    {"o": 100, "h": 101, "l": 99, "c": 100.9, "v": 700, "qv": 70600},
    {"o": 101, "h": 102, "l": 100, "c": 101.3, "v": 650, "qv": 65800},
]
has, ok, fr = to_frame(rows)
print(f"Share of days with complete OHLC {ok:.0%} -> has_ohlc = {has}")
print("Filled traded value:", [round(r["qv"], 1) for r in fr])
for extra in (40, 60):
    has2, ok2, _ = to_frame(rows * 3 + [rows[0]] * extra)
    print(f"Add {extra} complete days: share {ok2:.1%} -> has_ohlc = {has2}")

# 2) Tier by the median traded value of 30 days (5 made-up ETFs, won)
rnd_days = lambda base: [base * (0.7 + 0.02 * i) for i in range(30)]
etfs = {"Large index (made up)": 16000e8, "US index (made up)": 2000e8, "Sector (made up)": 400e8,
        "Bond (made up)": 90e8, "Small theme (made up)": 6e8}
m30 = {k: statistics.median(rnd_days(v)) for k, v in etfs.items()}
vals = list(m30.values())
print("\nMade-up ETF              median KRW 100m  USD (million)  tier  percentile")
for k, v in m30.items():
    print(f"{k:<22} {v / 1e8:14,.0f} {v / 1300 / 1e6:15,.1f}    {tier(v)}   {pctrank(vals, v):5.1f}")

# 3) Same amounts against won thresholds directly (A: KRW 100 billion or more, B: 10 billion, C: 1 billion)?
won = lambda x: "A" if x >= 1000e8 else "B" if x >= 100e8 else "C" if x >= 10e8 else "D"
print("\nTiers under won thresholds:", {k: won(v) for k, v in m30.items()})
print("Percentile with ties:", [pctrank([1, 2, 2, 3], x) for x in (1, 2, 2, 3)])
