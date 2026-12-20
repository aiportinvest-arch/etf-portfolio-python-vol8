"""23장: 네 처방과 주식 50% 정적의 30년 인출 다시 뽑기 결과를 한 표로 묶는다.
입력: ETF_BOOK/results/v5/withdraw_v5_boot.csv (A·B·D-2), ETF_BOOK/results/v2/boot_v2_out.csv (C 올웨더·주식 50%)
둘 다 같은 씨앗(20261114)·같은 경로 번호열, 5,000경로 x 360개월, 시작 100, 실질 값."""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch23/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
v5 = pd.read_csv(BOOK / "results" / "v5" / "withdraw_v5_boot.csv")
v2 = pd.read_csv(BOOK / "results" / "v2" / "boot_v2_out.csv")
v2 = v2[v2["set"] == "main"].drop(columns="set")
both = pd.concat([v5, v2], ignore_index=True)
both["alloc"] = both["alloc"].replace({"D": "D-2", "CREV": "C 올웨더", "C50": "주식 50%"})
ORDER = ["A", "B", "D-2", "C 올웨더", "주식 50%"]
RULE = {"W": "실질 고정", "GR": "상하한", "BKG": "버킷 상하한"}

for rate in (0.04, 0.05):
    print(f"\n인출률 {rate:.0%}  (소진%, 최저 p5, 끝 중앙, 끝 p5, 가장 적은 해 p5, 인출 합계 중앙)")
    for rule in ("W", "GR", "BKG"):
        for a in ORDER:
            r = both[(both.alloc == a) & (both.rate.round(2) == rate) & (both.rule == rule)].iloc[0]
            print(f"  {RULE[rule]:6s} {a:7s} {r.ruin30 * 100:5.2f}% {r.min_w_p05:6.1f} {r.end_w_med:7.0f} {r.end_w_p05:6.0f}"
                  f" {r.min_y_p05:5.2f} {r.spend_med:5.0f}")

print("\n소진이 0이 아닌 칸 (30년 / 20년):")
nz = both[both.ruin30 > 0].sort_values(["rate", "ruin30"])
for _, r in nz.iterrows():
    print(f"  {r.alloc:7s} {r.rate:.0%} {RULE[r.rule]:6s} {r.ruin30 * 100:.2f}% / {r.ruin20 * 100:.2f}%")

print("\n버킷의 값(4%): 실질 고정 대비 버킷 상하한의 변화")
for a in ORDER:
    w = both[(both.alloc == a) & (both.rate.round(2) == 0.04) & (both.rule == "W")].iloc[0]
    b = both[(both.alloc == a) & (both.rate.round(2) == 0.04) & (both.rule == "BKG")].iloc[0]
    print(f"  {a:7s} 끝 p5 {w.end_w_p05:5.0f} -> {b.end_w_p05:5.0f}, 가장 적은 해 {w.min_y_p05:4.2f} -> {b.min_y_p05:4.2f},"
          f" 인출 합계 {w.spend_med:4.0f} -> {b.spend_med:4.0f}")

# 원래 책 23장 본문이 적은 5% 실질 고정 소진 확률(%)과 결과 파일 대조
BOOK_RUIN = {"A": 0.12, "B": 0.12, "D-2": 0.24, "C 올웨더": 0.6, "주식 50%": 2.5}
print("\n원래 책 본문(5% 실질 고정 소진) 대조:")
for a, v in BOOK_RUIN.items():
    r = both[(both.alloc == a) & (both.rate.round(2) == 0.05) & (both.rule == "W")].iloc[0]
    print(f"  {a:7s} 책 {v:.2f}% / 파일 {r.ruin30 * 100:.2f}% -> {'같음' if abs(r.ruin30 * 100 - v) < 0.05 else '다름'}")
print("\n주: C 올웨더의 버킷은 처방의 현금 15%(CD 10 + 국고채3년 5)로 시작하고, 나머지 배분의 버킷은 첫해 인출 2년 치로 시작한다.")
