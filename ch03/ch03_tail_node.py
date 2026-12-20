"""3장 직접 해 볼 것 3: 여러 날 겹친 나쁜 구간(tail)을 파이썬으로 다시 짜고, 화면 엔진 engine2.js 를 node 로 불러 값을 맞춘다.
읽는 파일: data/etf/lab.json(창 첫날 = 100 인 지수열), data/etf/risk.json, engine/engine2.js"""
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("환경변수 ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
S = Path(os.environ["ETF_SITE"])
lab = json.loads((S / "data/etf/lab.json").read_text(encoding="utf-8"))
risk = json.loads((S / "data/etf/risk.json").read_text(encoding="utf-8"))
K, H, Q, ANN = "KODEX200", 21, 0.95, 252
c_all = lab["assets"][K]["c"]
dates = lab["dates"][lab["assets"][K]["start"]:]
c = c_all[-ANN - 1:-1]          # 화면(volcone.html)과 같은 표본: 마지막 날의 하루 전까지 최근 252개 값


def quantile(a, q):              # engine.js 의 선형 보간 분위수
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def tail(c, h, q):
    lr = [math.log(c[i + 1] / c[i]) for i in range(len(c) - 1)]
    s = [math.expm1(sum(lr[i - h + 1:i + 1])) for i in range(h - 1, len(lr))]
    v = quantile(s, 1 - q); bad = [x for x in s if x <= v]
    m, sd = statistics.mean(s), statistics.stdev(s)
    z = statistics.NormalDist().inv_cdf(1 - q)
    return {"n": len(s), "var": v, "cvar": statistics.mean(bad), "exceed": len(bad), "normalVar": m + sd * z, "worst": min(s)}


py = tail(c, H, Q)
print(f"{K}: 표본 {len(c)}개 값({dates[-ANN - 1]} ~ {dates[-2]}), {H}거래일 겹친 구간 {py['n']}개")
JS = """
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const [eng, labPath, k, h, q, ann] = process.argv.slice(1);
const X = await import(pathToFileURL(eng).href);
X.CFG.ann = +ann; X.CFG.wins = [5, 10, 21, 63, 126, 252];
const c = JSON.parse(readFileSync(labPath, "utf8")).assets[k].c;
const w = c.slice(-(+ann) - 1, -1);
const t = X.tail(w, +h, +q), cone = X.volCone(c).find(r => r.n === 21);
console.log(JSON.stringify({ tail: t, cone21: cone }));
"""
out = subprocess.run(["node", "--input-type=module", "-e", JS, str(S / "engine/engine2.js"), str(S / "data/etf/lab.json"),
                      K, str(H), str(Q), str(ANN)], capture_output=True, text=True, check=True)
js = json.loads(out.stdout)
print("항목        파이썬     engine2.js(node)")
for k in ("var", "cvar", "normalVar", "worst"):
    print(f"  {k:<9} {py[k]:8.2%}   {js['tail'][k]:8.2%}")
print(f"  초과 횟수  {py['exceed']} / {py['n']}   {js['tail']['exceed']} / {js['tail']['n']}")
print(f"  실제 VaR 대 정규 가정 VaR 의 비 {py['var'] / py['normalVar']:.2f}")
cn = js["cone21"]
print(f"\n변동성 원뿔 21거래일 줄: 5% {cn['q'][0]:.0%}, 50% {cn['q'][2]:.0%}, 95% {cn['q'][4]:.0%},"
      f" 현재 {cn['now']:.0%}, 현재보다 낮았던 비중 {cn['rank']:.0%}")

A = risk["assets"][K]
print(f"\n하루짜리 자(risk.json, 상장 이후 전 기간): VaR95 {A['var95']:.2%}, CVaR95 {A['cvar95']:.2%},"
      f" VaR99 {A['var99']:.2%}, 최악의 날 {A['worst_day']:.2%} ({A['worst_day_date']}), 최악의 주 {A['worst_week']:.2%}")
for h in (1, 5, 21, 63):
    t = tail(c, h, Q)
    print(f"  {h:>2}거래일 VaR95 {t['var']:7.1%}  CVaR95 {t['cvar']:7.1%}  정규 가정 {t['normalVar']:7.1%}  최악 {t['worst']:7.1%}")
