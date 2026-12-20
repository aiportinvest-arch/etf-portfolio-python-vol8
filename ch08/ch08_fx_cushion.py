"""8장: 미국 주식(SPY) 낙폭을 달러 기준과 원화 기준으로 나눠 재고, 환율이 위기마다 얼마나 쿠션이 되었는지 본다.
환경변수 ETF_BOOK = 책 시험 폴더(data/us/adjclose.parquet, data/fx/close.parquet 를 읽는다). 미국 가격 출처는 공개 시세."""
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
import pandas as pd

DATA = Path(os.environ["ETF_BOOK"]) / "data"
spy = pd.read_parquet(DATA / "us" / "adjclose.parquet")["SPY"]
fx = pd.read_parquet(DATA / "fx" / "close.parquet")["KRW=X"]          # 원/달러
df = pd.concat({"usd": spy, "fx": fx}, axis=1).dropna()
df["krw"] = df.usd * df.fx
print(f"자료 {df.index[0].date()} ~ {df.index[-1].date()}, {len(df)}일 (두 시세가 모두 있는 날)")


def worst(s):
    dd = s / s.cummax() - 1
    t = dd.idxmin()
    return dd.min(), s.loc[:t].idxmax(), t


CRISES = {"2008년": ("2007-10-01", "2009-06-30"), "2020년": ("2020-01-01", "2020-06-30"), "2022년": ("2022-01-01", "2022-12-31")}
print("\n위기   달러 낙폭(고점→저점)               원화 낙폭(고점→저점)               쿠션   그 사이 원/달러")
for name, (a, b) in CRISES.items():
    x = df.loc[a:b]
    du, pu, tu = worst(x.usd)
    dk, pk, tk = worst(x.krw)
    f0, f1 = x.fx.loc[pu], x.fx.loc[tu]
    print(f"{name}  {du:+.1%} ({pu.date()}→{tu.date()})   {dk:+.1%} ({pk.date()}→{tk.date()})"
          f"   {(dk - du) * 100:4.1f}%p  {f0:,.0f}→{f1:,.0f} ({f1 / f0 - 1:+.0%})")

# 전체 기간에서 달러 기준 큰 하락(-15% 이하) 구간마다 같은 날짜의 원화 낙폭
dd_u = df.usd / df.usd.cummax() - 1
eps, i = [], 0
while i < len(df):
    if dd_u.iloc[i] < -0.15:
        j = i
        while j < len(df) and dd_u.iloc[j] < 0:
            j += 1
        start = df.usd.iloc[:i].idxmax()
        end = dd_u.iloc[i:j].idxmin()
        eps.append((start, end))
        i = j
    else:
        i += 1
print("\n달러 기준 -15% 넘는 하락 구간마다(같은 고점·저점 날짜로 원화 계산)")
for s, e in eps:
    u = df.usd.loc[e] / df.usd.loc[s] - 1
    k = df.krw.loc[e] / df.krw.loc[s] - 1
    print(f"  {s.date()}→{e.date()}  달러 {u:+.1%}  원화 {k:+.1%}  원/달러 {df.fx.loc[e] / df.fx.loc[s] - 1:+.0%}")
print("\n연 단위 상관(달러 SPY 수익 vs 원/달러 변화):",
      round(df.usd.resample("YE").last().pct_change().corr(df.fx.resample("YE").last().pct_change()), 2))
