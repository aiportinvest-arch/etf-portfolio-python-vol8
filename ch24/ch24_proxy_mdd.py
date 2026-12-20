"""24장: 제2부 한계 두 가지를 결과 파일로 잰다.
(1) 대역(가상 ETF)과 실제 국내 ETF가 겹치는 기간의 상관·추적오차·연수익 차 -> ETF_BOOK/results/v5/virtual_validation.csv
(2) 일 기준 최대낙폭과 월말 기준 최대낙폭의 차이 -> ETF_BOOK/results/v2/v2_static_daily.csv (정적 주식 비중별)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch24/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

v = pd.read_csv(BOOK / "results" / "v5" / "virtual_validation.csv")
print("1) 대역 겹침 검증 (정보용 줄 제외)")
main = v[~v.pair.str.contains("information")]
for _, r in main.iterrows():
    print(f"  {r.pair:48s} {r.months:3d}개월  상관 {r['corr']:.3f}  추적오차 {r.te_ann:5.1%}"
          f"  연수익 대역 {r.ann_virtual:6.2%} 실제 {r.ann_real:6.2%}  차 {r.ann_diff * 100:+.2f}%p")
cm = main[main.pair.str.startswith("CMDTY")].iloc[0]
print(f"\n  원자재 대역의 연수익 차 {cm.ann_diff * 100:.2f}%p 가 포트폴리오에 들어오는 크기(칸 비중 x 차):")
for w in (0.02, 0.05, 0.075, 0.10):
    print(f"    칸 비중 {w:5.1%} -> 연 {w * cm.ann_diff * 100:.3f}%p")

# 정적 배분(같은 주식 비중)의 구간별 최대낙폭: _mdd_d 는 일 종가, _mdd_m 은 월말 종가 기준
d = pd.read_csv(BOOK / "results" / "v2" / "v2_static_daily.csv")
print("\n2) 정적 배분의 일 기준 대 월말 기준 최대낙폭 (%)")
gaps = []
for _, r in d.iterrows():
    cells = []
    for s, lab in (("design", "설계"), ("holdout", "보류"), ("live", "실거래")):
        dd, mm = r[s + "_mdd_d"] * 100, r[s + "_mdd_m"] * 100
        gaps.append(mm - dd); cells.append(f"{lab} {dd:6.1f}/{mm:6.1f}")
    print(f"  {r.profile} {r.static:4s} " + "  ".join(cells))
print(f"  월말 기준이 일 기준보다 얕은 폭: 최소 {min(gaps):.1f}%p, 최대 {max(gaps):.1f}%p")

# 구간별로 차이를 모아 본다: 위기(2008, 2020-03)가 든 구간과 없는 구간
print("\n3) 구간별 차이(월말 - 일, %p)")
for s, lab in (("design", "설계 2007~14"), ("holdout", "보류 2015~19"), ("live", "실거래 2020~26.10")):
    g = (d[s + "_mdd_m"] - d[s + "_mdd_d"]) * 100
    print(f"  {lab:16s} 평균 {g.mean():4.1f}  최소 {g.min():4.1f}  최대 {g.max():4.1f}")
