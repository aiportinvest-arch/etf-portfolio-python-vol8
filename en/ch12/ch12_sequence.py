"""Chapter 12: sequence-of-returns risk and the size of a cash bucket (standard library only, synthetic data).

The ten annual returns are invented for illustration. They are not market performance.
Withdrawals are taken at the start of each year: 4 in year one (4% of 100), raised by 2% inflation a year.
"""
SEQ = [-0.20, -0.08, 0.05, 0.10, 0.12, 0.06, 0.09, 0.15, 0.07, 0.08]   # synthetic
INFL, RATE = 0.02, 0.04


def run(returns, rate=RATE, start=100.0):
    v, low, spent, path = start, start, 0.0, []
    for y, r in enumerate(returns):
        need = start * rate * (1 + INFL) ** y
        take = min(need, v)
        v = (v - take) * (1 + r)
        spent += take
        low = min(low, v)
        path.append(v)
    return v, low, spent, path


orders = {"bad first": SEQ, "bad last": SEQ[::-1],
          "bad middle": SEQ[2:5] + SEQ[:2] + SEQ[5:]}
mean = sum(SEQ) / len(SEQ)
geo = 1.0
for r in SEQ:
    geo *= 1 + r
print(f"10 synthetic returns: arithmetic mean {mean:.1%}, geometric mean {geo ** 0.1 - 1:.2%} (any order)")

print("\n== 1. With no withdrawals, order does not change the result")
for name, s in orders.items():
    print(f"{name:<10} after 10 years {run(s, rate=0)[0]:6.1f}")

print("\n== 2. With a 4% real withdrawal, order decides the result")
print(f"{'order':<10}{'10 years':>8}{'low':>8}{'total spent':>12}")
res = {}
for name, s in orders.items():
    end, low, spent, path = run(s)
    res[name] = end
    print(f"{name:<10}{end:>8.1f}{low:>8.1f}{spent:>10.1f}")
print(f"bad first vs bad last: {res['bad last'] - res['bad first']:.1f} points")

print("\n== 3. Shallower first two years (-0.10, -0.04; last two years lowered to keep the mean)")
soft = [-0.10, -0.04] + SEQ[2:8] + [SEQ[8] - 0.07, SEQ[9] - 0.07]
print(f"arithmetic mean {sum(soft) / 10:.1%}")
a, b = run(soft)[0], run(soft[::-1])[0]
print(f"bad first {a:.1f}, bad last {b:.1f}, gap {b - a:.1f} points")

print("\n== 4. By withdrawal rate: balance after 10 years when bad years come first")
for rate in (0.03, 0.04, 0.05, 0.06):
    end, low, spent, _ = run(SEQ, rate=rate)
    print(f"withdraw {rate:.0%}: after 10 years {end:5.1f}, low {low:5.1f}")

print("\n== 5. Size of the cash bucket (plan C: CD91 10 + KTB3 5)")
assets, spend = 500_000_000, 20_000_000
bucket = assets * (0.10 + 0.05)
print(f"assets KRW {assets / 1e6:,.0f}M, yearly spending KRW {spend / 1e6:,.0f}M (withdrawal rate {spend / assets:.0%})")
print(f"bucket KRW {bucket / 1e6:,.0f}M = {bucket / spend:.2f} years of spending")
for yrs in (1, 2, 3):
    print(f"holding {yrs} year(s) of spending takes {yrs * spend / assets:.0%} of assets")
