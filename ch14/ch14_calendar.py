"""14장: 세 겹 달력에서 '보기만 하는 달'과 '거래하는 달'을 합성 자료로 센다(환경변수·외부 자료 필요 없음).

국면은 실제 시장이 아니라 난수로 만든 가상 국면이다. 결과는 달력 규칙의 산수를 보이기 위한 것이다.
"""
import random


def make_regime(months, stay, seed):
    """매달 stay 확률로 지난달 국면을 유지하는 가상 켜짐/꺼짐 열(첫 달은 켜짐)."""
    rnd = random.Random(seed)
    on, out = True, []
    for _ in range(months):
        out.append(on)
        if rnd.random() > stay:
            on = not on
    return out


def calendar(regime, start_month=1):
    """달마다 (월, 분기 말?, 전환?, 거래?)를 돌려준다. 거래 = 분기 말 또는 국면 전환."""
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


print("== 1. 120개월(10년) 가상 국면, 씨앗 14")
for stay in (0.95, 0.90, 0.80, 0.70):
    sw, q, trade, look = count(calendar(make_regime(120, stay, 14)))
    print(f"유지 확률 {stay:.0%}: 전환 {sw:>2}번, 분기 말 {q}번, 거래 달 {trade:>2}번(연 {trade / 10:.1f}번), 보기만 {look}번")

print("\n== 2. 씨앗을 바꿔 200번 반복한 평균(유지 확률 90%)")
tot = [0, 0, 0, 0]
for seed in range(200):
    for i, v in enumerate(count(calendar(make_regime(120, 0.90, seed)))):
        tot[i] += v
print("전환 {:.1f}, 분기 말 {:.1f}, 거래 달 {:.1f}, 보기만 {:.1f}".format(*(t / 200 for t in tot)))

print("\n== 3. 월 점검표: 목표와의 거리와 밴드 ±5%p(예시 비중, 처방 A 의 칸)")
target = {"코어 주식": 60, "국고채10년": 12, "금": 8, "위성": 20}
now = {"코어 주식": 66, "국고채10년": 10, "금": 7, "위성": 17}
for k in target:
    gap = now[k] - target[k]
    flag = "넘음 -> 기록, 분기 말에 되돌림" if abs(gap) > 5 else "안 넘음"
    print(f"{k:<7} 목표 {target[k]:>2}%  지금 {now[k]:>2}%  이탈 {gap:+d}%p  {flag}")
print("두 쪽 거래액 합 = {}%p, 한 쪽(매수=매도) = {}%p".format(
    sum(abs(now[k] - target[k]) for k in target), sum(abs(now[k] - target[k]) for k in target) / 2))

print("\n== 4. 회전율을 금액으로(1억 원 계좌, 두 쪽 합 기준 시험 회전율)")
for name, turn in [("A", 1.11), ("B", 0.66), ("C", 0.24), ("D-1", 0.64), ("D-2", 1.39)]:
    print(f"{name:<4} 연 {turn:.2f} -> 사고판 금액 합 {turn * 10000:>6,.0f}만 원, 한 쪽 {turn * 5000:>5,.0f}만 원")
