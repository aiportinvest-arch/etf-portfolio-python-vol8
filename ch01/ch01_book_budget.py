"""1장 직접 해 볼 것 3: 책 시험 결과 파일에서 낙폭 예산 판정과 '월말 착시'를 다시 읽는다.
읽는 파일: results/v2/v2_scores.csv, v2_static_daily.csv, v2_navs.parquet, results/v2_fee2/v2_scores.csv"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("환경변수 ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results"
sc = pd.read_csv(R / "v2" / "v2_scores.csv")
fee = pd.read_csv(R / "v2_fee2" / "v2_scores.csv")
PICK = {"A": "AREV-O0-SR20", "B": "BREV-O0-S0", "C": "CREV-O0-S0", "D": "D2-O0-S0"}
WIN = {"design": "설계", "holdout": "보류", "live": "실거래"}

print("성향 처방          예산   설계 일MDD 보류 일MDD 실거래 일MDD  보류 연수익 실거래 연수익 (매매비용+실부담: 보류/실거래)")
for p, cand in PICK.items():
    r = sc[(sc.profile == p) & (sc.cand == cand)].iloc[0]
    f = fee[(fee.profile == p) & (fee.cand == cand)].iloc[0]
    over = [f"{WIN[w]} {(r.budget - r[w + '_mdd_d']) * 100:.1f}%p 초과" for w in WIN if r[w + "_mdd_d"] < r.budget]
    print(f"{p}  {cand:<13} {r.budget:5.0%} {r.design_mdd_d:9.1%} {r.holdout_mdd_d:9.1%} {r.live_mdd_d:10.1%}"
          f" {r.holdout_ann:10.2%} {r.live_ann:11.2%}  ({f.holdout_ann:.2%}/{f.live_ann:.2%})")
    print("   판정:", ", ".join(over) if over else "세 구간 모두 예산 안", "| c1 =", r.c1, "pass =", r["pass"])

st = pd.read_csv(R / "v2" / "v2_static_daily.csv").set_index("static")
print("\n고정 배분: 일 단위 최대낙폭 / 월말 최대낙폭 (차이)")
for s in ("C50", "C60", "C70", "C75", "C80", "C100"):
    row = st.loc[s]
    cells = [f"{WIN[w]} {row[w + '_mdd_d']:.1%}/{row[w + '_mdd_m']:.1%} ({(row[w + '_mdd_m'] - row[w + '_mdd_d']) * 100:.1f}%p)" for w in WIN]
    print(f"  {s:<5}", "  ".join(cells))

# 주식 80% 고정 배분의 실거래 구간 일 경로: 바닥은 언제, 몇 거래일 만에 왔나
nav = pd.read_parquet(R / "v2" / "v2_navs.parquet")["A:C80-O0-S0"]
s = nav.loc["2020-01-01":"2026-10-31"]
base = nav.loc[:"2019-12-31"].iloc[-1]
x = pd.concat([pd.Series([base], index=[s.index[0] - pd.Timedelta(days=1)]), s])
dd = x / x.cummax() - 1
t = dd.idxmin()
pk = x.loc[:t].idxmax()
n_days = len(x.loc[pk:t]) - 1
m = x.resample("ME").last()
mdd_m = (m / m.cummax() - 1).min()
print(f"\n주식 80% 실거래: 일 최대낙폭 {dd.min():.1%} (고점 {pk.date()} -> 바닥 {t.date()}, {n_days}거래일), 월말 {mdd_m:.1%}")
print(f"  같은 구간 연수익 {st.loc['C80', 'live_ann']:.1%}")
print("  바닥이 든 달(2020-03)의 월말 값은 일 단위 고점 대비", f"{(m.loc[t.strftime('%Y-%m')].iloc[0] / x.loc[:t].max() - 1):.1%}")
print(f"  D 처방 보류 연수익: 매매 비용만 {sc[sc.cand == 'D2-O0-S0'].holdout_ann.iloc[0]:.4%}, 실부담 추가 {fee[fee.cand == 'D2-O0-S0'].holdout_ann.iloc[0]:.4%}")

# 실거래 구간에서 예산보다 깊었던 하락 구간을 모두 찾는다(고점 -> 바닥, 회복 전이면 끝까지)
print("\n실거래 구간에서 일 단위로 예산을 넘은 하락 구간")
allnav = pd.read_parquet(R / "v2" / "v2_navs.parquet")
for p, cand in PICK.items():
    bud = sc[(sc.profile == p) & (sc.cand == cand)].budget.iloc[0]
    y = allnav[f"{p}:{cand}"].loc["2020-01-01":"2026-10-31"]
    d = y / y.cummax() - 1
    seg = (d < 0).astype(int).diff().fillna(0).ne(0).cumsum()   # 물속 구간마다 번호
    hits = [(g.idxmin(), g.min()) for _, g in d[d < 0].groupby(seg[d < 0]) if g.min() < bud]
    print(f"  {p} 예산 {bud:.0%}:", "; ".join(f"바닥 {t.date()} {v:.1%}" for t, v in hits) or "없음")
