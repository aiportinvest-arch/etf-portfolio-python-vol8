"""10장: 크로스자산 포트폴리오 화면의 계산을 파이썬으로 다시 하고, 사이트 엔진(node)과 맞춰 본다.

읽는 파일(사이트 소스 루트 기준): data/etf/risk.json, data/etf/corr.json, engine/engine.js
환경변수 ETF_SITE 에 사이트 소스 루트를 넣는다.
"""
import json, os, subprocess, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없다. 사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
risk = json.loads((SITE / "data/etf/risk.json").read_text(encoding="utf-8"))
C = json.loads((SITE / "data/etf/corr.json").read_text(encoding="utf-8"))
pool = C.get("assets_all") or C["assets"]
M365, M90 = C.get("m365_all") or C["m365"], C.get("m90_all") or C["m90"]

PRESET_A = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20),
            ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)]
OFF_A = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 10),
         ("KTB10", 12), ("GOLDKRX", 8), ("CD91", 20)]


def screen(picks):
    """portfolio.html 37~50행과 같은 순서: 변동성·상관 -> 공분산 -> 변동성·위험 기여·스트레스."""
    names = [a for a, _ in picks]
    w = [x / 100 for _, x in picks]
    vols = [risk["assets"][a].get("vol365") or risk["assets"][a]["vol90"] for a in names]
    ix = [pool.index(a) for a in names]
    corr = [[1.0 if i == j else (M365[ix[i]][ix[j]] if M365[ix[i]][ix[j]] is not None
                                  else M90[ix[i]][ix[j]]) for j in range(len(w))] for i in range(len(w))]
    cov = [[vols[i] * vols[j] * corr[i][j] for j in range(len(w))] for i in range(len(w))]
    s = [sum(w[j] * cov[i][j] for j in range(len(w))) for i in range(len(w))]
    var = sum(w[i] * s[i] for i in range(len(w)))
    rc = [w[i] * s[i] / var for i in range(len(w))]
    stress = sum(wi * (risk["assets"][a].get("worst_week") or 0) for a, wi in zip(names, w))
    return {"names": names, "w": w, "vols": vols, "corr": corr, "cov": cov,
            "vol": var ** 0.5, "rc": rc, "stress": stress}


print("자료 기준일:", risk.get("asof"))
for title, picks in [("프리셋 A (위성 켜짐)", PRESET_A), ("위성이 꺼진 달 (위성 20 -> CD91)", OFF_A)]:
    r = screen(picks)
    print(f"\n== {title}")
    print(f"{'종목':<11}{'비중':>5}{'1년 변동성':>10}{'위험 기여':>9}{'최악 주':>9}")
    for a, wi, v, c in zip(r["names"], r["w"], r["vols"], r["rc"]):
        print(f"{a:<11}{wi:>5.0%}{v:>10.1%}{c:>9.0%}{risk['assets'][a].get('worst_week') or 0:>9.1%}")
    print(f"포트폴리오 변동성 {r['vol']:.1%}, 스트레스 {r['stress']:.2%}"
          f" (1억 원이면 {r['stress'] * 100_000_000:,.0f}원)")
    sat = sum(c for a, c in zip(r["names"], r["rc"]) if a in ("K200TR", "TIGERSEMI"))
    print(f"K200TR + TIGERSEMI 의 비중 합 {sum(w for a, w in zip(r['names'], r['w']) if a in ('K200TR', 'TIGERSEMI')):.0%},"
          f" 위험 기여 합 {sat:.0%}")

# 같은 입력을 사이트 엔진(engine/engine.js)에 넣어 본다
r = screen(PRESET_A)
js = ("const E = await import(process.argv[1]); const d = JSON.parse(process.argv[2]);"
      "const cov = E.covFrom(d.vols, d.corr);"
      "console.log(JSON.stringify({vol: E.portVol(d.w, cov), rc: E.riskContrib(d.w, cov)}));")
arg = json.dumps({"vols": r["vols"], "corr": r["corr"], "w": r["w"]})
try:
    res = subprocess.run(["node", "--input-type=module", "-e", js, (SITE / "engine/engine.js").as_uri(), arg],
                         capture_output=True, text=True, check=True)
    e = json.loads(res.stdout)
    diff = max([abs(e["vol"] - r["vol"])] + [abs(x - y) for x, y in zip(e["rc"], r["rc"])])
    print(f"\n== node 엔진과 비교: 변동성 {e['vol']:.4%}, 가장 큰 차이 {diff:.1e}")
except (OSError, subprocess.CalledProcessError) as ex:
    print("\nnode 실행 실패:", ex)
