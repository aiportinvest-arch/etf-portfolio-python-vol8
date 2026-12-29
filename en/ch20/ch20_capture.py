"""Chapter 20: two definitions of upside capture measured on the same synthetic data (not performance).
(1) Common definition: months world stocks rose (fell); mix average / world stock average.
(2) This book's definition (run_v5_ko.py): regime-on months; mix average / static mix of the same stock weight.
Standard library only. Random seed 20. Usage: python ch20_capture.py
"""
import random

random.seed(20)
N = 240
world, bond, nq, cash, on = [], [], [], [], []
trend = 0.0
for t in range(N):
    trend = 0.9 * trend + random.gauss(0, 0.012)           # slow-moving 'regime'
    w = 0.006 + trend + random.gauss(0, 0.040)
    world.append(w)
    nq.append(0.002 + 1.3 * w + random.gauss(0, 0.025))
    bond.append(0.003 - 0.10 * w + random.gauss(0, 0.012))
    cash.append(0.002)
    on.append(sum(world[max(0, t - 11):t + 1]) > 0)         # on if the last 12 months sum is positive (simplified)
# decided at month end, used the next month
sig = [False] + on[:-1]


def mix(eq, sat):
    out = []
    for t in range(N):
        s = (nq[t] if sig[t] else cash[t]) * sat
        out.append(eq * world[t] + (1 - eq - sat) * bond[t] + s)
    return out


static70 = mix(0.70, 0.0)
btype = mix(0.60, 0.15)              # core 60 + satellite 15 + bonds 25
avg = lambda xs: sum(xs) / len(xs)


def capture(port, base, mask):
    sel = [i for i in range(N) if mask[i]]
    return avg([port[i] for i in sel]) / avg([base[i] for i in sel]), len(sel)


up = [x > 0 for x in world]
down = [x < 0 for x in world]
print("(1) Upside and downside capture against world stocks")
for name, p in (("Static 70%", static70), ("B-type (sat 15)", btype)):
    u, nu = capture(p, world, up)
    d, nd = capture(p, world, down)
    print(f"  {name:<16} up {u:.2f} ({nu} months)  down {d:.2f} ({nd} months)  ratio {u / d:.2f}")
print("(2) This book: regime-on months, against static at the same stock weight")
eq_b = avg([0.60 + (0.15 if s else 0.0) for s in sig])
static_same = mix(round(eq_b, 2), 0.0)
c, n = capture(btype, static_same, sig)
print(f"  B-type average stocks {eq_b * 100:.0f}% vs static {round(eq_b, 2) * 100:.0f}%: capture {c:.2f} ({n} months)")
c2, _ = capture(btype, static_same, [not s for s in sig])
print(f"  Same comparison in regime-off months: {c2:.2f}")
