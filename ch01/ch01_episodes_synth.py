"""1장 직접 해 볼 것 1: 낙폭 에피소드와 '월말' 착시 (합성 자료, 표준 라이브러리만).
가격은 난수 씨앗을 고정해 만든 가상 경로다. 실제 ETF 성과가 아니다."""
import math
import random


def make_path(seed=3, years=7, crash_at=1010, crash_len=23):
    """1년 252거래일. crash_at 번째 날부터 crash_len 거래일 급락, 이어 30거래일 반등."""
    rnd = random.Random(seed)
    c, x = [], 100.0
    for i in range(252 * years):
        mu, sd = 0.0004, 0.007
        if crash_at <= i < crash_at + crash_len:
            mu, sd = -0.30 / crash_len, 0.02
        elif crash_at + crash_len <= i < crash_at + crash_len + 30:
            mu = 0.009
        x *= math.exp(rnd.gauss(mu, sd))
        c.append(x)
    return c


def drawdown(c):
    peak, dd = c[0], []
    for v in c:
        peak = max(peak, v)
        dd.append(v / peak - 1)
    return dd


def episodes(close, k=5):
    """derive_etf.py 의 episodes 를 리스트로 옮긴 것(날수 = 행의 수 = 거래일)."""
    dd, eps, i, n = drawdown(close), [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s = i - 1
            j = i
            while j < n and dd[j] < 0:
                j += 1
            t = min(range(i, j), key=lambda m: dd[m])
            eps.append({"depth": dd[t], "to_trough_days": t - s,
                        "recovery_days": (j - t) if j < n else None,
                        "days_under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    eps.sort(key=lambda e: e["depth"])
    return eps[:k]


def month_end(c, phase, step=21):
    """phase 번째 날부터 21거래일마다 한 점만 남긴다(월말 값 흉내)."""
    return c[phase::step]


def gaps(c):
    """월말 점의 위치(phase 0~20)를 모두 바꿔 가며 '월말 낙폭 - 일 낙폭'(%p)을 잰다."""
    d = min(drawdown(c))
    g = [(min(drawdown(month_end(c, ph))) - d) * 100 for ph in range(21)]
    return d, min(g), sum(g) / len(g), max(g)


def fmt(x):
    return "회복 전" if x is None else str(x)


path = make_path()
d, lo, avg, hi = gaps(path)
print(f"일 단위 최대낙폭 {d:.1%}")
print(f"월말 점 위치 21가지: 월말이 얕은 정도 최소 {lo:.1f}%p, 평균 {avg:.1f}%p, 최대 {hi:.1f}%p")
print("순위  깊이   바닥까지 회복까지 물속")
for r, e in enumerate(episodes(path), 1):
    print(f"{r:>3} {e['depth']:7.1%} {e['to_trough_days']:7d} {fmt(e['recovery_days']):>8} {e['days_under']:5d}")

print("\n급락 길이별(같은 씨앗) 월말이 얕은 정도: 최소/평균/최대 %p")
for L in (5, 23, 60, 120):
    d, lo, avg, hi = gaps(make_path(crash_len=L))
    print(f"급락 {L:>3}거래일: 일 {d:6.1%}  {lo:4.1f} / {avg:4.1f} / {hi:4.1f}")

print("\n낙폭을 되찾는 데 필요한 상승률")
for x in (-0.10, -0.20, -0.25, -0.36, -0.47, -0.50):
    print(f"{x:5.0%} -> +{1 / (1 + x) - 1:.1%}")
