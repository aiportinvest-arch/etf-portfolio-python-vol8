"""20장: 상승 포획률의 두 가지 정의를 같은 합성 자료로 잰다(실제 성과 아님).
(1) 흔한 정의: 세계 주식이 오른 달(내린 달)만 모아 배분 평균 ÷ 세계 주식 평균.
(2) 이 책의 정의(run_v5_ko.py): 국면이 켜진 달만 모아 배분 평균 ÷ 같은 주식 비중 정적 배분 평균.
표준 라이브러리만 쓴다. 난수 씨앗 20. 사용: python ch20_capture.py
"""
import random

random.seed(20)
N = 240
world, bond, nq, cash, on = [], [], [], [], []
trend = 0.0
for t in range(N):
    trend = 0.9 * trend + random.gauss(0, 0.012)           # 느리게 움직이는 '국면'
    w = 0.006 + trend + random.gauss(0, 0.040)
    world.append(w)
    nq.append(0.002 + 1.3 * w + random.gauss(0, 0.025))
    bond.append(0.003 - 0.10 * w + random.gauss(0, 0.012))
    cash.append(0.002)
    on.append(sum(world[max(0, t - 11):t + 1]) > 0)         # 지난 12개월 합이 플러스면 켜짐(단순화)
# 국면은 월말에 판정해 다음 달에 쓴다
sig = [False] + on[:-1]


def mix(eq, sat):
    out = []
    for t in range(N):
        s = (nq[t] if sig[t] else cash[t]) * sat
        out.append(eq * world[t] + (1 - eq - sat) * bond[t] + s)
    return out


static70 = mix(0.70, 0.0)
btype = mix(0.60, 0.15)              # 코어 60 + 위성 15 + 채권 25
avg = lambda xs: sum(xs) / len(xs)


def capture(port, base, mask):
    sel = [i for i in range(N) if mask[i]]
    return avg([port[i] for i in sel]) / avg([base[i] for i in sel]), len(sel)


up = [x > 0 for x in world]
down = [x < 0 for x in world]
print("(1) 세계 주식 대비 상승·하락 포획")
for name, p in (("정적 주식 70", static70), ("B형(위성 15)", btype)):
    u, nu = capture(p, world, up)
    d, nd = capture(p, world, down)
    print(f"  {name:<10} 상승 {u:.2f} ({nu}개월)  하락 {d:.2f} ({nd}개월)  비율 {u / d:.2f}")
print("(2) 이 책의 정의: 국면 켜진 달, 같은 주식 비중 정적 대비")
eq_b = avg([0.60 + (0.15 if s else 0.0) for s in sig])
static_same = mix(round(eq_b, 2), 0.0)
c, n = capture(btype, static_same, sig)
print(f"  B형 평균 주식 비중 {eq_b * 100:.0f}% → 정적 {round(eq_b, 2) * 100:.0f}% 와 비교: 포획 {c:.2f} ({n}개월)")
c2, _ = capture(btype, static_same, [not s for s in sig])
print(f"  같은 비교를 국면 꺼진 달에 하면: {c2:.2f}")
