"""Chapter 13: read the preset table and safe-asset list from app/preset.js in the source and recompute the DC/IRP badge.

Shows the badge (risky assets on the books) next to the real exposure that also counts the stock share inside the bond-mixed ETF.
"""
import os
import re
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE (site source root) is not set. Without the site source, read the saved output in ch13/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
src = (SITE / "app" / "preset.js").read_text(encoding="utf-8")

# 1) pull the Korean preset table (PRESETS_KR) and the safe-asset list (SAFE_KR) straight from the source text
block = src.split("const PRESETS_KR = {")[1].split("};")[0]
PRESETS = {}
for k, body in re.findall(r"\b([A-D]): \[(.*?)\],\n", block):
    PRESETS[k] = [(a, float(w)) for a, w in re.findall(r'\["(\w+)", ([\d.]+)\]', body)]
SAFE = set(re.findall(r'"(\w+)"', src.split("const SAFE_KR = new Set([")[1].split("])")[0]))
print("Names counted as safe assets:", ", ".join(sorted(SAFE)))


def risky_share(picks):
    """preset.js lines 25-26: divide by the weight total, then subtract the safe share from 1."""
    tot = sum(w for _, w in picks) or 1
    return 1 - sum(w for a, w in picks if a in SAFE) / tot


def badge(picks):
    """preset.js lines 51-52: 70% with a 1e-9 allowance; above it, also report the excess."""
    r = risky_share(picks)
    if r > 0.70 + 1e-9:
        return r, f"over by {r - 0.70:.0%}p"
    return r, "within cap"


def real_exposure(picks, mix_eq=0.40):
    """Unlike the badge, also count the stock share inside the bond-mixed ETF (MIX5050) as risky."""
    tot = sum(w for _, w in picks)
    risky = sum(w for a, w in picks if a not in SAFE)
    mix = sum(w for a, w in picks if a == "MIX5050")
    return (risky + mix_eq * mix) / tot


# 2) two extra mixes to compare (D-1 of the main book's Chapter 13 card, and D-2 in a regime-off month)
d2 = dict(PRESETS["D"])
D1 = [(a, w) for a, w in PRESETS["D"] if a not in ("MIX5050", "CD91")] + [("KTB10", 20.0), ("CD91", 10.0)]
D2_OFF = [("TIGERUS500", d2["TIGERUS500"]), ("MSCIDM", d2["MSCIDM"]), ("GOLDKRX", d2["GOLDKRX"]),
          ("KTB10", d2["MIX5050"]), ("CD91", d2["CD91"] + d2["KODEXNQ100"])]
rows = [("A", PRESETS["A"]), ("B", PRESETS["B"]), ("C", PRESETS["C"]),
        ("D-2", PRESETS["D"]), ("D-1", D1), ("D-2 off", D2_OFF)]

print("\n== 1. Badge and real exposure (stock share of the mixed ETF 40%)")
print(f"{'plan':<8}{'badge':>6}  {'verdict':<14}{'real exp.':>9}")
for name, picks in rows:
    r, verdict = badge(picks)
    print(f"{name:<8}{r:>6.0%}  {verdict:<14}{real_exposure(picks):>8.1%}")

print("\n== 2. D-2 real exposure under different stock-share assumptions")
for eq in (0.30, 0.40, 0.41, 0.50):
    print(f"stock share {eq:.0%}: {real_exposure(PRESETS['D'], eq):.2%}")

print("\n== 3. Changing the mixed-ETF weight in D-2 (the difference comes out of TIGERUS500)")
for mix in (0, 10, 25, 40):
    picks = [("TIGERUS500", 30 + 25 - mix), ("MSCIDM", 15), ("KODEXNQ100", 15),
             ("GOLDKRX", 10), ("MIX5050", mix), ("CD91", 5)]
    r, verdict = badge(picks)
    print(f"MIX5050 {mix:>2}%: badge {r:.0%} ({verdict}), real exposure {real_exposure(picks):.1%}")
