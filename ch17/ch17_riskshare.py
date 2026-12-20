"""17장: 칸의 크기와 위험의 크기 — 합성 가정으로 위험 기여를 잰다(실제 자료 아님).
위험 기여 식은 사이트 engine.js 의 riskContrib 와 같다: RC_i = w_i (Σw)_i / σ².
표준 라이브러리만 쓴다. 사용: python ch17_riskshare.py
"""
import math

CELLS = ["주식", "장기채", "중기채", "물가채", "금", "원자재", "현금"]
VOL = [0.16, 0.08, 0.03, 0.07, 0.15, 0.25, 0.005]       # 가정한 연 변동성
CORR = [  # 가정한 상관(대칭)
    [1.00, -0.20, -0.10, 0.10, 0.05, 0.35, 0.00],
    [-0.20, 1.00, 0.80, 0.50, 0.20, -0.10, 0.10],
    [-0.10, 0.80, 1.00, 0.50, 0.15, -0.05, 0.20],
    [0.10, 0.50, 0.50, 1.00, 0.35, 0.25, 0.05],
    [0.05, 0.20, 0.15, 0.35, 1.00, 0.25, 0.00],
    [0.35, -0.10, -0.05, 0.25, 0.25, 1.00, 0.00],
    [0.00, 0.10, 0.20, 0.05, 0.00, 0.00, 1.00]]
COV = [[VOL[i] * VOL[j] * CORR[i][j] for j in range(7)] for i in range(7)]


def risk_contrib(w):
    s = [sum(w[j] * COV[i][j] for j in range(7)) for i in range(7)]
    v = sum(w[i] * s[i] for i in range(7))
    return [w[i] * s[i] / v for i in range(7)], math.sqrt(v)


def risk_parity(iters=500):
    """현금을 뺀 여섯 칸의 위험 기여를 같게 하는 비중(단순 고정점 반복)."""
    w = [1 / 6] * 6 + [0.0]
    for _ in range(iters):
        rc, _ = risk_contrib(w)
        w = [w[i] * (1 / 6 / rc[i]) ** 0.5 for i in range(6)] + [0.0]
        t = sum(w)
        w = [x / t for x in w]
    return w


MIXES = {
    "정석 5칸": [0.30, 0.40, 0.15, 0.00, 0.075, 0.075, 0.00],
    "정석형 7칸": [0.30, 0.25, 0.15, 0.10, 0.075, 0.075, 0.05],
    "A 처방(켜짐)": [0.80, 0.12, 0.00, 0.00, 0.08, 0.00, 0.00],
    "C 처방(리츠는 주식)": [0.45, 0.30, 0.05, 0.00, 0.10, 0.00, 0.10],
}
MIXES["위험 균등"] = risk_parity()

print("칸별 비중 → 위험 기여 (단위 %, 합성 가정)")
print("구성".ljust(14) + "".join(c.rjust(7) for c in CELLS) + "  변동성")
for name, w in MIXES.items():
    rc, vol = risk_contrib(w)
    print((name + " 비중").ljust(14) + "".join(f"{x * 100:7.1f}" for x in w))
    print((name + " 위험").ljust(14) + "".join(f"{x * 100:7.1f}" for x in rc) + f"  {vol * 100:5.2f}%")
w5 = MIXES["정석 5칸"]
rc5, _ = risk_contrib(w5)
print(f"\n정석 5칸: 주식 비중 {w5[0] * 100:.0f}% → 위험 기여 {rc5[0] * 100:.1f}%, "
      f"장기채 비중 {w5[1] * 100:.0f}% → 위험 기여 {rc5[1] * 100:.1f}%")
