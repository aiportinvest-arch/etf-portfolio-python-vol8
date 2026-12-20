"""18장: 저장된 일별 평가액(v5_navs)에서 연수익·CER·일 최대낙폭·변동성을 다시 계산해 채점표와 맞댄다.
CER 은 월 수익의 (평균 − 1.5 × 분산) × 12 (위험 회피 계수 3).
사용: ETF_BOOK=<책 시험 폴더> python ch18_recompute.py
"""
import os, sys
from pathlib import Path
import numpy as np
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch18/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
V5 = Path(os.environ["ETF_BOOK"]) / "results" / "v5"
navs = pd.read_parquet(V5 / "v5_navs_primary.parquet")
sc = pd.read_csv(V5 / "v5_scores_primary.csv", encoding="utf-8-sig")
WIN = {"design": ("2007-01-01", "2014-12-31"), "holdout": ("2015-01-01", "2019-12-31"),
       "live": ("2020-01-01", "2026-10-31")}


def metrics(nav, a, b):
    s = nav.loc[a:b]
    prev = nav.loc[:a].iloc[:-1]
    base = prev.iloc[-1] if len(prev) else s.iloc[0]           # 구간 직전 날의 값에서 출발
    x = pd.concat([pd.Series([base], index=[s.index[0] - pd.Timedelta(days=1)]), s])
    dr = x.pct_change().dropna()
    m = x.resample("ME").last()
    mr = m.pct_change().dropna()
    mr.iloc[0] = m.iloc[1] / base - 1
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    return {"ann": (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1,
            "cer": (mr.mean() - 1.5 * mr.var()) * 12,
            "mdd_d": (x / x.cummax() - 1).min(),
            "mdd_m": (m / m.cummax() - 1).min(),
            "vol": dr.std() * np.sqrt(252)}


worst = 0.0
print("후보                 구간     연수익   CER   일MDD  월말MDD  변동성  (다시 계산)")
for col in navs.columns:
    cand = col.split(":")[1]
    r = sc[sc.cand == cand].iloc[0]
    nav = navs[col].dropna()
    for w, (a, b) in WIN.items():
        m = metrics(nav, a, b)
        for k, v in m.items():
            worst = max(worst, abs(v - r[f"{w}_{k}"]))
        print(f"{col:<20} {w:<8}{m['ann'] * 100:7.2f} {m['cer'] * 100:6.2f} {m['mdd_d'] * 100:6.1f} "
              f"{m['mdd_m'] * 100:7.1f} {m['vol'] * 100:6.2f}")
print(f"채점표와의 최대 절대 차이: {worst:.1e}")

# 일 기준 낙폭과 월말 기준 낙폭의 차이(같은 평가액)
nav = navs["B:BREV-O0-S0"].dropna()
m = metrics(nav, *WIN["live"])
print(f"B 처방 실거래: 일 기준 최대낙폭 {m['mdd_d'] * 100:.1f}% · 월말 기준 {m['mdd_m'] * 100:.1f}%")
x = nav.loc["2020-01-01":"2020-12-31"]
dd = x / x.cummax() - 1
print(f"B 처방 2020년 바닥: {dd.idxmin().date()} {dd.min() * 100:.1f}% (고점 {x.loc[:dd.idxmin()].idxmax().date()})")
