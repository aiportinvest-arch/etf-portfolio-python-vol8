"""11장: 리밸런싱 화면의 기간(commonWindow)과 다섯 방식 표(simulateRebalance)를 파이썬으로 다시 한다.

읽는 파일(사이트 소스 루트 기준): data/etf/monthly.json, engine/engine.js. 환경변수 ETF_SITE 가 필요하다.
"""
import json, os, subprocess, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없다. 사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data/etf/monthly.json").read_text(encoding="utf-8"))
months, R = M["months"], M["returns"]
SETS = {
    "B": [("TIGERUS500", 30), ("MSCIDM", 10), ("K200TR", 10), ("TIGERDIV", 10),
          ("KODEXNQ100", 15), ("KTB10", 15), ("GOLDKRX", 10)],
    "B (TIGERDIV 대신 TIGERUS500 40)": [("TIGERUS500", 40), ("MSCIDM", 10), ("K200TR", 10),
                                     ("KODEXNQ100", 15), ("KTB10", 15), ("GOLDKRX", 10)],
    "A": [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20), ("KTB10", 12),
          ("GOLDKRX", 8), ("TIGERSEMI", 10)],
}


def common_window(series):
    """engine.js 85~89행: 뒤에서부터 모든 종목에 값이 있는 동안만 시작점을 당긴다."""
    s = len(series[0])
    for t in range(len(series[0]) - 1, -1, -1):
        if all(x[t] is not None for x in series):
            s = t
        else:
            break
    return s


def simulate(rets, target, mode, band=0.05, cost_bps=10):
    """engine.js 48~66행: 월 수익률로 굴리고, 정해진 달(또는 밴드 이탈)에 목표로 되돌린다."""
    hold, values, turnover = list(target), [1.0], 0.0
    T = len(rets[0])
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold)
        w = [h / V for h in hold]
        m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - ti) > band for wi, ti in zip(w, target))))
        if due:
            traded = sum(abs(h - ti * V) for h, ti in zip(hold, target)) / 2
            cost = traded * 2 * cost_bps / 1e4
            V -= cost
            hold = [ti * V for ti in target]
            turnover += traded / (V + cost)
        values.append(V)
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    r = [values[i + 1] / values[i] - 1 for i in range(T)]
    mu = sum(r) / T
    vol = (sum((x - mu) ** 2 for x in r) / (T - 1)) ** 0.5 * 12 ** 0.5
    return {"end": values[-1], "cagr": values[-1] ** (12 / T) - 1, "vol": vol, "mdd": mdd, "turn": turnover / (T / 12)}


MODES = [("none", "리밸런싱 안 함"), ("monthly", "월별"), ("quarterly", "분기별"), ("annual", "연별"), ("band", "밴드 ±5%p")]
print("자료:", months[0], "~", months[-1], f"({len(months)}개월)")
ends = {}
for name, picks in SETS.items():
    series = [R[a] for a, _ in picks]
    first = {a: months[next(i for i, x in enumerate(R[a]) if x is not None)] for a, _ in picks}
    s0 = common_window(series)
    tot = sum(w for _, w in picks)
    target = [w / tot for _, w in picks]
    rets = [x[s0:] for x in series]
    print(f"\n== {name}: 공용 데이터 기간 {months[s0]}부터 {months[-1]} ({len(months) - s0}개월)")
    print("   종목별 첫 달:", ", ".join(f"{a} {m}" for a, m in sorted(first.items(), key=lambda kv: kv[1])))
    for mode, label in MODES:
        x = simulate(rets, target, mode)
        ends[(name, mode)] = x["end"]
        print(f"   {label:<10} {x['end']:.2f}x  연 {x['cagr']:+.1%}  변동성 {x['vol']:.0%}"
              f"  최대 낙폭 {x['mdd']:.0%}  회전율 {x['turn']:.0%}")
    print(f"   밴드는 안 한 경우보다 {ends[(name, 'band')] / ends[(name, 'none')] - 1:+.0%}")

js = ("const E = await import(process.argv[1]); const fs = await import('node:fs');"
      "const M = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const p = JSON.parse(process.argv[3]);"
      "const tw = p.reduce((s, x) => s + x[1], 0), series = p.map(x => M.returns[x[0]]), s0 = E.commonWindow(series);"
      "const rets = series.map(r => r.slice(s0)), tg = p.map(x => x[1] / tw);"
      "console.log(JSON.stringify({s0, ends: ['none','monthly','quarterly','annual','band'].map(m => E.simulateRebalance(rets, tg, {band: 0.05, costBps: 10, mode: m}).end)}));")
print("\n== node 엔진과 비교")
for name, picks in SETS.items():
    try:
        out = subprocess.run(["node", "--input-type=module", "-e", js, (SITE / "engine/engine.js").as_uri(),
                              str(SITE / "data/etf/monthly.json"), json.dumps(picks)],
                             capture_output=True, text=True, check=True)
        e = json.loads(out.stdout)
        d = max(abs(a - ends[(name, m)]) for a, (m, _) in zip(e["ends"], MODES))
        print(f"{name}: 시작 {months[e['s0']]}, 끝 금액 최대 차이 {d:.1e}")
    except (OSError, subprocess.CalledProcessError) as ex:
        print(name, "node 실행 실패:", ex)
