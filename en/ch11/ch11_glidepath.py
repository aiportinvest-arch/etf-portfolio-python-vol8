"""Chapter 11: plan B's badge and stock share, a lump-sum buffer, a glide path (standard library only).

Preset B and the safe-asset list are copied from lines 9 and 22 of the site source app/preset.js.
The household figures (KRW 100 million, KRW 20 million set aside, 12 years to retirement) are illustrative.
"""
PRESET_B = [("TIGERUS500", 30), ("MSCIDM", 10), ("K200TR", 10), ("TIGERDIV", 10),
            ("KODEXNQ100", 15), ("KTB10", 15), ("GOLDKRX", 10)]
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
EQUITY = {"TIGERUS500", "MSCIDM", "K200TR", "TIGERDIV", "KODEXNQ100"}
SAT = "KODEXNQ100"                      # regime satellite: goes to CD91 when off
B_2020_DAILY = -0.204                   # main book: plan B daily fall, 2020-02-19 -> 03-23


def share(picks, names):
    tot = sum(w for _, w in picks)
    return sum(w for a, w in picks if a in names) / tot


def off(picks):
    return [(a, w) for a, w in picks if a != SAT] + [("CD91", dict(picks)[SAT])]


print("== 1. Badge and stock share")
for title, p in [("satellite on", PRESET_B), ("satellite off", off(PRESET_B))]:
    risky = 1 - share(p, SAFE_KR)
    over = f"{risky - 0.70:.0%} over the 70% limit" if risky > 0.70 + 1e-9 else "within limit"
    print(f"{title}: risky assets {risky:.0%} ({over}), stocks {share(p, EQUITY):.0%}")

print("\n== 2. Buffer: KRW 20M of KRW 100M in short rates outside the portfolio")
total, buffer = 100_000_000, 20_000_000
invest = total - buffer
for a, w in PRESET_B:
    print(f"{a:<11}{w:>4}%  KRW {invest * w / 100:>11,.0f}")
eq_in = share(PRESET_B, EQUITY)
print(f"stocks inside the portfolio {eq_in:.0%} -> of all KRW 100M: {eq_in * invest / total:.0%}")
print(f"A fall like March 2020 (buffer assumed not to move): "
      f"total {B_2020_DAILY * invest / total:.1%} (portfolio only {B_2020_DAILY:.1%})")
for b in (0, 10_000_000, 20_000_000, 30_000_000):
    print(f"  buffer KRW {b // 1_000_000:>2}M -> stocks {eq_in * (total - b) / total:.0%} of total,"
          f" March 2020 total fall {B_2020_DAILY * (total - b) / total:.1%}")

print("\n== 3. Glide path: 75% -> 65% -> 50% at three points, equal steps between")
anchors = {10: 75, 5: 65, 0: 50}
rows = []
for left in range(10, -1, -1):
    if left >= 5:
        cap = 75 - (10 - left) * (75 - 65) / 5
    else:
        cap = 65 - (5 - left) * (65 - 50) / 5
    rows.append((left, cap))
prev = None
for left, cap in rows:
    step = "" if prev is None else f"{prev - cap:.0f}%p"
    move = max(0.0, eq_in * 100 - cap)
    print(f"{left:>2}y left  cap {cap:>3.0f}%  cut {step:>4}"
          f"  to cut from today {move:>3.0f}%p (KRW {invest * move / 100:>10,.0f})")
    prev = cap
print(f"Over ten years {rows[0][1] - rows[-1][1]:.0f}%p in all, {(rows[0][1] - rows[-1][1]) / 10:.1f}%p a year on average")
assert all(abs(dict(rows)[k] - v) < 1e-9 for k, v in anchors.items())
