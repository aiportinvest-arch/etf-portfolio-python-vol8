"""16장: 국면 보기 화면의 통계(data/etf/regime_outlook.json)에서 검정이 모두 몇 개인지 세고,
'신호'가 우연히 나올 만한 수와 견준다. 끝으로 겹치는 표본을 유효 표본으로 줄이는 식(neff = n // h)을 합성 숫자로 본다.
"""
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
RO = json.loads((SITE / "data" / "etf" / "regime_outlook.json").read_text(encoding="utf-8"))
H = RO["horizon_trading_days"]
print("자료 기준일", RO["asof"], "/ 기간 키와 거래일:", H, "/ 걸어가며 검증 기간:", RO["walkforward_trading_days"], "거래일")


def p_two(z):
    """정규분포 양쪽 p값."""
    return math.erfc(abs(z) / math.sqrt(2))


print("\n== 1. 자산 x 기간 x 국면 검정 수와 |z| >= 1.96 '신호' 수")
tests = []
for a, o in RO["assets"].items():
    for hk, st in o["stats"].items():
        for L, s in st.items():
            if s.get("n"):
                tests.append((a, int(H[hk]), L, s["n"], s["neff"], s["up"], s["base"], s["z"], s["signal"]))
sig = [t for t in tests if t[8]]
print(f"검정 {len(tests)}개, 신호 {len(sig)}개, 효과가 없어도 5%면 평균 {0.05 * len(tests):.1f}개")
for a, h, L, n, ne, up, base, z, _ in sorted(sig, key=lambda t: -abs(t[7]))[:8]:
    print(f"  {a:<11} h={h:>2} {L:<12} n={n:>4} neff={ne:>3} 상승 {up:.3f} 전체 {base:.3f} z={z:+.2f} p={p_two(z):.4f}")

print("\n== 2. 같은 묶음을 Holm 으로 보정하면")
ps = sorted(p_two(t[7]) for t in tests)
m, run, kept = len(ps), 0.0, 0
for r, p in enumerate(ps):
    run = max(run, min(1.0, (m - r) * p))
    kept += run < 0.05
print(f"보정 뒤 5% 안에 남는 검정: {kept}개 (가장 작은 원래 p {ps[0]:.5f}, 보정 {min(1.0, m * ps[0]):.4f})")

print("\n== 3. 걸어가며 검증(21거래일)의 결과")
for a, o in RO["assets"].items():
    w = o["wf"]
    print(f"  {a:<11} n={w['n']:>4} neff={w['neff']:>3} 적중 {w['acc']:.3f} 기준선 {w['accB']:.3f} z={w['z']:+.2f} 신호={w['signal']}")

print("\n== 4. 겹치는 표본: 상승 비율 0.62 대 전체 0.55, 표본 n 개를 h 거래일 수익률로 셀 때")
up, p0 = 0.62, 0.55
for n in (600, 6000):
    for h in (1, 5, 21, 63):
        neff = max(1, n // h)
        z = (up - p0) / math.sqrt(p0 * (1 - p0) / neff)
        print(f"  n={n:>4} h={h:>2}: 유효 표본 {neff:>4}, z = {z:.2f}  {'신호' if abs(z) >= 1.96 else '신호 아님'}")
