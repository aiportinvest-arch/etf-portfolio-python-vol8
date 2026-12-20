"""9장: 리밸런싱 화면(app/rebalance.html)이 쓰는 simulateRebalance(engine/engine.js)를 파이썬으로 옮겨
사이트의 월 수익률(data/etf/monthly.json)로 다섯 방식을 다시 계산하고, node 가 있으면 자바스크립트 엔진과 값을 맞춰 본다.
환경변수 ETF_SITE = 사이트 소스 루트(app/, engine/, data/ 를 가진 폴더)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없습니다. 사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))


def common_window(series):                   # engine.js commonWindow: 모두 값이 있는 마지막 연속 구간의 시작
    s = len(series[0])
    for t in range(len(series[0]) - 1, -1, -1):
        if all(x[t] is not None for x in series):
            s = t
        else:
            break
    return s


def simulate(rets, target, mode, band=0.05, cost_bps=10):
    hold, values, turnover, trades = list(target), [1.0], 0.0, 0
    T = len(rets[0])
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold)
        w = [h / V for h in hold]
        m = t + 1
        due = mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0) \
            or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w)))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2      # 매수 = 매도 금액
            cost = traded * 2 * cost_bps / 1e4
            V -= cost
            hold = [wi * V for wi in target]
            turnover += traded / (V + cost)
            trades += 1
        values.append(V)
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    r = [values[k + 1] / values[k] - 1 for k in range(T)]
    mu = sum(r) / T
    vol = (sum((x - mu) ** 2 for x in r) / (T - 1)) ** 0.5 * 12 ** 0.5
    return {"end": values[-1], "cagr": values[-1] ** (12 / T) - 1, "vol": vol, "mdd": mdd, "turn": turnover / (T / 12), "trades": trades}


MODES = {"none": "안 함", "monthly": "월별", "quarterly": "분기별", "annual": "연별", "band": "밴드"}


def run(picks, band):
    names = [a for a, _ in picks]
    tw = sum(w for _, w in picks)
    target = [w / tw for _, w in picks]
    series = [M["returns"][a] for a in names]
    s0 = common_window(series)
    rets = [x[s0:] for x in series]
    print(f"\n{' '.join(f'{a} {w}' for a, w in picks)} | {M['months'][s0]}~{M['months'][-1]} ({len(rets[0])}개월), 편도 10bp, 밴드 ±{band * 100:.0f}%p")
    print("  방식     끝 배수  연수익  변동성  최대낙폭  연 회전율  거래 횟수")
    out = {}
    for m, lab in MODES.items():
        x = simulate(rets, target, m, band)
        out[m] = x["end"]
        print(f"  {lab:<6} {x['end']:6.2f}x {x['cagr']:+6.1%}  {x['vol']:5.0%}  {x['mdd']:+6.0%}  {x['turn']:7.0%}  {x['trades']:6d}")
    return names, target, s0, out


picks1 = [("KODEX200", 40), ("TIGERUS500", 40), ("KODEXGOLD", 20)]
picks2 = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20), ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)]   # 책 처방 A 버튼
r1 = run(picks1, 0.05)
r2 = run(picks2, 0.05)

node = shutil.which("node")
if node:
    eng = (SITE / "engine" / "engine.js").resolve().as_uri()
    for names, target, s0, out in (r1, r2):
        js = (f"import {{ simulateRebalance }} from '{eng}';"
              f"const M = {json.dumps({a: M['returns'][a][s0:] for a in names})};"
              f"const R = {json.dumps(names)}.map(a => M[a]);"
              f"console.log(JSON.stringify(['none','monthly','quarterly','annual','band'].map(m => simulateRebalance(R, {json.dumps(target)}, {{mode: m, band: 0.05, costBps: 10}}).end)));")
        ends = json.loads(subprocess.run([node, "--input-type=module", "-e", js], capture_output=True, text=True, check=True).stdout)
        gap = max(abs(a - b) for a, b in zip(ends, out.values()))
        print(f"node 엔진과 끝 배수 최대 차이({names[0]} 외): {gap:.2e}")
else:
    print("node 가 없어 자바스크립트 엔진 대조는 건너뜀")
