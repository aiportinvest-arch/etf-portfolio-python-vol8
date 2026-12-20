"""1장 직접 해 볼 것 2: 사이트가 공개한 낙폭 파일을 화면과 같은 규칙으로 다시 읽는다.
읽는 파일: data/etf/risk.json, drawdowns.json, underwater.json (가격 없는 파생 통계)."""
import json
import os
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("환경변수 ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
D = Path(os.environ["ETF_SITE"]) / "data" / "etf"
load = lambda n: json.loads((D / f"{n}.json").read_text(encoding="utf-8"))
risk, dd, uw = load("risk"), load("drawdowns"), load("underwater")
print("자료 기준일", risk["asof"], "/ 자산 수", len(risk["assets"]))


def quantile(a, q):  # engine/engine.js 의 quantile 과 같은 선형 보간
    s = sorted(a)
    p = (len(s) - 1) * q
    i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


for k in ("KODEX200", "TIGERUS500", "KODEXNQ100"):
    A, E = risk["assets"][k], dd["assets"][k]
    k3 = max(e["days_under"] for e in E)  # drawdown.html 의 '최고점 아래 있는 가장 긴 시간'
    print(f"\n[{k}] 최대낙폭 {A['mdd']:.1%}  최고점 대비 {A['cur_dd']:.1%}  가장 긴 물속 {k3}거래일")
    for e in E:
        rec = e["recovery_days"] if e["recovery_days"] is not None else "아직 아님"
        print(f"  {e['peak']} -> {e['trough']} {e['depth']:6.1%}  바닥까지 {e['to_trough_days']:4d}  바닥에서 회복까지 {rec}  물속 {e['days_under']}")

# 회복 기간 분포: drawdown.html 과 같이 5대 에피소드 가운데 깊이 -30% 이하만, 칸은 달력일 -> 거래일 환산
ANN = 252
tdn = lambda n: max(1, round(n * ANN / 365))
eps = [e for k in dd["assets"] for e in dd["assets"][k] if e["depth"] <= -0.3]
rec = [e["recovery_days"] for e in eps if e["recovery_days"] is not None]
edges = [(0, 90), (90, 180), (180, 365), (365, 730), (730, 1460), (1460, None)]
labels = ["< 3m", "3-6m", "6-12m", "1-2y", "2-4y", "> 4y"]
print(f"\n-30% 이하 에피소드 {len(eps)}번, 회복 전 {1 - len(rec) / len(eps):.0%}, 회복한 것의 중앙값 {round(quantile(rec, 0.5))}거래일")
for (a, b), lab in zip(edges, labels):
    lo, hi = tdn(a), (10 ** 9 if b is None else tdn(b))
    n = sum(lo <= x < hi for x in rec)
    print(f"  {lab:>6} [{lo:>4}, {'끝' if b is None else hi:>4}) 거래일: {n / len(eps):4.0%}")

# 주 1점 수중 곡선의 바닥과 일 단위 최대낙폭 비교: 솎아 낸 점이 바닥을 놓치는가
print("\n주 1점 곡선이 일 단위 최대낙폭보다 얕게 보이는 자산(0.5%p 이상)")
miss = 0
for k, s in uw["series"].items():
    w = min(x for x in s if x is not None)
    gap = (w - risk["assets"][k]["mdd"]) * 100
    if gap >= 0.5:
        miss += 1
        print(f"  {k:<14} 일 {risk['assets'][k]['mdd']:6.1%}  주 1점 {w:6.1%}  차이 {gap:.1f}%p")
print(f"  {miss}개 / {len(uw['series'])}개, 주 1점 날짜 수 {len(uw['dates'])}")
