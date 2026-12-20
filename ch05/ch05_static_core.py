# ch05_static_core.py - 책 시험의 결과 파일에서 코어 비교표를 다시 뽑는다
# 읽는 자료: ETF_BOOK/results/design_sealed/design_all.csv(1차, 설계 구간 월 자료)
#           ETF_BOOK/results/v2/v2_static_daily.csv, v2_scores.csv(2차, 일 경로 세 구간)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
pct = lambda x: f"{x * 100:.1f}"

# 1) 1차 시험: 덮개·위성 없는 코어(설계 구간 2007-01~2014-12, 월 96개, 낙폭은 월말)
d = pd.read_csv(RES / "design_sealed" / "design_all.csv")
core = d[(d.overlay == "O0") & (d.sat == "S0")].drop_duplicates("core")
order = ["C30", "C50", "C60", "C70", "C80", "C100", "CAW", "CPP", "CRP", "CMV", "CTDF"]
core = core.set_index("core").loc[[c for c in order if c in set(core.core)]]
print("[1차 설계 구간] 코어 | 연수익 | 변동성 | CER | 최대낙폭(월말) | 연 회전율 | 평균 주식")
for c, r in core.iterrows():
    print(f"{c} | {pct(r.ann)} | {pct(r.vol)} | {r.cer * 100:.2f} | {pct(r.mdd)} | {r.turnover_ann:.2f} | {r.avg_eq:.0%}")
a, b = core.loc["C70"], core.loc["C100"]
print(f"C70->C100: 연수익 {(b.ann - a.ann) * 100:+.1f}%p, CER {a.cer * 100:.2f}->{b.cer * 100:.2f}, "
      f"낙폭 배율 {b.mdd / a.mdd:.2f}배")

# 2) 2차 시험: 정적 코어를 일 경로로 다시 잼(세 구간)
s = pd.read_csv(RES / "v2" / "v2_static_daily.csv").drop_duplicates("static")
s["eq"] = s.static.str[1:].astype(int)
s = s.sort_values("eq")
print("\n[2차 정적 코어] 연수익 / 일 낙폭 / 월말 낙폭")
for _, r in s.iterrows():
    cells = [f"{pct(r[p + '_ann'])} / {pct(r[p + '_mdd_d'])} / {pct(r[p + '_mdd_m'])}"
             for p in ("design", "holdout", "live")]
    print(f"{r.static} | " + " | ".join(cells))
c70, c100 = s.set_index("static").loc["C70"], s.set_index("static").loc["C100"]
for p, lab in (("design", "설계"), ("holdout", "보류"), ("live", "실거래")):
    print(f"  {lab}: C70->C100 일 낙폭 배율 {c100[p + '_mdd_d'] / c70[p + '_mdd_d']:.2f}배, "
          f"연수익 {(c100[p + '_ann'] - c70[p + '_ann']) * 100:+.1f}%p")

# 3) 2차 코어 대 같은 평균 주식 비중의 정적 코어(CER·일 낙폭, 세 구간)
v = pd.read_csv(RES / "v2" / "v2_scores.csv")
rev = v[v.cand.isin(["AREV-O0-S0", "BREV-O0-S0", "CREV-O0-S0", "D1-O0-S0", "D2-O0-S0"])]
print("\n[2차 코어] 구성 | CER 설계/보류/실거래 | 같은 비중 정적 CER | 일 낙폭 | 같은 비중 정적 낙폭 | 전 구간 CER")
win = 0
for _, r in rev.iterrows():
    P = ("design", "holdout", "live")
    cer = "/".join(f"{r[p + '_cer'] * 100:.1f}" for p in P)
    scer = "/".join(f"{r[p + '_static_cer'] * 100:.1f}" for p in P)
    mdd = "/".join(f"{r[p + '_mdd_d'] * 100:.1f}" for p in P)
    smdd = "/".join(f"{r[p + '_static_mdd_d'] * 100:.1f}" for p in P)
    win += sum(r[p + "_cer"] > r[p + "_static_cer"] for p in P)
    print(f"{r.cand.split('-')[0]} | {cer} | {scer} | {mdd} | {smdd} | {r.full_cer * 100:.1f}")
print(f"CER 이 같은 비중 정적보다 높았던 칸: 15칸 중 {win}칸")
for cand in ("C80-O0-S0", "C70-O0-S0", "C50-O0-S0"):
    print(f"비교 기준 {cand} 전 구간 CER {v[v.cand == cand].full_cer.iloc[0] * 100:.1f}%")
