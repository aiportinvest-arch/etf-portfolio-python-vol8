"""3장 직접 해 볼 것 1: 깊이·길이·나쁜 날·CER 을 한 번에 잰다 (합성 자료, numpy).
주식형·채권형 가상 일 수익률(8년, 상관 rho)을 만들어 매일 비중을 되돌린다고 단순화했다. 실제 성과가 아니다."""
import numpy as np

ANN, YEARS, RHO = 252, 8, -0.2


def make_returns(seed=27, rho=RHO):
    rng = np.random.default_rng(seed)
    n = ANN * YEARS
    z1, z2 = rng.standard_normal(n), rng.standard_normal(n)
    z2 = rho * z1 + np.sqrt(1 - rho ** 2) * z2
    eq = 0.07 / ANN + 0.17 / np.sqrt(ANN) * z1
    bd = 0.03 / ANN + 0.05 / np.sqrt(ANN) * z2
    eq[900:930] -= 0.006                      # 30거래일 급락 구간을 하나 넣는다
    bd[1300:1550] -= 0.0006                   # 채권이 오래 미끄러지는 구간
    return eq, bd


def measures(r):
    nav = np.concatenate([[1.0], np.cumprod(1 + r)])
    dd = nav / np.maximum.accumulate(nav) - 1
    m = nav[::21]                                       # 21거래일마다 한 점 = 월말 흉내
    mdd_m = (m / np.maximum.accumulate(m) - 1).min()
    under = longest = 0                                 # engine2.js metrics 의 longestUnderDays
    pk = 1.0
    for v in nav:
        if v >= pk:
            pk, under = v, 0
        else:
            under += 1
            longest = max(longest, under)
    q95 = np.quantile(r, 0.05)                          # derive_etf.py 의 var95·cvar95
    cvar = r[r <= q95].mean()
    mr = m[1:] / m[:-1] - 1                             # engine_v2.py window_metrics 의 CER
    cer = (mr.mean() - 1.5 * mr.var(ddof=1)) * 12
    ann = nav[-1] ** (ANN / len(r)) - 1
    return ann, dd.min(), mdd_m, longest, q95, cvar, cer


def table(rho):
    eq, bd = make_returns(rho=rho)
    print(f"상관 {rho:+.1f}")
    print("주식 비중  연수익  일MDD   월말MDD  최장수중  VaR95   CVaR95   CER")
    for w in (1.0, 0.8, 0.7, 0.5):
        a, d, m, L, v, c, cer = measures(w * eq + (1 - w) * bd)
        print(f"  {w:4.0%}   {a:6.1%} {d:7.1%} {m:7.1%} {L:7d}  {v:7.2%} {c:7.2%} {cer:6.1%}")


table(RHO)
print()
table(0.3)

# 보험의 말: 주식 80% 를 기준으로 70%·50% 로 줄였을 때 보험료(CER 차)와 보장(낙폭 감소율)
eq, bd = make_returns()
base = measures(0.8 * eq + 0.2 * bd)
print("\n기준 주식 80% 대비      보험료(CER 차, %p)  보장(1 - 낙폭비)")
for w in (0.7, 0.5):
    x = measures(w * eq + (1 - w) * bd)
    print(f"  주식 {w:.0%}로 줄이면   {(base[6] - x[6]) * 100:+6.2f}          {1 - x[1] / base[1]:6.1%}")
