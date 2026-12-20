"""16장: 사이트 엔진(engine/engine2.js)의 Holm 보정을 node 로 돌려 파이썬판과 맞추고,
연구 화면이 실제로 보정하는 묶음(요일·월 검정)과 책의 시험 장부 크기(N=239)에 같은 생각을 적용한다.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
ENGINE2 = (SITE / "engine" / "engine2.js").resolve().as_uri()


def holm_node(ps):
    js = (f"import {{ holm }} from '{ENGINE2}';"
          f"console.log(JSON.stringify(holm({json.dumps(ps)})));")
    out = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def holm_py(ps):
    """engine2.js 184~188행: 작은 p 부터 (m - r) 를 곱하고, 앞의 값보다 작아지지 않게 누적 최댓값을 지킨다."""
    idx = sorted((p, i) for i, p in enumerate(ps) if p is not None)
    m, out, run = len(idx), [None] * len(ps), 0.0
    for r, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p))
        out[i] = run
    return out


print("== 1. 합성 p값 일곱 개(하나는 값 없음)")
ps = [0.004, 0.011, 0.020, 0.030, 0.045, 0.200, None]
a, b = holm_node(ps), holm_py(ps)
print(f"{'원래 p':>8}{'node':>8}{'python':>8}  5%에서 남나")
for p, x, y in zip(ps, a, b):
    if p is None:
        print(f"{'없음':>8}{'null':>8}{'None':>8}")
        continue
    print(f"{p:>8.3f}{x:>8.3f}{y:>8.3f}  {'예' if x < 0.05 else '아니오'}")
print("node 와 python 이 같은가:", all((x is None and y is None) or abs(x - y) < 1e-15 for x, y in zip(a, b)))

print("\n== 2. 연구 화면의 묶음: 요일 검정 + 월 검정(data/etf/seasonality.json)")
S = json.loads((SITE / "data" / "etf" / "seasonality.json").read_text(encoding="utf-8"))
print("배치가 공개 파일에 적은 방법:", S["method"].split(";")[1].strip())
for k, v in S["assets"].items():
    allp = [x["p"] for x in v["dow"].values()] + [x["p"] for x in v["month"].values()]
    adj = holm_node(allp)
    live = [(d, p, q) for d, p, q in zip(list(v["dow"]) + [f"m{m}" for m in v["month"]], allp, adj) if p is not None]
    print(f"{k}: 값 있는 검정 {len(live)}개, 가장 작은 p {min(p for _, p, _ in live):.3f}, "
          f"보정 뒤 가장 작은 p {min(q for _, _, q in live):.3f}, 5% 안 {sum(q < 0.05 for _, _, q in live)}개")

print("\n== 3. 효과가 하나도 없는 시험 N 개를 5% 로 보면")
for n in (5, 12, 239):
    print(f"N = {n:>3}: 우연한 '통과' 평균 {0.05 * n:>5.2f}개, 하나 이상 나올 확률 {1 - 0.95 ** n:.4f}, "
          f"Bonferroni 문턱 {0.05 / n:.6f}")
k_star = next(k for k in range(240) if sum(math.comb(239, j) * 0.05 ** j * 0.95 ** (239 - j) for j in range(k + 1)) >= 0.95)
print(f"N = 239 에서 우연한 통과가 {k_star}개 이하일 확률이 처음으로 95% 를 넘는다")
