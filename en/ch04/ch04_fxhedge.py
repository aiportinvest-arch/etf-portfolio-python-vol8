# ch04_fxhedge.py - port calc() of the FX-hedge scenario screen (fxhedge.html) to Python and match the screen
# No data; standard library only. The numbers are scenario arithmetic, not a forecast.


def calc(A, Y, r, h, fx0, fx1):
    """fxhedge.html calc(): unhedged = local return x FX change; hedged = compounding (return - hedge cost)"""
    fx_at = lambda y: fx0 * (fx1 / fx0) ** (y / Y)      # geometric, even path from start to end
    un = [A * (1 + r) ** y * fx_at(y) / fx0 for y in range(Y + 1)]
    he = [A * (1 + r - h) ** y for y in range(Y + 1)]
    be_fx = fx0 * ((1 + r - h) / (1 + r)) ** Y           # end rate at which both end values are equal
    return un, he, be_fx


def report(title, A, Y, r, h, fx0, fx1):
    un, he, be = calc(A, Y, r, h, fx0, fx1)
    print(f"== {title}: amount {A:,.0f} KRW, {Y} years, return {r:.1%}, hedge cost {h:.1%}, start rate {fx0:,.0f}")
    print(f"End rate {fx1:,.0f}: unhedged {un[-1]:,.0f} / hedged {he[-1]:,.0f} / difference {un[-1] - he[-1]:,.0f}")
    print(f"Break-even rate {be:,.0f} (vs start {be / fx0 - 1:+.1%})")
    print("Scenario (end rate change) | unhedged | hedged | difference")
    for c in (-0.2, -0.1, 0.0, 0.1, 0.2):
        u, e, _ = calc(A, Y, r, h, fx0, fx0 * (1 + c))
        print(f"  {c:+.0%} ({fx0 * (1 + c):,.0f}) | {u[-1]:,.0f} | {e[-1]:,.0f} | {u[-1] - e[-1]:+,.0f}")
    print()


# 1) Screen defaults: KRW 10 million, 5 years, 7%, hedge cost 0.5%, 1,350 -> 1,350
report("Screen defaults", 10_000_000, 5, 0.07, 0.005, 1350, 1350)

# 2) A costly hedge: KRW 100 million, 10 years, 7%, hedge cost 2%, 1,400 -> 1,400
report("Hedge cost 2%", 100_000_000, 10, 0.07, 0.02, 1400, 1400)

# 3) How far the break-even rate moves from the start rate, by hedge cost and horizon (start 1,400, return 7%)
print("Break-even rate vs start (rows: hedge cost, columns: horizon)")
years = (1, 3, 5, 10, 20)
print("Hedge cost | " + " | ".join(f"{y}y" for y in years))
for h in (0.005, 0.01, 0.02, 0.03):
    cells = [calc(1, y, 0.07, h, 1400, 1400)[2] / 1400 - 1 for y in years]
    print(f"{h:.1%} | " + " | ".join(f"{c:+.1%}" for c in cells))

# 4) Yearly values drawn by chart 01 of the screen: defaults with only the end rate at 1,215 (won 10% stronger)
un, he, _ = calc(10_000_000, 5, 0.07, 0.005, 1350, 1215)
print("\nYear | unhedged | hedged (end rate 1,215)")
for y, (u, e) in enumerate(zip(un, he)):
    print(f"{y} | {u:,.0f} | {e:,.0f}")
