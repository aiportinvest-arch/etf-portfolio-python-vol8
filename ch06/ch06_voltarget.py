# ch06_voltarget.py - 변동성 목표 화면(voltarget.html)의 maxCryptoWeight 를 옮겨 화면 숫자와 맞춘다
# 자료 없음. 표준 라이브러리만 쓴다. 입력은 화면 기본값(가정값)이다.
import math


def cov_from(vols, corr):                                  # engine.js covFrom
    return [[vi * vj * corr[i][j] for j, vj in enumerate(vols)] for i, vi in enumerate(vols)]


def port_vol(w, cov):                                      # engine.js portVol
    return math.sqrt(max(0.0, sum(w[i] * w[j] * cov[i][j] for i in range(len(w)) for j in range(len(w)))))


def risk_contrib(w, cov):                                  # engine.js riskContrib
    s = [sum(wj * cov[i][j] for j, wj in enumerate(w)) for i in range(len(w))]
    v = sum(wi * s[i] for i, wi in enumerate(w))
    return [wi * s[i] / v if v > 0 else 0 for i, wi in enumerate(w)]


def weight_for(c, p):                                      # engine.js cryptoWeightFor
    t = 1 - c; w = [c, t * p["ss"], t * (1 - p["ss"])]
    cov = cov_from([p["ev"], p["sv"], p["bv"]],
                   [[1, p["ces"], p["ceb"]], [p["ces"], 1, p["csb"]], [p["ceb"], p["csb"], 1]])
    return w, port_vol(w, cov), risk_contrib(w, cov)


def max_weight(p, cap=1.0):                                # engine.js maxCryptoWeight
    best, bv, c = 0.0, math.inf, 0.0
    while c <= cap + 1e-12:                                # 0.001 격자로 최소 변동성 지점
        v = weight_for(c, p)[1]
        if v < bv: bv, best = v, c
        c += 0.001
    if bv > p["tgt"]: return None, bv                       # 최소 변동성조차 목표 초과
    if weight_for(cap, p)[1] <= p["tgt"]: return cap, bv
    lo, hi = best, cap
    for _ in range(60):                                    # 이분법 60회
        m = (lo + hi) / 2
        if weight_for(m, p)[1] <= p["tgt"]: lo = m
        else: hi = m
    return lo, bv


BASE = dict(tgt=0.12, ev=0.62, sv=0.16, bv=0.06, ss=0.60, ces=0.30, ceb=0.05, csb=0.10)
c, minv = max_weight(BASE)
print(f"목표 12%: 가장 큰 ETF 비중 {c:.1%}, ETF 없는 변동성 {weight_for(0, BASE)[1]:.1%}, "
      f"그때 ETF 위험 기여 {weight_for(c, BASE)[2][0]:.0%}, 최소 변동성 {minv:.2%}")
print("ETF 비중 | 포트 변동성 | ETF 위험 기여")
for x in (0, 0.01, 0.02, 0.03, 0.05, 0.10, 0.20):
    _, v, rc = weight_for(x, BASE)
    print(f"{x:.0%} | {v:.1%}{' (목표 초과)' if v > BASE['tgt'] else ''} | {rc[0]:.0%}")

print("\n목표를 바꾸면")
for tgt in (0.08, 0.10, 0.11, 0.12, 0.14, 0.16):
    c, minv = max_weight({**BASE, "tgt": tgt})
    print(f"  목표 {tgt:.0%}: " + (f"최대 {c:.1%}" if c is not None else f"불가능(최소 변동성 {minv:.1%})"))

print("\nETF 변동성(가정)을 바꾸면(목표 12%)")
for ev in (0.20, 0.30, 0.45, 0.62, 0.80):
    c, _ = max_weight({**BASE, "ev": ev})
    print(f"  ETF 변동성 {ev:.0%}: 최대 {c:.1%}, 그때 위험 기여 {weight_for(c, {**BASE, 'ev': ev})[2][0]:.0%}")
