"""23장: 분할 투자 화면의 표(engine/engine.js 의 dcaVsLump)를 파이썬으로 옮겨 사이트 월 자료에 돌리고,
같은 자료를 node 로 엔진에 직접 넣어 두 값이 같은지 본다.
입력: ETF_SITE/data/etf/monthly.json, ETF_SITE/engine/engine.js"""
import json, os, shutil, subprocess, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없습니다. 사이트 소스가 없으면 ch23/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
M = json.loads((SITE / "data" / "etf" / "monthly.json").read_text(encoding="utf-8"))
AMT = 12_000_000  # 1,200만 원


def quantile(a, q):  # engine.js 의 quantile 과 같은 선형 보간
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def dca_vs_lump(r, H):
    out = []
    for s in range(0, len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H; lump *= 1 + r[s + k]; dca *= 1 + r[s + k]
        out.append((s, lump, dca))
    L, D = [o[1] for o in out], [o[2] for o in out]
    return dict(n=len(out), win=sum(d > l for _, l, d in out) / len(out), lm=quantile(L, .5), dm=quantile(D, .5),
                l10=quantile(L, .1), d10=quantile(D, .1), lmin=min(L), dmin=min(D), out=out)


def window(asset):
    r = M["returns"][asset]; s0 = len(r)
    for t in range(len(r) - 1, -1, -1):  # commonWindow: 끝에서부터 값이 이어지는 구간
        if r[t] is None: break
        s0 = t
    return r[s0:], M["months"][s0:]


won = lambda x: f"{AMT * x:,.0f}원"
for asset, H in (("TIGERUS500", 12), ("TIGERUS500", 36), ("KODEX200", 12)):
    r, months = window(asset)
    d = dca_vs_lump(r, H)
    print(f"[{asset}, {H}개월] 자료 {months[0]}~{months[-1]}, 시작 월 {d['n']}개 중 분할이 앞선 곳 {d['win']:.0%}")
    print(f"  중앙: 일시 {won(d['lm'])}, 분할 {won(d['dm'])} | 하위 10%: 일시 {won(d['l10'])}, 분할 {won(d['d10'])}"
          f" | 최악: 일시 {won(d['lmin'])}, 분할 {won(d['dmin'])}")
    if asset == "TIGERUS500" and H == 12:
        wins = [months[s] for s, l, dd in d["out"] if dd > l]
        print("  분할이 앞선 시작 월: " + ", ".join(wins))

node = shutil.which("node")
if node:
    r, _ = window("TIGERUS500")
    js = ("import { dcaVsLump } from '" + (SITE / "engine" / "engine.js").as_uri() + "';"
          "let s='';process.stdin.on('data',c=>s+=c).on('end',()=>{const r=JSON.parse(s);"
          "const d=dcaVsLump(r,12);console.log(JSON.stringify([d.windows.length,d.dcaWinShare,d.lumpMedian,d.dcaMedian,d.lumpP10,d.dcaP10]));});")
    res = subprocess.run([node, "--input-type=module", "-e", js], input=json.dumps(r), capture_output=True, text=True, check=True)
    n_js, win_js, *q_js = json.loads(res.stdout)
    d = dca_vs_lump(r, 12)
    gap = max(abs(a - b) for a, b in zip(q_js, [d["lm"], d["dm"], d["l10"], d["d10"]]))
    print(f"\nnode 엔진 대조(TIGERUS500, 12개월): 시작 월 {n_js}개, 분할 승률 {win_js:.4f} / 파이썬 {d['win']:.4f}, 분위수 최대 차이 {gap:.2e}")
else:
    print("\nnode 가 없어 엔진 대조는 건너뛴다.")
