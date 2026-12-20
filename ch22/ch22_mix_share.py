"""22장: 채권혼합형 ETF(MIX5050 = KODEX 200미국채혼합50)의 주식 몫을 월 수익률 회귀로 추정한다.
입력: ETF_SITE/data/etf/monthly.json (사이트가 쓰는 월 수익률, 원화)
설명 변수: K200TR(KODEX 200TR), UST10(KODEX 미국10년국채선물)"""
import json, os, sys
from pathlib import Path
import numpy as np

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없습니다. 사이트 소스가 없으면 ch22/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))
months, R = M["months"], M["returns"]
keys = ["MIX5050", "K200TR", "UST10"]
ok = [i for i in range(len(months)) if all(R[k][i] is not None for k in keys)]
y = np.array([R["MIX5050"][i] for i in ok])
X = np.array([[R["K200TR"][i], R["UST10"][i]] for i in ok])


def ols(y, X):
    A = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ b
    r2 = 1 - res.var() / y.var()
    return b, r2


b, r2 = ols(y, X)
print(f"자료: {months[ok[0]]}~{months[ok[-1]]}, {len(ok)}개월 (자료 기준월 {M['asof_month']})")
print(f"전체 기간: 주식(K200TR) 계수 {b[1]:.3f}, 미국채(UST10) 계수 {b[2]:.3f}, 상수 {b[0] * 100:+.3f}%/월, R^2 {r2:.3f}")

half = len(ok) // 2
for lab, sl in (("앞 절반", slice(0, half)), ("뒤 절반", slice(half, None))):
    bb, rr = ols(y[sl], X[sl])
    print(f"{lab} {months[ok[sl][0]]}~{months[ok[sl][-1]]}: 주식 계수 {bb[1]:.3f}, 미국채 계수 {bb[2]:.3f}, R^2 {rr:.3f}")

# 36개월 이동 창의 주식 계수: 몫이 일정한지 본다
win, betas = 36, []
for s in range(0, len(ok) - win + 1):
    bb, _ = ols(y[s:s + win], X[s:s + win])
    betas.append((months[ok[s + win - 1]], bb[1]))
vals = [v for _, v in betas]
print(f"36개월 이동 창 주식 계수: 최소 {min(vals):.3f}, 최대 {max(vals):.3f}, 마지막 창({betas[-1][0]}) {betas[-1][1]:.3f}")

vol = lambda a: a.std(ddof=1) * np.sqrt(12)
print(f"월 수익률 연율 변동성: MIX5050 {vol(y):.1%}, K200TR {vol(X[:, 0]):.1%}, UST10 {vol(X[:, 1]):.1%}")
print("\nD-2의 실질 위험 노출(장부상 위험자산 70% + 혼합형 25% x 주식 몫):")
for lab, share in (("이름대로 50%", 0.5), ("책의 추정 약 40%", 0.4), (f"이 회귀 {b[1]:.2f}", b[1])):
    print(f"  {lab:14s} -> {70 + 25 * share:5.1f}%")
