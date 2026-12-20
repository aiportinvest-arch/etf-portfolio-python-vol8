# ch05_frontier.py - 효율적 투자선 화면(frontier.html)의 무작위 조합 3,000개를 같은 난수로 다시 만든다
# 읽는 자료: ETF_SITE/data/etf/lab.json(상위 10종 최근 504거래일 지수열)
import json
import math
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 환경변수가 없습니다. 사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
LB = json.load(open(Path(os.environ["ETF_SITE"]) / "data" / "etf" / "lab.json", encoding="utf-8"))
ANN, U = 252, 0xFFFFFFFF                                # ETF 판은 연율화 252거래일


def imul(a, b):                                         # Math.imul: 32비트 곱의 아래 32비트
    return (a * b) & U


def rng(seed):                                          # engine2.js rng (mulberry32)
    a = seed & U
    def nxt():
        nonlocal a
        a = (a + 0x6D2B79F5) & U
        t = imul(a ^ (a >> 15), a | 1)
        t = (t ^ ((t + imul(t ^ (t >> 7), t | 61)) & U)) & U
        return ((t ^ (t >> 14)) & U) / 4294967296
    return nxt


def moments(R):                                         # engine2.js moments
    k, n = len(R), len(R[0]); m = [sum(r) / n for r in R]
    cov = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i, k):
            s = 0.0
            for t in range(n): s += (R[i][t] - m[i]) * (R[j][t] - m[j])
            cov[i][j] = cov[j][i] = s / (n - 1) * ANN
    return [x * ANN for x in m], cov


def port(w, mu, cov):                                   # engine2.js portStats
    v = sum(w[i] * w[j] * cov[i][j] for i in range(len(w)) for j in range(len(w)))
    r = sum(x * mu[i] for i, x in enumerate(w)); sd = math.sqrt(v)
    return r, sd, (r / sd if sd > 0 else 0)


def frontier(sel, per, end=0):
    """기간 per 거래일, end 거래일 전에 끝나는 창으로 최소 위험·최고 비율 조합을 찾는다"""
    R = []
    for k in sel:
        c = LB["assets"][k]["c"]; c = c[:len(c) - end] if end else c
        c = c[-per - 1:]; R.append([c[i + 1] / c[i] - 1 for i in range(len(c) - 1)])
    mu, cov = moments(R); g = rng(42); pts = []
    for _ in range(3000):
        e = [-math.log(1 - g()) for _ in sel]; t = sum(e); w = [x / t for x in e]
        pts.append((w, *port(w, mu, cov)))
    mv = min(pts, key=lambda p: p[2]); ms = max(pts, key=lambda p: p[3])
    return mv, ms


def rc(w, sel, per):                                    # engine.js riskContrib(최소 위험 조합)
    R = [[c[i + 1] / c[i] - 1 for i in range(len(c) - 1)] for c in (LB["assets"][k]["c"][-per - 1:] for k in sel)]
    cov = moments(R)[1]; s = [sum(w[j] * cov[i][j] for j in range(len(w))) for i in range(len(w))]
    v = sum(w[i] * s[i] for i in range(len(w))); return [w[i] * s[i] / v for i in range(len(w))]


SEL = ["KODEX200", "TIGERUS500", "KODEXGOLD", "KODEXUSD"]
fmt = lambda w: " / ".join(f"{x:.0%}" for x in w)
print("종목:", ", ".join(SEL), "| 지수열 길이:", {k: len(LB["assets"][k]["c"]) for k in SEL})
mv, ms = frontier(SEL, ANN)
print(f"최소 위험(1년): 비중 {fmt(mv[0])}, 수익 {mv[1]:+.1%}, 변동성 {mv[2]:.1%}, 비율 {mv[3]:.2f}")
print(f"  위험 기여 {fmt(rc(mv[0], SEL, ANN))}")
print(f"최고 비율(1년): 비중 {fmt(ms[0])}, 수익 {ms[1]:+.1%}, 변동성 {ms[2]:.1%}, 비율 {ms[3]:.2f}")

per2 = 2 * ANN                                          # frontier.html:35 의 조건 c.length > per + 1
ok = [k for k in SEL if len(LB["assets"][k]["c"]) > per2 + 1]
print(f"\n2년(={per2}거래일) 조건을 채운 종목: {ok if ok else '없음'} -> 두 개 미만이면 화면은 안내문만 낸다")

print("\n창의 끝을 옮기면(같은 252거래일 길이)")
for end in (0, 21, 63, 126, 189, 251):
    mv, ms = frontier(SEL, ANN, end)
    print(f"  {end:>3}거래일 전 끝: 최소 위험 {fmt(mv[0])} | 최고 비율 {fmt(ms[0])} (비율 {ms[3]:.2f})")
