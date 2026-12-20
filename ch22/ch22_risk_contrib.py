"""22장: 포트폴리오 화면(app/portfolio.html)의 배지·변동성·위험 기여·스트레스를 파이썬으로 다시 계산한다.
입력: ETF_SITE/data/etf/risk.json (종목별 vol365·vol90·worst_week), corr.json (m365_all·m90_all 상관)
처방 구성은 app/preset.js 의 PRESETS_KR, 안전자산 목록은 SAFE_KR 을 옮겼다."""
import json, os, sys
from pathlib import Path
import numpy as np

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없습니다. 사이트 소스가 없으면 ch22/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda n: json.loads((SITE / "data" / "etf" / n).read_text(encoding="utf-8"))
risk, C = load("risk.json"), load("corr.json")
pool, M365, M90 = C["assets_all"], C["m365_all"], C["m90_all"]
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
PRESETS = {
    "D (D-2)": [("TIGERUS500", 30), ("MSCIDM", 15), ("KODEXNQ100", 15), ("GOLDKRX", 10), ("MIX5050", 25), ("CD91", 5)],
    "D-1 (손으로 바꾼 구성)": [("TIGERUS500", 30), ("MSCIDM", 15), ("KODEXNQ100", 15), ("GOLDKRX", 10), ("KTB10", 20), ("CD91", 10)],
    "A": [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20), ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)],
}


def corr(a, b):
    if a == b:
        return 1.0
    i, j = pool.index(a), pool.index(b)
    return M365[i][j] if M365[i][j] is not None else M90[i][j]


def screen(picks, amount=100_000_000):
    names = [a for a, _ in picks]
    w = np.array([x / 100 for _, x in picks])
    vols = np.array([risk["assets"][a].get("vol365") or risk["assets"][a]["vol90"] for a in names])
    R = np.array([[corr(a, b) for b in names] for a in names])
    cov = np.outer(vols, vols) * R
    var = w @ cov @ w
    rc = w * (cov @ w) / var
    risky = 1 - sum(wi for a, wi in zip(names, w) if a in SAFE_KR) / w.sum()
    stress = sum(wi * (risk["assets"][a].get("worst_week") or 0) for a, wi in zip(names, w))
    return names, w, vols, rc, np.sqrt(var), risky, stress * amount


print(f"자료 기준일: risk {risk['asof']}, corr {C['asof']}")
for label, picks in PRESETS.items():
    names, w, vols, rc, v, risky, st = screen(picks)
    flag = f"한도 70% 초과 {risky - 0.70:.0%}" if risky > 0.70 + 1e-9 else "한도 안"
    print(f"\n[{label}] 배지 위험자산 {risky:.0%} ({flag}), 포트폴리오 변동성 {v:.1%}, 스트레스(1억 원) {st / 1e4:,.0f}만 원")
    for a, wi, vi, r in zip(names, w, vols, rc):
        print(f"  {a:11s} 비중 {wi:4.0%}  vol365 {vi:5.1%}  위험 기여 {r:5.1%}")
    eq = sum(r for a, r in zip(names, rc) if a in ("TIGERUS500", "MSCIDM", "KODEXNQ100", "K200TR", "TIGERSEMI"))
    print(f"  주식 칸 위험 기여 합 {eq:.1%}")

print("\n혼합형과 국고채10년의 vol365와 주요 상관(m365, 없으면 m90):")
for a in ("MIX5050", "KTB10"):
    print(f"  {a:8s} vol365 {risk['assets'][a]['vol365']:.1%}, 상관 TIGERUS500 {corr(a, 'TIGERUS500'):+.2f},"
          f" KODEXNQ100 {corr(a, 'KODEXNQ100'):+.2f}, K200TR {corr(a, 'K200TR'):+.2f}")
