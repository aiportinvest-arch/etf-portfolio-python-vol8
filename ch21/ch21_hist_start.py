"""21장: 인출 시작 달 96개(2007-01~2014-12)의 역사 경로에서 수익률 순서 위험을 읽는다.
입력: ETF_BOOK/results/v2/withdraw_v2_hist.csv (시작 달마다 한 줄, 실질 값, 시작 100)"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch21/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
h = pd.read_csv(BOOK / "results" / "v2" / "withdraw_v2_hist.csv")
h = h[h["set"] == "main"].copy()
h["year"] = h["start"].str[:4]
NAME = {"CREV": "C 올웨더", "C50": "주식 50%"}
RULE = {"W": "실질 고정", "GR": "상하한", "BKG": "버킷 상하한"}

print("1) 규칙별 요약 (시작 달 96개, 실질, 시작 100)")
g = h.groupby(["alloc", "rate", "rule"]).agg(n=("start", "count"), ruined=("ruined", "sum"),
                                             min_worst=("min_real_w", "min"), end_med=("end_real_w", "median"),
                                             end_worst=("end_real_w", "min"), miny_worst=("min_y", "min"))
for (a, r, u), row in g.iterrows():
    print(f"  {NAME[a]:6s} {r:.0%} {RULE[u]:6s} 시작 {row.n:2.0f} 소진 {row.ruined:.0f} 최저(최악) {row.min_worst:5.1f}"
          f" 끝 중앙 {row.end_med:5.0f} 끝 최악 {row.end_worst:5.0f} 가장 적은 해 인출(최악) {row.miny_worst:4.2f}")

x = h[(h.rate == 0.04) & (h.rule == "W")]
print("\n2) 4% 실질 고정: 두 시작 달 비교")
for a in ("C50", "CREV"):
    y = x[x.alloc == a].set_index("start")
    for s in ("2007-11", "2009-03"):
        r = y.loc[s]
        print(f"  {NAME[a]:6s} {s} 시작: {r.years:4.1f}년, 실질 최저 {r.min_real_w:5.1f}, 끝 실질 {r.end_real_w:5.0f}")

print("\n3) 4% 실질 고정: 시작 해별 중앙값 (최저 / 끝)")
t = x.groupby(["year", "alloc"]).agg(mn=("min_real_w", "median"), end=("end_real_w", "median")).unstack()
for yr, r in t.iterrows():
    print(f"  {yr}: 주식 50% {r[('mn', 'C50')]:5.1f} / {r[('end', 'C50')]:4.0f}   C 올웨더 {r[('mn', 'CREV')]:5.1f} / {r[('end', 'CREV')]:4.0f}")

print("\n4) 4% 실질 고정: 실질 최저가 가장 낮았던 시작 달 다섯")
for a in ("C50", "CREV"):
    w = x[x.alloc == a].nsmallest(5, "min_real_w")
    print(f"  {NAME[a]:6s} " + ", ".join(f"{s}({m:.1f})" for s, m in zip(w.start, w.min_real_w)))
under90 = x.groupby("alloc").apply(lambda d: (d.min_real_w < 90).sum(), include_groups=False)
print(f"\n5) 실질 최저가 90 아래로 내려간 시작 달 수: 주식 50% {under90['C50']}개, C 올웨더 {under90['CREV']}개 (96개 중)")
