# ch06_month_end_overlay.py - 월말에만 판단하는 추세 덮개를 합성 경로 두 개에 씌워 본다
# 합성 자료(난수 씨앗 6)다. 실제 시장 성과가 아니다. 표준 라이브러리만 쓴다.
import math
import random

DAYS, MONTH = 252 * 8, 21          # 8년, 한 달 = 21거래일
LOOK, CUT, COST = 10, 0.5, 0.001   # 월말 값이 최근 10개 월말 평균 아래면 다음 한 달 주식 절반, 편도 0.1%


def make_path(kind, seed=6):
    """평소엔 연 8% 안팎으로 오르다가 4년째에 하락 한 번. kind: 'crash'(23거래일) 또는 'slow'(1년 반)"""
    rnd = random.Random(seed)
    start = 252 * 4 + 5            # 하락 시작일(월말 바로 뒤)
    length, total = (23, -0.35) if kind == "crash" else (378, -0.45)
    r = []
    for t in range(DAYS):
        mu = 0.08 / 252
        if start <= t < start + length:
            mu = math.log(1 + total) / length
        elif start + length <= t < start + length + 120:
            mu = 0.30 / 252        # 하락 뒤 넉 달 반등
        r.append(math.expm1(mu + rnd.gauss(0, 0.012)))
    return r


def run(r, overlay):
    v, w, vals, month_ends, trades, ws = 1.0, 1.0, [1.0], [], 0, []
    for t, x in enumerate(r):
        ws.append(w)
        v *= 1 + w * x             # 주식 몫 w, 나머지 현금(수익 0)
        vals.append(v)
        if (t + 1) % MONTH == 0:   # 월말: 이번 달 값으로 다음 달 비중을 정한다
            month_ends.append(hold_val[t + 1])     # 신호는 주식 지수(보유 경로)의 월말 값
            if overlay and len(month_ends) >= LOOK:
                new = CUT if month_ends[-1] < sum(month_ends[-LOOK:]) / LOOK else 1.0
                if new != w:
                    v -= v * abs(new - w) * COST; trades += 1; w = new
    peak, mdd = vals[0], 0.0
    for x in vals:
        peak = max(peak, x); mdd = min(mdd, x / peak - 1)
    ann = vals[-1] ** (252 / len(r)) - 1
    return mdd, ann, trades, ws


for kind, label in (("crash", "23거래일 급락"), ("slow", "1년 반 하락")):
    r = make_path(kind)
    hold_val = [1.0]
    for x in r: hold_val.append(hold_val[-1] * (1 + x))
    m0, a0, _, _ = run(r, False)
    m1, a1, n1, ws = run(r, True)
    s, L = 252 * 4 + 5, (23 if kind == "crash" else 378)
    print(f"[{label}] 보유: 최대낙폭 {m0:.1%}, 연수익 {a0:.1%} | 덮개: 최대낙폭 {m1:.1%}, 연수익 {a1:.1%}, 비중 변경 {n1}회")
    print(f"  하락 시작일 {s}일째는 {s // MONTH}번째 월말 뒤 {s % MONTH}거래일, "
          f"하락 길이 {L}거래일")
    print(f"  덮개의 주식 비중: 하락 첫날 {ws[s]:.0%}, 하락 마지막 날 {ws[s + L - 1]:.0%}, "
          f"하락 중 절반이던 날 {sum(w < 1 for w in ws[s:s + L])}/{L}일")
    print(f"  보험료(연수익 차) {(a0 - a1) * 100:+.1f}%p, 보장(낙폭 감소율) {max(0.0, (m0 - m1) / m0):.0%}")
