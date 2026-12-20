# ch06_overlay_receipt.py - 덮개의 보험료(포기한 연수익)와 보장(일 최대낙폭 감소율)을 결과 파일에서 다시 계산한다
# 읽는 자료: ETF_BOOK/results/design_sealed/design_all.csv(1차), results/v2/v2_scores.csv, v2_navs.parquet(2차)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
NAME = {"O0": "없음", "OV": "변동성 목표", "OT": "추세", "OD": "낙폭 계단(1차)", "OG": "낙폭 계단(2차)", "OR2": "이중 신호"}

# 1) 1차 시험, 설계 구간, 주식 80% 코어(월말 기준)
d = pd.read_csv(RES / "design_sealed" / "design_all.csv")
c80 = d[(d.core == "C80") & (d.sat == "S0")].drop_duplicates("overlay").set_index("overlay")
base = c80.loc["O0"]
print("[1차 설계] 덮개 | 연수익 | CER | 최대낙폭 | 연 회전율 | 보험료 | 보장")
print(f"없음 | {base.ann:.1%} | {base.cer:.2%} | {base.mdd:.1%} | {base.turnover_ann:.2f} | - | -")
for o, r in c80.drop(index="O0").iterrows():
    print(f"{NAME[o]} | {r.ann:.1%} | {r.cer:.2%} | {r.mdd:.1%} | {r.turnover_ann:.2f} | "
          f"{(base.ann - r.ann) * 100:+.1f}%p | {(base.mdd - r.mdd) / base.mdd:.0%}")
print("덮개별 평균 CER(111개 조합):", ", ".join(f"{NAME[k]} {v:.2%}" for k, v in d.groupby("overlay").cer.mean().items()))

# 2) 2차 시험, 일 경로, 세 구간: 같은 코어·위성의 '덮개 없음'과 비교
va = pd.read_csv(RES / "v2" / "v2_scores.csv")          # 같은 후보가 두 성향에 실린 행이 있다
parts = va.cand.str.split("-", expand=True); va["core"], va["ov"], va["sat"] = parts[0], parts[1], parts[2]
v = va.drop_duplicates("cand")
P = (("design", "설계"), ("holdout", "보류"), ("live", "실거래"))
for core in ("C80", "BREV"):
    b = v[(v.core == core) & (v.ov == "O0") & (v.sat == "S0")].iloc[0]
    print(f"\n[2차 {core}] 덮개 | " + " | ".join(f"{lab} 보험료·보장" for _, lab in P) + " | 회전율")
    for _, r in v[(v.core == core) & (v.sat == "S0") & (v.ov != "O0")].iterrows():
        cells = []
        for p, _ in P:
            prem = (b[p + "_ann"] - r[p + "_ann"]) * 100
            cover = max(0.0, (b[p + "_mdd_d"] - r[p + "_mdd_d"]) / b[p + "_mdd_d"])
            cells.append(f"{prem:+.1f}%p·{cover:.0%}")
        print(f"{NAME[r.ov]} | " + " | ".join(cells) + f" | {r.turnover_ann:.2f}")

# 3) 실거래 구간 일 최대낙폭이 '덮개 없음'과 같은 조합 수
same, diff = 0, []
for _, r in va[va.ov != "O0"].iterrows():
    b = va[(va.profile == r.profile) & (va.core == r.core) & (va.sat == r.sat) & (va.ov == "O0")]
    if b.empty: continue
    gap = (r.live_mdd_d - b.live_mdd_d.iloc[0]) * 100
    if abs(gap) < 0.05: same += 1
    else: diff.append(f"{r.profile}:{r.cand} {gap:+.1f}%p")
print(f"\n결과 파일의 덮개 행 {same + len(diff)}개 중 실거래 일 최대낙폭이 덮개 없음과 같은 것 {same}개")
print("다른 것:", "; ".join(diff))

# 4) 2020-02-19~03-23 급락 구간만 따로(일 가치 경로)
nav = pd.read_parquet(RES / "v2" / "v2_navs.parquet")
seg = nav.loc["2020-02-19":"2020-03-23"]
print("\n2020-02-19~03-23 구간 낙폭(구간 첫날 대비 최저)")
for col in ("A:C80-O0-S0", "A:C80-OV-S0", "B:C80-OT-S0", "A:C80-OG-S0", "B:BREV-O0-S0", "B:BREV-OR2-S0",
            "A:C100-O0-S0", "A:C100-OV-S0", "C:C50-O0-S0", "C:C50-OV-S0"):
    s = seg[col]
    print(f"  {col}: {s.min() / s.iloc[0] - 1:+.1%}, 최저일 {s.idxmin().date()}")

# 5) 1차 시험의 보류·실거래 채점표(월말 기준): 같은 평균 주식 비중 정적(static)과 비교
for f, lab in (("holdout/holdout.csv", "보류 2015~2019"), ("live/live.csv", "실거래 2020~2026.10")):
    t = pd.read_csv(RES / f, encoding="utf-8-sig").drop_duplicates("cand")
    print(f"\n[1차 {lab}] 후보 | 연수익 | CER | 최대낙폭 | 정적 비교(연수익/낙폭) | 보험료 | 보장")
    for _, r in t.iterrows():
        print(f"{r.cand} | {r.ann:.1%} | {r.cer:.2%} | {r.mdd:.1%} | {r.static} {r.s_ann:.1%}/{r.s_mdd:.1%} | "
              f"{(r.s_ann - r.ann) * 100:+.1f}%p | {r.mdd_cut:+.0%}")

# 6) 2008년 가을, 추세 덮개(2차)와 덮개 없음의 월 수익
mon = nav[["B:C80-OT-S0", "A:C80-O0-S0"]].resample("ME").last().pct_change().loc["2008-08":"2008-11"]
print("\n월 | 주식 80%+추세(2차) | 주식 80% 덮개 없음")
for i, r in mon.iterrows():
    print(f"{i:%Y-%m} | {r.iloc[0]:+.1%} | {r.iloc[1]:+.1%}")
