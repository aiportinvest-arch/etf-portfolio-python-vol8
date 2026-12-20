"""12장: 수익률 순서 위험과 현금 버킷의 크기 (표준 라이브러리만, 합성 자료).

연 수익률 10개는 설명을 위해 지어낸 합성 숫자다. 실제 시장 성과가 아니다.
인출은 해마다 초에 꺼내고, 첫해 4(시작 100의 4%)를 물가 2%만큼 매년 올린다.
"""
SEQ = [-0.20, -0.08, 0.05, 0.10, 0.12, 0.06, 0.09, 0.15, 0.07, 0.08]   # 합성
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


orders = {"나쁜 해가 먼저": SEQ, "나쁜 해가 나중": SEQ[::-1],
          "나쁜 해가 가운데": SEQ[2:5] + SEQ[:2] + SEQ[5:]}
mean = sum(SEQ) / len(SEQ)
geo = 1.0
for r in SEQ:
    geo *= 1 + r
print(f"합성 수익률 10개: 산술 평균 {mean:.1%}, 기하 평균 {geo ** 0.1 - 1:.2%} (순서와 무관)")

print("\n== 1. 인출이 없으면 순서는 결과를 바꾸지 않는다")
for name, s in orders.items():
    print(f"{name:<10} 10년 뒤 {run(s, rate=0)[0]:6.1f}")

print("\n== 2. 4% 실질 인출을 하면 순서가 결과를 가른다")
print(f"{'순서':<10}{'10년 뒤':>8}{'최저':>8}{'쓴 돈 합계':>10}")
res = {}
for name, s in orders.items():
    end, low, spent, path = run(s)
    res[name] = end
    print(f"{name:<10}{end:>8.1f}{low:>8.1f}{spent:>10.1f}")
print(f"먼저 대 나중의 차이: {res['나쁜 해가 나중'] - res['나쁜 해가 먼저']:.1f}포인트")

print("\n== 3. 첫 두 해의 하락을 얕게 하면 (-0.10, -0.04 로 바꾸고 평균을 맞추려 뒤 두 해를 낮춤)")
soft = [-0.10, -0.04] + SEQ[2:8] + [SEQ[8] - 0.07, SEQ[9] - 0.07]
print(f"산술 평균 {sum(soft) / 10:.1%}")
a, b = run(soft)[0], run(soft[::-1])[0]
print(f"나쁜 해가 먼저 {a:.1f}, 나중 {b:.1f}, 차이 {b - a:.1f}포인트")

print("\n== 4. 인출률별: 나쁜 해가 먼저 올 때의 10년 뒤 잔액")
for rate in (0.03, 0.04, 0.05, 0.06):
    end, low, spent, _ = run(SEQ, rate=rate)
    print(f"인출 {rate:.0%}: 10년 뒤 {end:5.1f}, 최저 {low:5.1f}")

print("\n== 5. 현금 버킷의 크기 (처방 C: CD91 10 + KTB3 5)")
assets, spend = 500_000_000, 20_000_000
bucket = assets * (0.10 + 0.05)
print(f"운용 {assets / 1e8:.0f}억 원, 연 생활비 {spend / 1e4:,.0f}만 원(인출률 {spend / assets:.0%})")
print(f"버킷 {bucket / 1e4:,.0f}만 원 = 생활비 {bucket / spend:.2f}년치")
for yrs in (1, 2, 3):
    print(f"생활비 {yrs}년치를 버킷으로 두려면 운용자산의 {yrs * spend / assets:.0%}")
