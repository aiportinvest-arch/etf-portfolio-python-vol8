# ch06_month_end_overlay.py - put a trend overlay that decides only at month-end on two synthetic paths
# Synthetic data (random seed 6), not market performance. Standard library only.
import math
import random

DAYS, MONTH = 252 * 8, 21          # 8 years, one month = 21 trading days
LOOK, CUT, COST = 10, 0.5, 0.001   # month-end value below its 10-month-end mean: half stock next month; 0.1% per side


def make_path(kind, seed=6):
    """About 8% a year in normal times, one fall in year 4. kind: 'crash' (23 days) or 'slow' (1.5 years)"""
    rnd = random.Random(seed)
    start = 252 * 4 + 5            # first day of the fall (just after a month-end)
    length, total = (23, -0.35) if kind == "crash" else (378, -0.45)
    r = []
    for t in range(DAYS):
        mu = 0.08 / 252
        if start <= t < start + length:
            mu = math.log(1 + total) / length
        elif start + length <= t < start + length + 120:
            mu = 0.30 / 252        # rebound for the months after the fall
        r.append(math.expm1(mu + rnd.gauss(0, 0.012)))
    return r


def run(r, overlay):
    v, w, vals, month_ends, trades, ws = 1.0, 1.0, [1.0], [], 0, []
    for t, x in enumerate(r):
        ws.append(w)
        v *= 1 + w * x             # stock share w, the rest in cash (return 0)
        vals.append(v)
        if (t + 1) % MONTH == 0:   # month-end: this month's value sets next month's weight
            month_ends.append(hold_val[t + 1])     # signal = month-end value of the stock index (held path)
            if overlay and len(month_ends) >= LOOK:
                new = CUT if month_ends[-1] < sum(month_ends[-LOOK:]) / LOOK else 1.0
                if new != w:
                    v -= v * abs(new - w) * COST; trades += 1; w = new
    peak, mdd = vals[0], 0.0
    for x in vals:
        peak = max(peak, x); mdd = min(mdd, x / peak - 1)
    ann = vals[-1] ** (252 / len(r)) - 1
    return mdd, ann, trades, ws


for kind, label in (("crash", "23-day crash"), ("slow", "1.5-year fall")):
    r = make_path(kind)
    hold_val = [1.0]
    for x in r: hold_val.append(hold_val[-1] * (1 + x))
    m0, a0, _, _ = run(r, False)
    m1, a1, n1, ws = run(r, True)
    s, L = 252 * 4 + 5, (23 if kind == "crash" else 378)
    print(f"[{label}] hold: max drawdown {m0:.1%}, return {a0:.1%} | overlay: max drawdown {m1:.1%}, return {a1:.1%}, weight changes {n1}")
    print(f"  fall starts on day {s}, {s % MONTH} trading days after month-end {s // MONTH}; "
          f"length {L} trading days")
    print(f"  overlay stock share: first day of fall {ws[s]:.0%}, last day {ws[s + L - 1]:.0%}, "
          f"days at half during the fall {sum(w < 1 for w in ws[s:s + L])}/{L}")
    print(f"  premium (return gap) {(a0 - a1) * 100:+.1f}pp, cover (drawdown cut) {max(0.0, (m0 - m1) / m0):.0%}")
