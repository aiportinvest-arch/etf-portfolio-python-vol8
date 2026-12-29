"""Ch 22: estimate the stock share of the bond-mixed ETF (MIX5050, KODEX 200 / US Treasury 50)
by regressing monthly returns.
Input: ETF_SITE/data/etf/monthly.json (the monthly returns the site uses, in KRW)
Regressors: K200TR (KODEX 200TR), UST10 (KODEX US 10-year Treasury futures)"""
import json, os, sys
from pathlib import Path
import numpy as np

if "ETF_SITE" not in os.environ:
    print("ETF_SITE is not set. Without the site source, read the output files in ch22/out/.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))
months, R = M["months"], M["returns"]
keys = ["MIX5050", "K200TR", "UST10"]
ok = [i for i in range(len(months)) if all(R[k][i] is not None for k in keys)]
y = np.array([R["MIX5050"][i] for i in ok])
X = np.array([[R["K200TR"][i], R["UST10"][i]] for i in ok])


def ols(y, X):
    A = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ b
    r2 = 1 - res.var() / y.var()
    return b, r2


b, r2 = ols(y, X)
print(f"Data: {months[ok[0]]} to {months[ok[-1]]}, {len(ok)} months (data as of {M['asof_month']})")
print(f"Full period: stock (K200TR) {b[1]:.3f}, US Treasury (UST10) {b[2]:.3f}, constant {b[0] * 100:+.3f}%/mo, R^2 {r2:.3f}")

half = len(ok) // 2
for lab, sl in (("First half", slice(0, half)), ("Second half", slice(half, None))):
    bb, rr = ols(y[sl], X[sl])
    print(f"{lab} {months[ok[sl][0]]} to {months[ok[sl][-1]]}: stock {bb[1]:.3f}, Treasury {bb[2]:.3f}, R^2 {rr:.3f}")

# Stock coefficient in rolling 36-month windows: is the share stable?
win, betas = 36, []
for s in range(0, len(ok) - win + 1):
    bb, _ = ols(y[s:s + win], X[s:s + win])
    betas.append((months[ok[s + win - 1]], bb[1]))
vals = [v for _, v in betas]
print(f"36-month stock share: min {min(vals):.3f}, max {max(vals):.3f}, last window ({betas[-1][0]}) {betas[-1][1]:.3f}")

vol = lambda a: a.std(ddof=1) * np.sqrt(12)
print(f"Annualised volatility of monthly returns: MIX5050 {vol(y):.1%}, K200TR {vol(X[:, 0]):.1%}, UST10 {vol(X[:, 1]):.1%}")
print("\nD-2 effective risk exposure (70% booked risky assets + 25% bond-mixed x stock share):")
for lab, share in (("By name, 50%", 0.5), ("Main book, about 40%", 0.4), (f"This fit, {b[1]:.2f}", b[1])):
    print(f"  {lab:22s} -> {70 + 25 * share:5.1f}%")
