"""19장: '적립은 모자란 칸부터' — 팔지 않고 새 돈만으로 비중을 되돌리는 규칙(합성 자료, 실제 성과 아님).
올웨더 A 의 네 묶음(주식 코어 60·국고채10년 12·금 8·국면 위성 20)에 매달 적립한다.
표준 라이브러리만 쓴다. 난수 씨앗 19. 사용: python ch19_fill.py
"""
import random

CELLS = ["주식 코어", "국고채10년", "금", "국면 위성"]
TARGET = [0.60, 0.12, 0.08, 0.20]
MU = [0.008, 0.003, 0.005, 0.010]          # 가정한 월 평균 수익
SD = [0.045, 0.020, 0.040, 0.070]          # 가정한 월 변동성
BAND = 0.05


def simulate(start, monthly, months=36, seed=19):
    rnd = random.Random(seed)
    hold = [start * t for t in TARGET]
    worst, over = 0.0, 0
    for _ in range(months):
        z = rnd.gauss(0, 1)                                    # 공통 충격(주식 쪽이 같이 움직이게)
        r = [MU[0] + SD[0] * z, MU[1] + SD[1] * rnd.gauss(0, 1),
             MU[2] + SD[2] * rnd.gauss(0, 1), MU[3] + SD[3] * (0.8 * z + 0.6 * rnd.gauss(0, 1))]
        hold = [h * (1 + x) for h, x in zip(hold, r)]
        total = sum(hold) + monthly
        gap = [max(0.0, t * total - h) for t, h in zip(TARGET, hold)]   # 목표보다 모자란 금액
        g = sum(gap)
        add = [monthly * x / g for x in gap] if g > 0 else [monthly * t for t in TARGET]
        hold = [h + a for h, a in zip(hold, add)]
        w = [h / sum(hold) for h in hold]
        dev = max(abs(a - b) for a, b in zip(w, TARGET))
        worst = max(worst, dev)
        over += dev > BAND
    return hold, worst, over


for start in (10_000_000, 100_000_000):
    hold, worst, over = simulate(start, 500_000)
    tot = sum(hold)
    print(f"시작 {start // 10_000:,}만 원 · 매달 50만 원 · 36개월, 한 번도 팔지 않음")
    for c, t, h in zip(CELLS, TARGET, hold):
        print(f"  {c:<6} 목표 {t * 100:4.0f}%  36개월 뒤 {h / tot * 100:5.1f}%  {h / 10_000:8,.0f}만 원")
    print(f"  36개월 동안 칸 이탈 최댓값 {worst * 100:.1f}%p, {BAND * 100:.0f}%p 밴드를 넘은 달 {over}개월\n")
