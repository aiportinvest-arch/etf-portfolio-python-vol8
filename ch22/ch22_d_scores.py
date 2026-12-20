"""22장: D 성향 후보(D-2, D-1, 덮개 변형, 주식 70% 정적)의 구간별 성적을 시험 결과 파일에서 읽는다.
입력: ETF_BOOK/results/v2/v2_scores.csv (매매 비용 반영)
      ETF_BOOK/results/v2_fee2/v2_scores.csv (매매 비용 + 실부담비용 반영)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch22/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
CANDS = {"D2-O0-S0": "D-2 처방", "D2-OT-S0": "D-2 + 추세 덮개", "D2-OG-S0": "D-2 + 낙폭 계단",
         "D1-O0-S0": "D-1", "CDC-O0-S0": "주식 70% 정적"}
SEG = {"design": "설계 2007~14", "holdout": "보류 2015~19", "live": "실거래 2020~26.10"}


def load(sub):
    d = pd.read_csv(BOOK / "results" / sub / "v2_scores.csv")
    return d[(d.profile == "D") & d.cand.isin(CANDS)].set_index("cand")


v2, fee = load("v2"), load("v2_fee2")
print("1) 구간별 연수익 % (매매 비용 반영 / 실부담비용까지 반영)")
for c, name in CANDS.items():
    cells = [f"{v2.loc[c, s + '_ann'] * 100:5.2f}/{fee.loc[c, s + '_ann'] * 100:5.2f}" for s in SEG]
    print(f"  {name:12s} " + "  ".join(cells))

print("\n2) D-2와 D-1: 위험 지표 (매매 비용 반영 파일)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    for s, lab in SEG.items():
        r = v2.loc[c]
        print(f"  {CANDS[c]:6s} {lab:14s} 변동성 {r[s + '_vol'] * 100:5.1f}%  일 최대낙폭 {r[s + '_mdd_d'] * 100:6.1f}%"
              f"  월말 최대낙폭 {r[s + '_mdd_m'] * 100:6.1f}%  수중 최장 {r[s + '_underwater_d']:4.0f}일  CER {r[s + '_cer'] * 100:5.2f}")

print("\n3) 같은 주식 비중 정적 대비 초과(%p, 실부담 반영 파일)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    r = fee.loc[c]
    ex = [(r[s + "_ann"] - r[s + "_static_ann"]) * 100 for s in SEG]
    st = [r[s + "_static_ann"] * 100 for s in SEG]
    print(f"  {CANDS[c]:6s} 정적 연수익 " + "/".join(f"{x:.2f}" for x in st) + "  초과 " + "/".join(f"{x:+.2f}" for x in ex))

print("\n4) 연 회전율과 평균 주식 비중")
for c in ("D2-O0-S0", "D1-O0-S0", "CDC-O0-S0"):
    r = fee.loc[c]
    print(f"  {CANDS[c]:12s} 회전율 {r.turnover_ann:4.2f}  평균 주식 비중 설계 {r.design_avg_eq:.0f}% 실거래 {r.live_avg_eq:.0f}%")

print("\n5) 실부담비용이 깎은 몫(%p, 실부담 반영 - 매매 비용만)")
for c in ("D2-O0-S0", "D1-O0-S0"):
    print(f"  {CANDS[c]:6s} " + "  ".join(f"{SEG[s].split()[0]} {(fee.loc[c, s + '_ann'] - v2.loc[c, s + '_ann']) * 100:+.2f}" for s in SEG))

print("\n6) 같은 주식 비중 정적이 -15%보다 깊이 빠진 위기(괄호는 정적의 낙폭)와 처방이 줄인 평균 비율")
for c in ("D2-O0-S0", "D1-O0-S0"):
    print(f"  {CANDS[c]:6s} {v2.loc[c, 'crisis_eps']}  평균 {v2.loc[c, 'crisis_cut_avg'] * 100:.0f}% 얕음")
