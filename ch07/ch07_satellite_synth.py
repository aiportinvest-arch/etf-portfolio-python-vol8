"""7장: 합성 자료로 두 위성(매달 상위 3개 / 국면이 켜질 때만 분기 상위 2개)의 회전율과 수익을 비교한다.
실제 성과가 아니다. 표준 라이브러리만 쓴다. 추세 강도 rho 를 0 과 0.3 으로 바꿔 두 번 돌린다."""
import random
import statistics as st

N, T, COST = 27, 144, 0.001          # 후보 27개, 144개월, 편도 0.1%


def make(rho, seed=7):
    g = random.Random(seed)
    mkt, assets = [], [[] for _ in range(N)]
    for t in range(T):
        m = 0.007 + (rho * mkt[-1] if mkt else 0) + g.gauss(0, 0.04)     # rho > 0 이면 지난달을 조금 이어 받는다
        mkt.append(m)
        for i in range(N):
            assets[i].append(0.8 * m + g.gauss(0.0, 0.05))
    return mkt, assets


def mom(x, t, a, b):                  # t 시점까지의 a-b 수익(가장 최근 b 개월 제외)
    p = 1.0
    for k in range(t - a, t - b):
        p *= 1 + x[k]
    return p - 1


def stats(rets, turn):
    val, peak, mdd = 1.0, 1.0, 0.0
    for x in rets:
        val *= 1 + x
        peak = max(peak, val)
        mdd = min(mdd, val / peak - 1)
    yrs = len(rets) / 12
    return val ** (1 / yrs) - 1, turn / yrs, mdd


def run(mkt, assets, rule):
    hold, turn, on_months, rets = {}, 0.0, 0, []
    for t in range(12, T):
        if rule == "equal":
            w = {i: 1 / N for i in range(N)} if not hold else hold
        elif rule == "top3":
            sc = sorted(range(N), key=lambda i: -(mom(assets[i], t, 12, 1) + mom(assets[i], t, 6, 1)) / 2)
            w = {i: 1 / 3 for i in sc[:3]}
        else:                         # regime: 시장 10개월 평균 위 + 12개월 수익 > 0 일 때만
            lv = [1.0]
            for x in mkt[:t]:
                lv.append(lv[-1] * (1 + x))
            on = lv[-1] > st.mean(lv[-10:]) and mom(mkt, t, 12, 0) > 0
            on_months += on
            if t % 3 == 0 or not hold or on != bool(hold):
                basket = range(5)
                sc = sorted(basket, key=lambda i: -(mom(assets[i], t, 12, 1) + mom(assets[i], t, 6, 1)) / 2)
                w = {i: 0.5 for i in sc[:2]} if on else {}
            else:
                w = hold
        dw = sum(abs(w.get(i, 0) - hold.get(i, 0)) for i in set(w) | set(hold))
        turn += dw / 2 if rule != "equal" or hold else 0
        ret = sum(x * assets[i][t] for i, x in w.items())
        rets.append(ret - dw * COST)                    # 꺼진 달은 현금(수익 0)
        g = 1 + ret                   # 비중 표류
        hold = {i: x * (1 + assets[i][t]) / g for i, x in w.items()} if w else {}
    return rets, turn, on_months


for rho in (0.0, 0.3):
    mkt, assets = make(rho)
    print(f"[추세 강도 rho = {rho}] 시장 월평균 {st.mean(mkt):+.2%}, 월 변동 {st.stdev(mkt):.2%}")
    print("  위성 규칙                  | 위성만: 연수익 회전율 최대낙폭 | 코어 80+위성 20: 연수익 회전율 최대낙폭")
    for name, rule in (("균등(27개 사서 그대로)", "equal"), ("매달 상위 3개", "top3"), ("국면 켜질 때 분기 상위 2개", "regime")):
        rets, turn, on = run(mkt, assets, rule)
        a = stats(rets, turn)
        b = stats([0.8 * mkt[t] + 0.2 * x for t, x in zip(range(12, T), rets)], 0.2 * turn)
        print(f"  {name:<22} | {a[0]:+7.1%} {a[1]:6.2f} {a[2]:+7.1%}   | {b[0]:+7.1%} {b[1]:6.2f} {b[2]:+7.1%}")
    c = stats(mkt[12:], 0)
    print(f"  (코어만, 시장 지수 그대로)                                 | {c[0]:+7.1%} {c[1]:6.2f} {c[2]:+7.1%}")
    print(f"  국면 켜진 달: {on}/{T - 12} ({on / (T - 12):.0%})\n")
