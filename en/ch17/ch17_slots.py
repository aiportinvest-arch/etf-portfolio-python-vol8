"""Chapter 17: regroup the mixes of the test specs (spec_v2, spec_v5_ko) into seven slots.
Shows the weights actually held, by the engine rules, in months with the satellite on and off.
Usage: ETF_BOOK=<book test folder> python ch17_slots.py
"""
import json, os, sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set (book test folder). Without it, read the output files in ch17/out/.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
V2 = json.loads((BOOK / "spec" / "spec_v2.json").read_text(encoding="utf-8"))
V5 = json.loads((BOOK / "spec" / "spec_v5_ko.json").read_text(encoding="utf-8"))["candidates"]

SLOT = {"KR_EQ": "Stock", "US_EQ": "Stock", "WORLD_DEV": "Stock", "NQ": "Stock", "DIV": "Stock",
        "SAT_A": "Stock", "KTB10": "LongBd", "UST30H": "LongBd", "KTB3": "MidBd", "TIPS": "InfBd",
        "GOLD": "Gold", "CMDTY": "Cmdty", "CASH": "Cash", "REIT": "REIT", "MIX": "Mixed"}
COLS = ["Stock", "LongBd", "MidBd", "InfBd", "Gold", "Cmdty", "Cash", "REIT", "Mixed"]
SAFE = ("KTB3", "KTB10", "CASH", "MIX")


def core(code):
    if code in V5:
        return dict(V5[code]["weights"])
    for prof in V2["profiles"].values():
        if code in prof["cores"]:
            return {k: v for k, v in prof["cores"][code].items() if isinstance(v, float)}
    raise KeyError(code)


def held(code, sat_cap, on):
    """The satellite and cap rules of engine_v5.run, reduced to one month."""
    w = core(code)
    sat = w.pop("SAT", 0) + w.pop("SAT_NQ", 0)          # built-in Nasdaq satellite of B and D
    if sat:
        key = "NQ" if on else "CASH"
        w[key] = w.get(key, 0) + sat
        if code == "D2" and not on:
            w["KTB10"] = w.get("KTB10", 0) + w.pop("MIX", 0)
    if sat_cap:                                         # A's regime satellite (outside: shrinks the whole core)
        w = {a: x * (1 - sat_cap) for a, x in w.items()}
        key = "SAT_A" if on else "CASH"
        w[key] = w.get(key, 0) + sat_cap
    if code.startswith("D"):                            # DC/IRP 70% cap on risky assets
        risky = sum(x for a, x in w.items() if a not in SAFE)
        if risky > 0.70 + 1e-9:
            f = 0.70 / risky
            ex = sum(x * (1 - f) for a, x in w.items() if a not in SAFE)
            w = {a: (x if a in SAFE else x * f) for a, x in w.items()}
            w["KTB10"] = w.get("KTB10", 0) + ex
    out = dict.fromkeys(COLS, 0.0)
    for a, x in w.items():
        out[SLOT[a]] += x
    return out


RUNS = [("A plan", "AREV", 0.20), ("A variant", "AAW", 0.20), ("B plan", "BREV", 0),
        ("B variant", "BAW", 0), ("C plan", "CREV", 0), ("D-2 plan", "D2", 0),
        ("D variant", "DAW", 0), ("Classic 5", "AW5", 0), ("Classic 7", "AW7", 0)]
for on in (True, False):
    print("Satellite on" if on else "Satellite off", "(%, weights actually held)")
    print(f"{'mix':<10}" + "".join(f"{c:>7}" for c in COLS) + "  total filled")
    for name, code, cap in RUNS:
        s = held(code, cap, on)
        filled = sum(1 for c in COLS[:7] if s[c] > 1e-9)
        print(f"{name:<10}" + "".join(f"{s[c] * 100:7.1f}" for c in COLS)
              + f"  {sum(s.values()) * 100:5.1f} {filled:4d}")
    print()

# spec weights (100 including satellite) vs. held weights (A is scaled by 0.8): A variant's defensive slots
raw = core("AAW")
print("A variant, spec weights:", {k: round(v * 100, 2) for k, v in raw.items()})
print("A plan, spec weights:", {k: round(v * 100, 2) for k, v in core("AREV").items()})
eq = lambda w: sum(v for k, v in w.items() if SLOT.get(k) == "Stock")
print(f"Stock total in the spec: A plan {eq(core('AREV')) * 100:.1f}, A variant {eq(raw) * 100:.1f}")
print(f"Stock total held with satellite on: A plan {held('AREV', .2, True)['Stock'] * 100:.1f}, "
      f"A variant {held('AAW', .2, True)['Stock'] * 100:.1f}")
