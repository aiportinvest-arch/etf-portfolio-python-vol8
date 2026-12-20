"""2장 직접 해 볼 것 2: 사이트 유니버스 표와 유동성·추적 파일을 읽고 코드의 규칙과 맞는지 본다.
읽는 파일: pipeline/etf_universe_kr.json, data/etf/meta.json, liquidity.json, tracking.json"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("환경변수 ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
S = Path(os.environ["ETF_SITE"])
rd = lambda p: json.loads((S / p).read_text(encoding="utf-8-sig"))
uni, meta = rd("pipeline/etf_universe_kr.json"), rd("data/etf/meta.json")
liq, trk = rd("data/etf/liquidity.json"), rd("data/etf/tracking.json")

syms = uni["symbols"]
print(f"유니버스 {len(syms)}종, 기준 자산 {uni['ref']}, 1년 {uni['ann']}거래일, 창 {uni['wins']}, 최소 행 수 {uni['min_rows']}")
print("same_session 참:", sum(s.get("same_session", False) for s in syms), "/ 거짓:", sum(not s.get("same_session", False) for s in syms))
print("짧은 이력 표시(meta.short_history):", meta.get("short_history"))

# 등급 분포와 문턱(원화 환산: derive_etf.py 의 x / 1300)
A = liq["assets"]
print(f"\n유동성 기준일 {liq['asof']}, 자산 {liq['n_assets']}종, 등급 분포:", dict(sorted(Counter(v["tier"] for v in A.values()).items())))
for t, usd in (("A", 1e9), ("B", 1e8), ("C", 1e7)):
    print(f"  등급 {t} 문턱: 30거래일 중앙 거래대금 {usd:,.0f}달러 = {usd * 1300 / 1e8:,.0f}억 원 이상")

# 백분위 = '나보다 작은 값의 수 / (전체 - 1)' 이면, 동률이 없을 때 순위와 정확히 맞물린다
N = liq["n_assets"]
bad = [k for k, v in A.items() if abs(v["qv_pct"] - round(100 * (N - v["qv_rank"]) / (N - 1), 1)) > 0.05]
print(f"\n백분위와 순위가 맞물리지 않는 자산: {bad if bad else '없음'}")
top = sorted(A.items(), key=lambda kv: kv[1]["qv_rank"])[:5]
print("거래대금 순위 상위 5:", [(k, v["tier"], v["qv_pct"]) for k, v in top])
hi = sorted(A.items(), key=lambda kv: -(kv[1]["amihud_pct"] or -1))[:5]
print("가격 영향 백분위 상위 5(높을수록 같은 거래에 가격이 더 움직임):", [(k, v["amihud_pct"]) for k, v in hi])
print("체결 건수·매수 비율 칸이 모두 비었나:", all(v["trades_med30"] is None and v["taker_buy30"] is None for v in A.values()))

# 추적 파일: same_session 이면 추적 오차, 아니면 괴리율만 + 사유
T = trk["assets"]
print(f"\n추적 파일 자산 {len(T)}종, 사유별:", dict(Counter(v.get("reason", "추적 오차 계산") for v in T.values())))
for k in ("KODEX200", "KTB3", "TIGERUS500", "KODEXGOLD"):
    v = T[k]
    te = v.get("tracking", {}).get("252", {})
    lag = v.get("tracking_lag", {}).get("252", {}) if isinstance(v.get("tracking_lag"), dict) else {}
    print(f"  {k:<11} 같은 장 {v['same_session']!s:<5} 괴리율 평균 {v['prem']['mean']:+.2f}% 평균 절대 {v['prem']['mean_abs']:.2f}%"
          f"  추적 오차(252) {te.get('te', '-')}  시차 보정 {lag.get('te', '-')}")
