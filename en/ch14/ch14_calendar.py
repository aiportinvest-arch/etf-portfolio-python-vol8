"""Chapter 14: count 'look-only months' and 'trading months' of the three-layer calendar on synthetic data (no inputs needed).

The regime is a made-up random one, not the real market. The point is the arithmetic of the calendar rule.
"""
import random


def make_regime(months, stay, seed):
    """Made-up on/off series that keeps last month's regime with probability stay (first month on)."""
    rnd = random.Random(seed)
    on, out = True, []
    for _ in range(months):
        out.append(on)
        if rnd.random() > stay:
            on = not on
    return out


def calendar(regime, start_month=1):
    """Per month return (month, quarter end?, switch?, trade?). Trade = quarter end or regime switch."""
    rows, prev = [], regime[0]
    for k, on in enumerate(regime):
        month = (start_month - 1 + k) % 12 + 1
        qend = month in (3, 6, 9, 12)
        switch = k > 0 and on != prev
        rows.append((month, qend, switch, qend or switch))
        prev = on
    return rows


def count(rows):
    sw = sum(r[2] for r in rows)
    q = sum(r[1] for r in rows)
    trade = sum(r[3] for r in rows)
    return sw, q, trade, len(rows) - trade


print("== 1. Made-up regime over 120 months (10 years), seed 14")
for stay in (0.95, 0.90, 0.80, 0.70):
    sw, q, trade, look = count(calendar(make_regime(120, stay, 14)))
    print(f"stay {stay:.0%}: {sw:>2} switches, {q} quarter ends, {trade:>2} trading months ({trade / 10:.1f} a year), {look} look-only")

print("\n== 2. Average of 200 seeds (stay 90%)")
tot = [0, 0, 0, 0]
for seed in range(200):
    for i, v in enumerate(count(calendar(make_regime(120, 0.90, seed)))):
        tot[i] += v
print("switches {:.1f}, quarter ends {:.1f}, trading months {:.1f}, look-only {:.1f}".format(*(t / 200 for t in tot)))

print("\n== 3. Monthly checklist: distance from target and the ±5%p band (example weights, cells of plan A)")
target = {"core stocks": 60, "10y govt": 12, "gold": 8, "satellite": 20}
now = {"core stocks": 66, "10y govt": 10, "gold": 7, "satellite": 17}
for k in target:
    gap = now[k] - target[k]
    flag = "outside -> record, reset at quarter end" if abs(gap) > 5 else "inside"
    print(f"{k:<11} target {target[k]:>2}%  now {now[k]:>2}%  drift {gap:+d}%p  {flag}")
print("two-sided trade = {}%p, one side (buys = sells) = {}%p".format(
    sum(abs(now[k] - target[k]) for k in target), sum(abs(now[k] - target[k]) for k in target) / 2))

print("\n== 4. Turnover in money (KRW 100 million account, two-sided test turnover)")
for name, turn in [("A", 1.11), ("B", 0.66), ("C", 0.24), ("D-1", 0.64), ("D-2", 1.39)]:
    print(f"{name:<4} {turn:.2f} a year -> bought+sold KRW {turn * 100:>6.1f} million, one side KRW {turn * 50:>5.1f} million")
