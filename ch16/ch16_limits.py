"""16장: 한계 목록 가운데 결과 파일로 크기를 잴 수 있는 세 가지를 다시 잰다.

① 일 단위와 월말 낙폭의 차이(results/v2/v2_static_daily.csv)
② 대역 자료와 실제 국내 ETF의 맞춤 정도(work/overlap_check.json)
③ 국내 주식 배당 보정 4.87% 를 1.8% 로 바꾼 첫 시험 민감도(results/design_sealed 대 design_sens_div0.018)
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

print("== ① 정적 배분의 일 단위 대 월말 최대낙폭(%)")
st = pd.read_csv(BOOK / "results" / "v2" / "v2_static_daily.csv", encoding="utf-8-sig").set_index("static")
st = st.loc[["C50", "C60", "C70", "C75", "C80", "C100"]]
print(f"{'배분':<6}" + "".join(f"{w + ' 일':>9}{w + ' 월말':>10}" for w in ("설계", "보류", "실거래")))
for k, r in st.iterrows():
    print(f"{k:<6}" + "".join(f"{r[w + '_mdd_d'] * 100:>9.1f}{r[w + '_mdd_m'] * 100:>10.1f}" for w in ("design", "holdout", "live")))
gap = (st["live_mdd_m"] - st["live_mdd_d"]) * 100
print(f"실거래 구간에서 일 단위가 더 깊은 폭: {gap.min():.1f}~{gap.max():.1f}%p")

print("\n== ② 대역 자료 대 실제 국내 ETF(월 수익률 상관, 연 추적 차이)")
ov = json.loads((BOOK / "work" / "overlap_check.json").read_text(encoding="utf-8"))
print(f"국내 주식 배당 보정: 월 {ov['div_adj_month']:.5f}, 연 {ov['div_adj_ann']:.2%} (겹친 {ov['div_overlap_months']}개월에서 맞춤)")
for key, v in ov.items():
    if key.endswith(tuple("0123456789")) and isinstance(v, dict):
        print(f"{key:<18} 상관 {v['corr']:.2f}  추적 차이 연 {v['te_ann']:.1%}  평균 차이 연 {v['mean_diff_ann']:+.1%}"
              f"  {v['months']}개월({v['from']}부터)")

print("\n== ③ 배당 보정 민감도(첫 시험 설계 구간, 111개 조합)")
cols = ["profile", "core", "overlay", "sat", "ann", "cer", "rank_cer"]
base = pd.read_csv(BOOK / "results" / "design_sealed" / "design_all.csv", encoding="utf-8-sig")[cols]
sens = pd.read_csv(BOOK / "results" / "design_sens_div0.018" / "design_all.csv", encoding="utf-8-sig")[cols]
m = base.merge(sens, on=["profile", "core", "overlay", "sat"], suffixes=("", "_18"))
m["name"] = m.core + "-" + m.overlay + "-" + m.sat
m["d_ann"] = (m.ann_18 - m.ann) * 100
for prof, g in m.groupby("profile"):
    top = g.sort_values("rank_cer").iloc[0]["name"]
    top18 = g.sort_values("rank_cer_18").iloc[0]["name"]
    print(f"{prof}: 1순위 4.87% {top:<12} 1.8% {top18:<12} {'같음' if top == top18 else '다름'}  "
          f"연수익 변화 {g.d_ann.min():+.2f}~{g.d_ann.max():+.2f}%p")
print(f"전체 조합 연수익 변화: 평균 {m.d_ann.mean():+.2f}%p, 범위 {m.d_ann.min():+.2f}~{m.d_ann.max():+.2f}%p")
