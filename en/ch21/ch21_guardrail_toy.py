"""Chapter 21: how a spending guardrail moves on one path (synthetic example, not real data).
Simplified to years. Start 100, first-year withdrawal 5, inflation 2.5% a year. Guardrail: cut spending 10% if the
withdrawal rate exceeds 1.2x the first rate, raise it 10% below 0.8x (the test engine's GR rule in yearly form)."""

INFL = 0.025
RATE = 0.05
# 30 synthetic years: falls packed into the first 3 (bad order), then the same five years repeat.
BAD_START = [-0.18, -0.08, 0.03]
CYCLE = [0.12, 0.06, 0.14, -0.04, 0.10]
RETS = BAD_START + CYCLE * 5 + [0.06, 0.05]
assert len(RETS) == 30


def run(rets, rule):
    w, spend, cut, raise_ = 100.0, RATE * 100, 0, 0
    real_spend, low = [], 100.0
    for y, r in enumerate(rets):
        if y > 0:
            spend *= 1 + INFL
            if rule == "GR":
                now = spend / w
                if now > RATE * 1.2:
                    spend *= 0.9; cut += 1
                elif now < RATE * 0.8:
                    spend *= 1.1; raise_ += 1
        w = max(w - spend, 0.0)          # take the year's money at the start of the year
        w *= 1 + r
        deflator = (1 + INFL) ** (y + 1)
        real_spend.append(spend / (1 + INFL) ** y)
        low = min(low, w / deflator)
        if w <= 0:
            return dict(ruin=y + 1, end=0.0, low=0.0, spend=real_spend, cut=cut, raise_=raise_)
    return dict(ruin=None, end=w / (1 + INFL) ** 30, low=low, spend=real_spend, cut=cut, raise_=raise_)


def geo(rets):
    g = 1.0
    for r in rets:
        g *= 1 + r
    return g ** (1 / len(rets)) - 1


print(f"Synthetic path: geometric mean {geo(RETS):.2%} a year, first 3 years {(1 - 0.18) * (1 - 0.08) * 1.03 - 1:+.1%}")
for label, rets in (("Bad order (falls first)", RETS), ("Same returns reversed (falls last)", RETS[::-1])):
    print(f"\n[{label}]")
    for rule in ("W", "GR"):
        o = run(rets, rule)
        name = "Fixed real" if rule == "W" else "Guardrail "
        sp = o["spend"]
        tail = f"ruined in year {o['ruin']}" if o["ruin"] else f"real end {o['end']:6.1f}"
        print(f"  {name}: {tail}, low {o['low']:5.1f}\n    real spending {min(sp):4.2f} to {max(sp):4.2f},"
              f" 30-year total {sum(sp):6.1f}, cuts {o['cut']}, raises {o['raise_']}")
o = run(RETS, "GR")
print("\nBad order with guardrail, real spending by year (first 12):")
print("  " + " ".join(f"{x:4.2f}" for x in o["spend"][:12]))
