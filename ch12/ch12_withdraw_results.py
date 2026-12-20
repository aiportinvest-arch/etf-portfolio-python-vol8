"""12장: 인출 시험 결과(역사 경로 96개, 다시 뽑기 5,000경로)를 다시 읽는다.

읽는 파일(책 시험 폴더 기준): results/v2/withdraw_v2_hist.csv, results/v2/boot_v2_out.csv
CREV = 전천후 + 현금 15(처방 C), C50 = 주식 50% 정적. W 실질 고정, GR 지출 상하한, BKG 버킷 지출 상하한.
환경변수 ETF_BOOK 이 필요하다.
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없다. 책 시험 폴더가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results/v2"
NAME = {"CREV": "전천후", "C50": "주식 50%", "W": "실질 고정", "GR": "지출 상하한", "BKG": "버킷 지출 상하한"}

h = pd.read_csv(RES / "withdraw_v2_hist.csv")
h = h[h.set == "main"]
print("== 1. 역사 경로: 인출 시작 달", h.start.min(), "~", h.start.max(), f"({h.start.nunique()}개), 시작 100, 실질")
print(f"{'배분':<6}{'규칙':<10}{'률':>4}{'소진':>7}{'최저(최악)':>10}{'끝 중앙':>8}{'끝 최악':>8}{'가장 적은 해 인출':>12}{'기간(년)':>9}")
for (al, rule, rate), g in h.groupby(["alloc", "rule", "rate"]):
    if (al, rule) in (("C50", "GR"), ("C50", "BKG")) or (rule != "W" and rate != 0.04):
        continue
    print(f"{NAME[al]:<6}{NAME[rule]:<10}{rate:>4.0%}{f'{g.ruined.sum()}/{len(g)}':>7}{g.min_real_w.min():>10.0f}"
          f"{g.end_real_w.median():>8.0f}{g.end_real_w.min():>8.0f}{g.min_y.min():>12.2f}"
          f"{g.years.min():>5.1f}~{g.years.max():.1f}")

print("\n== 2. 시작 달이 결과를 가른다 (4% 실질 고정)")
for al in ("C50", "CREV"):
    g = h[(h.alloc == al) & (h.rule == "W") & (h.rate == 0.04)].set_index("start")
    for s in ("2007-11", "2009-03"):
        print(f"{NAME[al]:<6} {s} 시작: 실질 최저 {g.loc[s, 'min_real_w']:.1f}, 끝 실질 {g.loc[s, 'end_real_w']:.0f}")
    worst, best = g.end_real_w.idxmin(), g.end_real_w.idxmax()
    print(f"{'':<6} 끝 자산 가장 적은 시작 {worst} ({g.end_real_w.min():.0f}),"
          f" 가장 많은 시작 {best} ({g.end_real_w.max():.0f})")

b = pd.read_csv(RES / "boot_v2_out.csv")
m = b[b.set == "main"]
print("\n== 3. 다시 뽑기 30년 (5,000경로, 시작 100, 실질)")
print(f"{'배분':<6}{'규칙':<10}{'률':>4}{'30년 소진':>9}{'최저 하위5%':>10}{'끝 중앙':>8}{'끝 하위5%':>9}{'적은 해 하위5%':>12}{'인출 합 중앙':>10}")
for _, r in m.sort_values(["alloc", "rate", "rule"], ascending=[False, True, False]).iterrows():
    print(f"{NAME[r.alloc]:<6}{NAME[r.rule]:<10}{r.rate:>4.0%}{r.ruin30:>9.2%}{r.min_w_p05:>10.0f}"
          f"{r.end_w_med:>8.0f}{r.end_w_p05:>9.0f}{r.min_y_p05:>12.2f}{r.spend_med:>10.0f}")
c4 = m[(m.alloc == "CREV") & (m.rate == 0.04)].set_index("rule")
print(f"전천후 4% 실질 고정의 소진 경로 수: {c4.loc['W', 'ruin30'] * 5000:.0f} / 5000")
print(f"버킷의 값: 끝 하위 5% {c4.loc['W', 'end_w_p05']:.0f} -> {c4.loc['BKG', 'end_w_p05']:.0f},"
      f" 인출 합 중앙 {c4.loc['W', 'spend_med']:.0f} -> {c4.loc['BKG', 'spend_med']:.0f},"
      f" 적은 해 하위5% {c4.loc['W', 'min_y_p05']:.2f} -> {c4.loc['BKG', 'min_y_p05']:.2f}")

print("\n== 4. 커버드콜 분배금만 쓰기 대 전천후 + 버킷 4% (2013-07 이후 자료)")
s = pd.read_csv(RES / "withdraw_v2_hist_summary.csv").set_index("alloc")
cc = b[b.set == "cc_2013span"].set_index("alloc")
for k, lab in (("XYLD_DIST", "커버드콜 분배금만"), ("CREV_BKG4", "전천후 + 버킷 4%")):
    print(f"{lab:<12} 역사({s.loc[k, 'n']}개 시작): 끝 중앙 {s.loc[k, 'end_w_med']:.0f}, 인출 합 중앙 {s.loc[k, 'spend_med']:.0f}"
          f" | 다시 뽑기: 끝 중앙 {cc.loc[k, 'end_w_med']:.0f}, 끝 하위5% {cc.loc[k, 'end_w_p05']:.0f},"
          f" 인출 합 중앙 {cc.loc[k, 'spend_med']:.0f}, 최저 하위5% {cc.loc[k, 'min_w_p05']:.0f}")
