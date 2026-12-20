"""20장: 저장된 상승 포획(v5_upcap), B 처방·B 변형의 칸별 기여와 세후, 인출 시험 요약을 읽는다.
사용: ETF_BOOK=<책 시험 폴더> python ch20_bvariant.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch20/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
V5 = Path(os.environ["ETF_BOOK"]) / "results" / "v5"
up = pd.read_csv(V5 / "v5_upcap_primary.csv", encoding="utf-8-sig")
cb = pd.read_csv(V5 / "v5_contrib_primary.csv", encoding="utf-8-sig")
tax = pd.read_csv(V5 / "tax" / "after_tax_v2.csv", encoding="utf-8-sig")
wd = pd.read_csv(V5 / "withdraw_v5_boot.csv", encoding="utf-8-sig")

print("상승 포획(국면 켜진 달, 전체 기간 평균 주식 비중의 정적 대비)")
v2def = up[up["def"].str.startswith("v2")]
for cand in ["AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0", "AAW-O0-SR20", "AAW-O0-S0",
             "BAW-O0-S0", "DAW-O0-S0", "AW5-O0-S0", "AW7-O0-S0"]:
    x = v2def[v2def.cand == cand].set_index("window")
    print(f"  {cand:<14} 정적 {int(x.loc['full', 'static_eq'])}%  "
          + "  ".join(f"{w} {x.loc[w, 'value']:.2f}({int(x.loc[w, 'on_months'])})" for w in ("full", "design", "holdout", "live")))

SLOTS = ["주식", "장기채", "중기채", "물가채", "금", "원자재", "현금"]
print("\nB 처방·B 변형 최대낙폭 구간 기여(%p)")
for w in ("design", "holdout", "live"):
    for c in ("BREV-O0-S0", "BAW-O0-S0"):
        x = cb[(cb.cand == c) & (cb.window == w) & (cb.kind == "mdd_episode_contrib")].set_index("slot")["value"]
        print(f"  {w:<8}{c:<12}" + "".join("     —" if s not in x else f"{x[s] * 100:6.1f}" for s in SLOTS)
              + f"   NAV {x['_nav_mdd_episode'] * 100:6.1f}")

print("\n세후 연수익(%)")
ACC = ["pretax", "general", "us_direct", "ISA", "pension_credit132", "pension_credit165", "pension_no_credit"]
for win in ("2015~2019", "2020~2026.10"):
    for c in ("BREV-O0-S0", "BAW-O0-S0"):
        t = tax[(tax.rule == c) & (tax.window == win)].set_index("account")
        print(f"  {win:<13}{c:<12}" + "".join(f"{t.loc[a, 'ann'] * 100:7.2f}" for a in ACC)
              + f"   끝 {int(t.loc['general', 'end_만원'])}만 원·세금 {int(t.loc['general', 'tax_만원'])}만 원(일반)")

print("\n인출 시험(다시 뽑기 5,000경로·30년, 시작 100)")
for alloc in ("A", "B", "D"):
    for rate in (0.04, 0.05):
        r = wd[(wd.alloc == alloc) & (wd.rate == rate) & (wd.rule == "W")].iloc[0]
        print(f"  {alloc} 실질 고정 {rate * 100:.0f}%: 30년 내 소진 {r.ruin30 * 100:.2f}%  끝 실질 자산 중앙값 {r.end_w_med:,.0f}")
