# ch05_rebalance.py - 리밸런싱 화면(rebalance.html)을 파이썬으로 다시 돌리고 node 로 엔진 원본과 대조한다
# 읽는 자료: ETF_SITE/data/etf/monthly.json(월 수익률), ETF_SITE/engine/engine.js(대조용, node 가 있을 때)
import json
import os
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 환경변수가 없습니다. 사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.load(open(SITE / "data" / "etf" / "monthly.json", encoding="utf-8"))


def path_stats(values, ppy=12):                       # engine.js pathStats
    r = [values[i + 1] / values[i] - 1 for i in range(len(values) - 1)]
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    yrs = len(r) / ppy
    return {"end": values[-1], "cagr": (values[-1] / values[0]) ** (1 / yrs) - 1,
            "vol": statistics.stdev(r) * ppy ** 0.5, "mdd": mdd}


def simulate(rets, target, mode="quarterly", band=0.05, cost_bps=10):   # engine.js simulateRebalance
    T = len(rets[0]); hold = list(target); values = [1.0]; turnover = 0.0; trades = 0
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold); w = [h / V for h in hold]; m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w))))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2
            cost = traded * 2 * cost_bps / 1e4
            V -= cost; hold = [wi * V for wi in target]; turnover += traded / (V + cost); trades += 1
        values.append(V)
    return {**path_stats(values), "turn": turnover / (T / 12), "trades": trades}


def window(names):                                    # engine.js commonWindow: 모두 값이 있는 끝 구간
    s = len(M["months"])
    for t in range(len(M["months"]) - 1, -1, -1):
        if all(M["returns"][k][t] is not None for k in names): s = t
        else: break
    return s


# 화면 기본값은 밴드 ±10%p, 책 처방 단추를 누르면 밴드 ±5%p 로 바뀐다(rebalance.html:11, 46)
BAND = {"화면 기본값": 0.10, "책 처방 C": 0.05}
CASES = {"화면 기본값": [("KODEX200", 50), ("TIGERUS500", 30), ("KODEXNQ100", 20)],
         "책 처방 C": [("TIGERUS500", 20), ("TIGERDIV", 10), ("K200TR", 10), ("KTB10", 20), ("UST30H", 10),
                     ("GOLDKRX", 10), ("REITKR", 5), ("CD91", 10), ("KTB3", 5)]}
MODES = ["none", "monthly", "quarterly", "annual", "band"]
py_end = {}
for name, picks in CASES.items():
    names = [a for a, _ in picks]; tw = sum(w for _, w in picks); target = [w / tw for _, w in picks]
    s0 = window(names); rets = [M["returns"][k][s0:] for k in names]
    print(f"== {name}: {M['months'][s0]}~{M['months'][-1]} ({len(rets[0])}개월), 편도 10bp, 밴드 ±{BAND[name]:.0%}p")
    print("방식 | 1당 끝값 | 연수익 | 변동성 | 최대낙폭(월말) | 연 회전율 | 거래")
    for mode in MODES:
        r = simulate(rets, target, mode, band=BAND[name])
        py_end[(name, mode)] = r["end"]
        print(f"{mode} | {r['end']:.2f}x | {r['cagr']:+.1%} | {r['vol']:.0%} | {r['mdd']:+.0%} | {r['turn']:.0%} | {r['trades']}")
    print()

# node 가 있으면 사이트 엔진 원본(engine.js)으로 같은 계산을 돌려 끝값을 대조한다
if shutil.which("node"):
    eng = (SITE / "engine" / "engine.js").resolve().as_uri()
    js = (f"import * as E from '{eng}'; import fs from 'fs';"
          "const M=JSON.parse(fs.readFileSync(process.argv[1],'utf8')), C=JSON.parse(process.argv[2]), B=JSON.parse(process.argv[3]), out={};"
          "for (const [n,p] of Object.entries(C)) { const s=p.map(([a])=>M.returns[a]), s0=E.commonWindow(s), tw=p.reduce((x,[,w])=>x+w,0);"
          " for (const m of ['none','monthly','quarterly','annual','band']) out[n+'|'+m]=E.simulateRebalance(s.map(r=>r.slice(s0)), p.map(([,w])=>w/tw), {mode:m, band:B[n], costBps:10}).end; }"
          "console.log(JSON.stringify(out));")
    res = subprocess.run(["node", "--input-type=module", "-e", js, str(SITE / "data" / "etf" / "monthly.json"),
                          json.dumps(CASES, ensure_ascii=False), json.dumps(BAND, ensure_ascii=False)], capture_output=True, text=True, encoding="utf-8")
    js_end = json.loads(res.stdout)
    gap = max(abs(js_end[f"{n}|{m}"] - py_end[(n, m)]) for n, m in py_end)
    print(f"node engine.js 대조: {len(js_end)}개 끝값, 최대 차이 {gap:.1e}")
else:
    print("node 가 없어 engine.js 대조는 건너뜀")
