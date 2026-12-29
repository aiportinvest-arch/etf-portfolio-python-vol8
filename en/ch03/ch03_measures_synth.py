"""Chapter 3, hands-on 1: measure depth, length, bad days and CER at once (synthetic data, numpy).
Made-up daily stock and bond returns (8 years, correlation rho), rebalanced daily for simplicity. Not real performance."""
import numpy as np

ANN, YEARS, RHO = 252, 8, -0.2


def make_returns(seed=27, rho=RHO):
    rng = np.random.default_rng(seed)
    n = ANN * YEARS
    z1, z2 = rng.standard_normal(n), rng.standard_normal(n)
    z2 = rho * z1 + np.sqrt(1 - rho ** 2) * z2
    eq = 0.07 / ANN + 0.17 / np.sqrt(ANN) * z1
    bd = 0.03 / ANN + 0.05 / np.sqrt(ANN) * z2
    eq[900:930] -= 0.006                      # insert one 30-day crash
    bd[1300:1550] -= 0.0006                   # a long slide in bonds
    return eq, bd


def measures(r):
    nav = np.concatenate([[1.0], np.cumprod(1 + r)])
    dd = nav / np.maximum.accumulate(nav) - 1
    m = nav[::21]                                       # one point every 21 days = stand-in for month-end
    mdd_m = (m / np.maximum.accumulate(m) - 1).min()
    under = longest = 0                                 # longestUnderDays of metrics in engine2.js
    pk = 1.0
    for v in nav:
        if v >= pk:
            pk, under = v, 0
        else:
            under += 1
            longest = max(longest, under)
    q95 = np.quantile(r, 0.05)                          # var95 and cvar95 of derive_etf.py
    cvar = r[r <= q95].mean()
    mr = m[1:] / m[:-1] - 1                             # CER of window_metrics in engine_v2.py
    cer = (mr.mean() - 1.5 * mr.var(ddof=1)) * 12
    ann = nav[-1] ** (ANN / len(r)) - 1
    return ann, dd.min(), mdd_m, longest, q95, cvar, cer


def table(rho):
    eq, bd = make_returns(rho=rho)
    print(f"Correlation {rho:+.1f}")
    print("Stocks   annual  dayMDD  monthMDD under water VaR95  CVaR95   CER")
    for w in (1.0, 0.8, 0.7, 0.5):
        a, d, m, L, v, c, cer = measures(w * eq + (1 - w) * bd)
        print(f"  {w:4.0%}   {a:6.1%} {d:7.1%} {m:7.1%} {L:7d}  {v:7.2%} {c:7.2%} {cer:6.1%}")


table(RHO)
print()
table(0.3)

# In insurance terms: cut 80% stocks to 70% or 50%; premium (CER given up) and cover (share of drawdown removed)
eq, bd = make_returns()
base = measures(0.8 * eq + 0.2 * bd)
print("\nVersus 80% stocks        premium (CER gap, pt)  cover (1 - drawdown ratio)")
for w in (0.7, 0.5):
    x = measures(w * eq + (1 - w) * bd)
    print(f"  cut stocks to {w:.0%}      {(base[6] - x[6]) * 100:+6.2f}          {1 - x[1] / base[1]:6.1%}")
