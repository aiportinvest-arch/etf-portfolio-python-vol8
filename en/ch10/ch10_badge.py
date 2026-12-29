"""Chapter 10: the DC/IRP badge and satellite size for plan A (standard library only, no environment variables).

The preset weights and the safe-asset list are copied from lines 8 and 22 of the site source app/preset.js.
The badge rules (lines 25-26 and 51-52) are rewritten in Python to see that the same numbers come out.
"""

# app/preset.js:8 - the 2026-10 mix, with the regime satellite on
PRESET_A = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20),
            ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)]
# app/preset.js:22 - names counted as safe assets (an assumption)
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
# Split by role: the 20 in K200TR is 10 core + 10 satellite
ROLE = {"TIGERUS500": [("core equity", 35)], "KODEXNQ100": [("core equity", 15)],
        "K200TR": [("core equity", 10), ("regime satellite", 10)], "KTB10": [("rate defense", 12)],
        "GOLDKRX": [("inflation/FX defense", 8)], "TIGERSEMI": [("regime satellite", 10)]}


def risky_share(picks, safe=SAFE_KR):
    """preset.js lines 25-26: divide by the weight total, then subtract the safe share from 1."""
    tot = sum(w for _, w in picks) or 1
    return 1 - sum(w for a, w in picks if a in safe) / tot


def badge(picks, safe=SAFE_KR):
    """preset.js lines 51-52: 70% with a 1e-9 allowance; above it, also report the excess."""
    r = risky_share(picks, safe)
    if r > 0.70 + 1e-9:
        return f"risky assets {r:.0%} - {r - 0.70:.0%} over the 70% limit"
    return f"risky assets {r:.0%} / limit 70% - within limit"


def satellite_off(picks):
    """With the regime off, the satellite 20 (10 of K200TR + 10 of TIGERSEMI) goes to CD91."""
    out = []
    for a, w in picks:
        if a == "K200TR":
            out.append((a, w - 10))
        elif a != "TIGERSEMI":
            out.append((a, w))
    return out + [("CD91", 20)]


print("== 1. Preset A split by role (KRW 10 million)")
amount = 10_000_000
by_role = {}
for a, w in PRESET_A:
    print(f"{a:<11} {w:>3}%  KRW {amount * w / 100:>10,.0f}  "
          + " + ".join(f"{r} {x}" for r, x in ROLE[a]))
    for r, x in ROLE[a]:
        by_role[r] = by_role.get(r, 0) + x
print("Totals by role:", ", ".join(f"{r} {x}" for r, x in by_role.items()))
core = sum(x for r, x in by_role.items() if r != "regime satellite")
print(f"core {core}% + satellite {by_role['regime satellite']}% = {core + by_role['regime satellite']}%")

print("\n== 2. Three badges")
print("satellite on (preset as is)  :", badge(PRESET_A))
off = satellite_off(PRESET_A)
print("satellite off (20 -> CD91)   :", badge(off))
print("  off-month mix:", ", ".join(f"{a} {w}" for a, w in off))
print("if gold counts as safe       :", badge(PRESET_A, SAFE_KR | {"GOLDKRX"}))

print("\n== 3. Weights that do not sum to 100 (judged as ratios)")
half = [(a, w / 2) for a, w in PRESET_A]
print(f"all weights halved (total {sum(w for _, w in half):g}):", badge(half))
edge = [("TIGERUS500", 70), ("KTB10", 30)]
print("a mix at exactly 70%:", badge(edge))

print("\n== 4. Loss a hard stop passes on to total assets")
sat = by_role["regime satellite"] / 100
for name, stop in [("-8% in a month", -0.08), ("-20% from sat. peak", -0.20)]:
    print(f"{name:<20} -> total assets {sat * stop:+.1%}p  (on KRW 10 million: KRW {amount * sat * stop:+,.0f})")
