"""19장: A 처방·위성 없는 같은 코어·주식 80% 정적의 달력 연도 수익과 두 번의 큰 낙폭.
저장된 2차 시험 일별 평가액(v2_navs)을 읽는다. 사용: ETF_BOOK=<책 시험 폴더> python ch19_years.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
navs = pd.read_parquet(Path(os.environ["ETF_BOOK"]) / "results" / "v2" / "v2_navs.parquet")
COLS = {"A:AREV-O0-SR20": "A 처방", "A:AREV-O0-S0": "위성 없는 코어", "A:C80-O0-S0": "주식 80% 정적"}
nv = navs[list(COLS)].dropna()

# 1) 달력 연도 수익(2026 은 10월 말까지)
ye = nv.resample("YE").last()
first = nv.iloc[[0]].copy(); first.index = [nv.index[0] - pd.Timedelta(days=1)]
first.iloc[0] = 1.0                                    # 평가액은 1 에서 출발
yr = pd.concat([first, ye]).pct_change().dropna()
yr.index = yr.index.year
print("달력 연도 수익(%)")
print("연도  " + "  ".join(f"{v:>10}" for v in COLS.values()))
for y, r in yr.iterrows():
    print(f"{y}  " + "  ".join(f"{r[c] * 100:10.1f}" for c in COLS))
for name, (a, b) in {"설계": (2007, 2014), "보류": (2015, 2019), "실거래": (2020, 2026)}.items():
    s = yr.loc[a:b, "A:AREV-O0-SR20"]
    print(f"A 처방 {name} 구간 가장 낮은 해: {s.idxmin()}년 {s.min() * 100:+.1f}%")


# 2) 고점→저점 구간의 낙폭과, 저점에서 직전 고점을 되찾기까지의 거래일
def episode(x, peak_day, trough_day):
    pk = x.loc[:peak_day].max()
    depth = x.loc[trough_day] / pk - 1
    after = x.loc[trough_day:]
    back = after[after >= pk]
    days = len(after.loc[:back.index[0]]) - 1 if len(back) else None
    return depth, days


print("\n구간 낙폭(직전 최고점 기준)과 회복 거래일")
for a, b in (("2020-02-19", "2020-03-23"), ("2026-06-22", "2026-10-26")):
    cells = []
    for c, n in COLS.items():
        d, k = episode(nv[c], a, b)
        cells.append(f"{n} {d * 100:6.1f}% / {'회복 안 됨' if k is None else str(k) + '거래일'}")
    print(f"{a} → {b}: " + " | ".join(cells))

# 3) 실거래 구간 일 기준 최대낙폭의 날짜(구간 안 최고점 기준)
for c, n in COLS.items():
    x = nv[c].loc["2020-01-01":]
    dd = x / x.cummax() - 1
    t = dd.idxmin()
    print(f"{n}: 실거래 구간 최대낙폭 {dd.min() * 100:.1f}% (고점 {x.loc[:t].idxmax().date()}, 저점 {t.date()})")
