"""14장: 사이트 엔진(engine/engine.js)의 simulateRebalance 를 node 로 직접 돌리고, 같은 규칙의 파이썬판과 값을 맞춘다.

파이썬판은 거래한 달을 기록하므로 '분기별' 방식이 달력의 3·6·9·12월과 맞는지, 회전율이 한 쪽 기준인지 본다.
수익률은 합성 자료(난수 씨앗 7)다. 실제 시장 숫자가 아니다.
"""
import json
import os
import random
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch14/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ENGINE = (Path(os.environ["ETF_SITE"]) / "engine" / "engine.js").resolve().as_uri()

rnd = random.Random(7)
T = 24
rets = [[rnd.gauss(0.008, 0.045) for _ in range(T)],     # 주식처럼 흔들리는 칸
        [rnd.gauss(0.003, 0.012) for _ in range(T)],     # 채권처럼 덜 흔들리는 칸
        [rnd.gauss(0.004, 0.035) for _ in range(T)]]     # 금처럼 따로 노는 칸
target = [0.6, 0.3, 0.1]


def node_run(mode, band=0.05, cost=10):
    js = (f"import {{ simulateRebalance }} from '{ENGINE}';"
          f"const r = simulateRebalance({json.dumps(rets)}, {json.dumps(target)}, "
          f"{{ mode: '{mode}', band: {band}, costBps: {cost} }});"
          "console.log(JSON.stringify({ end: r.end, turn: r.turnoverPerYear, trades: r.trades, mdd: r.mdd }));")
    out = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def py_run(mode, band=0.05, cost=10, start_month=1):
    """engine.js 48~66행을 줄 단위로 옮긴 것. 거래한 달(달력 월)을 함께 돌려준다."""
    hold, V, turnover, months = list(target), 1.0, 0.0, []
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold)
        w = [h / V for h in hold]
        m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w))))
        if due:
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2   # 매수 = 매도 금액(한 쪽)
            c = traded * 2 * cost / 1e4
            V -= c
            hold = [wi * V for wi in target]
            turnover += traded / (V + c)
            months.append((start_month - 1 + t) % 12 + 1)
    return {"end": V, "turn": turnover / (T / 12), "trades": len(months)}, months


print("== 1. node(engine.js) 와 파이썬판 비교")
for mode in ("quarterly", "band", "monthly", "annual"):
    a = node_run(mode)
    b, months = py_run(mode)
    same = abs(a["end"] - b["end"]) < 1e-12 and abs(a["turn"] - b["turn"]) < 1e-12 and a["trades"] == b["trades"]
    print(f"{mode:<9} node 끝값 {a['end']:.6f} 회전 {a['turn']:.4f} 거래 {a['trades']:>2} | "
          f"python {b['end']:.6f} {b['turn']:.4f} {b['trades']:>2}  {'같음' if same else '다름'}")

print("\n== 2. '분기별' 방식이 거래하는 달력 월(공통 구간 첫 달에 따라)")
for label, start in [("2022-01 시작(처방 A·D 화면)", 1), ("2023-07 시작(처방 B·C 화면)", 7), ("2023-08 시작(가정)", 8)]:
    _, months = py_run("quarterly", start_month=start)
    print(f"{label:<22} -> {sorted(set(months))}")

print("\n== 3. 회전율의 기준: 화면은 한 쪽(매수=매도 금액의 절반 합), 책 시험 엔진은 두 쪽 합")
q, _ = py_run("quarterly")
print(f"합성 자료 분기별: 화면 방식 연 {q['turn']:.1%} -> 두 쪽 합으로 바꾸면 연 {2 * q['turn']:.1%}")
