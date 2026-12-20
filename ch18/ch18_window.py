"""18장: 잘라 내기(사이트 commonWindow) 대 이어 붙이기(책의 대역) — 합성 자료 예시(실제 성과 아님).
표준 라이브러리만 쓴다. 난수 씨앗 18. 사용: python ch18_window.py
"""
import math, random

random.seed(18)
MONTHS = [f"{y}-{m:02d}" for y in range(2013, 2027) for m in range(1, 13)][:166]   # 2013-01 ~ 2026-10
T = len(MONTHS)


def common_window(series):
    """engine.js commonWindow 를 그대로 옮김: 모든 종목에 값이 있는 마지막 연속 구간의 시작."""
    s = T
    for t in range(T - 1, -1, -1):
        if all(x[t] is not None for x in series):
            s = t
        else:
            break
    return s


# 가상 종목 셋: 상장 달이 다르다(상장 전 None)
listing = {"주식형": "2013-01", "금": "2020-08", "늦게 상장한 원자재형": "2023-07"}
truth = [random.gauss(0.006, 0.05) for _ in range(T)]          # '원자재형'의 진짜 월 수익(전 구간)
series = {}
for name, first in listing.items():
    i0 = MONTHS.index(first)
    base = truth if name.startswith("늦게") else [random.gauss(0.007, 0.04) for _ in range(T)]
    series[name] = [None] * i0 + base[i0:]
s0 = common_window(list(series.values()))
print(f"공통 구간: {MONTHS[s0]} ~ {MONTHS[-1]}, {T - s0}개월 (가장 늦게 상장한 종목이 정함)")

# 이어 붙이기: 상장 전은 대역(진짜 + 평균이 조금 높은 잡음)
BIAS = 0.0015                                                  # 대역이 월 0.15% 높게 나오도록 둔 가정
proxy = [x + random.gauss(BIAS, 0.006) for x in truth]
i0 = MONTHS.index(listing["늦게 상장한 원자재형"])
ov = range(i0, T - 4)                                          # 상장 뒤 겹치는 36개월로 검증
pv = [proxy[t] for t in ov]; rv = [truth[t] for t in ov]
n = len(pv)
mp, mr = sum(pv) / n, sum(rv) / n
diff = [a - b for a, b in zip(pv, rv)]
md = sum(diff) / n
te = math.sqrt(sum((d - md) ** 2 for d in diff) / (n - 1)) * math.sqrt(12)
cov = sum((a - mp) * (b - mr) for a, b in zip(pv, rv)) / (n - 1)
sp = math.sqrt(sum((a - mp) ** 2 for a in pv) / (n - 1)); sr = math.sqrt(sum((b - mr) ** 2 for b in rv) / (n - 1))
ann = lambda xs: math.prod(1 + x for x in xs) ** (12 / len(xs)) - 1
print(f"겹친 {n}개월: 대역 연 {ann(pv) * 100:.2f}% · 실제 연 {ann(rv) * 100:.2f}% · "
      f"차이 {(ann(pv) - ann(rv)) * 100:+.2f}%p · 추적 오차 연 {te * 100:.2f}% · 상관 {cov / (sp * sr):.3f}")

# 상장 전 구간을 대역으로 이을 때, 연 2.1%p 를 덜어 내느냐에 따라 누적이 얼마나 갈리나
pre = proxy[:i0]
for cut in (0.0, 0.021):
    adj = [x - cut / 12 for x in pre]
    print(f"상장 전 {len(pre)}개월 누적(연 {cut * 100:.1f}%p 덜어 냄): {(math.prod(1 + x for x in adj) - 1) * 100:6.1f}%")
print(f"같은 기간 진짜 누적: {(math.prod(1 + x for x in truth[:i0]) - 1) * 100:6.1f}%")
