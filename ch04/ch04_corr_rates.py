# ch04_corr_rates.py - 사이트가 저장한 상관 행렬·금리 민감도·위험 통계를 읽어 화면 숫자와 맞춘다
# 읽는 자료: ETF_SITE/data/etf/corr.json, risk.json, ETF_SITE/data/bond/curve.json
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 환경변수가 없습니다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda *p: json.load(open(SITE.joinpath("data", *p), encoding="utf-8"))
C, RISK, CURVE = load("etf", "corr.json"), load("etf", "risk.json"), load("bond", "curve.json")

# 1) 상관 화면(corr.html)의 두 숫자: 위쪽 삼각형의 평균과 최솟값
names = C["assets"]
for key, label in (("m90", "63거래일"), ("m365", "252거래일")):
    m = C[key]
    pairs = [(m[i][j], names[i], names[j]) for i in range(len(names))
             for j in range(i + 1, len(names)) if m[i][j] is not None]
    avg = sum(p[0] for p in pairs) / len(pairs)
    lo = min(pairs)
    print(f"[{label}] 쌍 {len(pairs)}개, 평균 {avg:.2f}, 가장 낮은 쌍 {lo[0]:.2f} ({lo[1]}-{lo[2]})")

ix = {a: k for k, a in enumerate(names)}
print("\n252거래일 상관(63거래일 값)")
for a, b in [("TIGERUS500", "KODEXNQ100"), ("KODEX200", "TIGER200"), ("KODEX200", "KODEXUSD"),
             ("KODEX200", "KODEXGOLD"), ("KODEX200", "KTB10"), ("TIGERUS500", "KODEXUSD")]:
    print(f"  {a}-{b}: {C['m365'][ix[a]][ix[b]]:+.2f} ({C['m90'][ix[a]][ix[b]]:+.2f})")

# 2) 금리 충격 화면(bnd_rate_shock.html): 가격 대용 변화 = -D x dy (볼록성 없이)
print("\n만기 | 듀레이션 | +100bp | 63거래일 최대 상승 | 그때 가격 대용 | 날짜")
for x in CURVE["tenors"]:
    d, ch = CURVE["duration"][str(x)], CURVE["change"][str(x)]
    rise = ch["worst_rise63_bp"]
    print(f"{x}Y | {d} | {-d * 0.01:+.1%} | +{rise:.0f}bp | {-d * rise / 1e4:+.1%} | {ch['worst_rise63_date']}")

# 3) 크로스자산 포트폴리오 화면(portfolio.html)의 기본값을 그대로 다시 계산
pool = C["assets_all"]
picks = [("KODEX200", 0.03), ("TIGERUS500", 0.015), ("KODEXNQ100", 0.005)]
w = [p[1] for p in picks] + [0.55, 0.40]
vols = [RISK["assets"][a]["vol365"] for a, _ in picks] + [0.16, 0.06]
n = len(picks)


def corr(i, j):
    if i == j:
        return 1.0
    if i < n and j < n:
        return C["m365_all"][pool.index(picks[i][0])][pool.index(picks[j][0])]
    if i < n or j < n:
        return 0.3 if (i == n or j == n) else 0.05   # ETF-주식 0.3, ETF-채권 0.05
    return 0.1                                       # 주식-채권 0.1


k = len(w)
cov = [[vols[i] * vols[j] * corr(i, j) for j in range(k)] for i in range(k)]
s = [sum(w[j] * cov[i][j] for j in range(k)) for i in range(k)]
var = sum(w[i] * s[i] for i in range(k))
rc = [w[i] * s[i] / var for i in range(k)]
stress = sum(wt * RISK["assets"][a]["worst_week"] for a, wt in picks)
print("\n포트폴리오 기본값: ETF 비중 {:.1%}, 변동성 {:.1%}, ETF 위험 기여 {:.0%}".format(
    sum(w[:n]), math.sqrt(var), sum(rc[:n])))
for (lab, r) in zip([a for a, _ in picks] + ["주식", "채권"], rc):
    print(f"  위험 비중 {lab}: {r:.0%}")
print(f"  스트레스(1억 원): {1e8 * stress:,.0f}원, ETF 변동성(252일) " +
      ", ".join(f"{a} {RISK['assets'][a]['vol365']:.0%}" for a, _ in picks))
