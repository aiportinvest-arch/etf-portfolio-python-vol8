"""3장 직접 해 볼 것 2: 시험 엔진의 채점 함수(window_metrics)를 그대로 옮겨 저장된 경로에 다시 돌리고,
저장된 점수표와 맞는지 대조한다. 읽는 파일: results/v2/v2_navs.parquet, v2_scores.csv"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("환경변수 ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results" / "v2"


def window_metrics(nav: pd.Series, a, b):  # sim/engine_v2.py 의 같은 이름 함수와 같은 계산
    s = nav.loc[a:b]; prev = nav.loc[:a].iloc[:-1]
    base = prev.iloc[-1] if len(prev) else s.iloc[0]
    x = pd.concat([pd.Series([base], index=[s.index[0] - pd.Timedelta(days=1)]), s]); dr = x.pct_change().dropna()
    m = x.resample("ME").last(); mr = m.pct_change().dropna()
    mr.iloc[0] = m.iloc[1] / base - 1 if len(m) > 1 else mr.iloc[0]
    dd = x / x.cummax() - 1; ddm = (m / m.cummax() - 1)
    uw, mx = 0, 0
    for v in dd: uw = uw + 1 if v < 0 else 0; mx = max(mx, uw)
    q = dr.quantile(0.05); yrs = (x.index[-1] - x.index[0]).days / 365.25
    return {"ann": float((x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1), "cer": float((mr.mean() - 1.5 * mr.var()) * 12), "mdd_d": float(dd.min()), "mdd_m": float(ddm.min()),
            "underwater_d": mx, "cvar95_d": float(dr[dr <= q].mean()), "vol": float(dr.std() * np.sqrt(252))}


WIN = {"design": ("2007-01-01", "2014-12-31"), "holdout": ("2015-01-01", "2019-12-31"), "live": ("2020-01-01", "2026-10-31")}
NAME = {"A:C100-O0-S0": "주식 100%", "A:C80-O0-S0": "주식 80%", "B:C70-O0-S0": "주식 70%", "C:C50-O0-S0": "주식 50%",
        "A:AREV-O0-S0": "A 코어만", "A:AREV-O0-SR20": "A 처방", "C:CREV-O0-S0": "C 처방"}
navs = pd.read_parquet(R / "v2_navs.parquet")
sc = pd.read_csv(R / "v2_scores.csv")
worst = 0.0
for w, (a, b) in WIN.items():
    print(f"\n[{w} {a[:7]}~{b[:7]}]  연수익   CER   일MDD  월말MDD  수중(거래일)  일CVaR95")
    for col, nm in NAME.items():
        m = window_metrics(navs[col], a, b)
        p, c = col.split(":")
        row = sc[(sc.profile == p) & (sc.cand == c)].iloc[0]
        for k in ("ann", "cer", "mdd_d", "mdd_m", "underwater_d", "cvar95_d"):
            worst = max(worst, abs(m[k] - row[f"{w}_{k}"]))
        print(f"  {nm:<8} {m['ann']:7.1%} {m['cer']:6.1%} {m['mdd_d']:7.1%} {m['mdd_m']:7.1%} {m['underwater_d']:8d} {m['cvar95_d']:10.2%}")
print(f"\n저장된 점수표와의 최대 차이: {worst:.2e}")

full = {nm: window_metrics(navs[col], "2007-01-01", "2026-10-31") for col, nm in NAME.items()}
print("2007-01~2026-10 전체 CER:", {nm: f"{v['cer']:.1%}" for nm, v in full.items()})

# 보험의 말로 읽기: A 처방(위성 있음) 대 A 코어만, 그리고 run_v2.py 의 통과 기준 ①②③
for c in ("AREV-O0-S0", "AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0"):
    r = sc[sc.cand == c].iloc[0]
    prem = (r.holdout_static_cer - r.holdout_cer) * 100
    cut = "없음" if pd.isna(r.crisis_cut_avg) else f"{r.crisis_cut_avg:.1%}"
    print(f"{r.profile} {c:<13} 설계 일MDD {r.design_mdd_d:6.1%} 보류 연수익 {r.holdout_ann:5.1%} 회전율 {r.turnover_ann:4.2f}"
          f" | 보류 보험료 {prem:+.2f}%p 위기 보장 {cut} 상승 포획 {r.upcap_on:.2f}"
          f" | ①{r.c1!s:<5} ②{r.c2!s:<5} ③{r.c3!s:<5} 통과 {r['pass']}")
