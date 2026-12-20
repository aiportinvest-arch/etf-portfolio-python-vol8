# ch04_fx_cushion.py - 위기별 SPY 낙폭을 달러 기준과 원화 기준으로 다시 잰다(그림 4-6 대조)
# 읽는 자료: ETF_BOOK/data/us/adjclose.parquet(SPY 수정주가), ETF_BOOK/data/fx/close.parquet(KRW=X, 원/달러)
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])

spy = pd.read_parquet(BOOK / "data" / "us" / "adjclose.parquet")["SPY"].dropna()
fx = pd.read_parquet(BOOK / "data" / "fx" / "close.parquet")["KRW=X"].dropna()
fx = fx.reindex(spy.index).ffill()          # 미국 거래일에 맞추고, 빈 날은 직전 환율
krw = spy * fx                              # 원화로 산 SPY 의 가치

CRISES = [("2008년 금융위기", "2007-10-01", "2009-12-31"),
          ("2020년 코로나 급락", "2020-01-01", "2020-12-31"),
          ("2022년 금리 인상기", "2022-01-01", "2022-12-31")]
BOOK_VALUES = {"2008년 금융위기": (-55.2, -27.9), "2020년 코로나 급락": (-33.7, -30.2),
               "2022년 금리 인상기": (-24.5, -17.6)}


def worst_drawdown(x):
    """구간 안 최대낙폭과 그 고점·저점 날짜"""
    dd = x / x.cummax() - 1
    trough = dd.idxmin()
    peak = x.loc[:trough].idxmax()
    return dd.min(), peak, trough


print("위기 | 달러 낙폭 | 원화 낙폭 | 쿠션 | 책 값(달러/원화) | 일치")
rows = []
for name, a, b in CRISES:
    d_usd, p_usd, t_usd = worst_drawdown(spy[a:b])
    d_krw, p_krw, t_krw = worst_drawdown(krw[a:b])
    cushion = (d_krw - d_usd) * 100
    bu, bk = BOOK_VALUES[name]
    ok = round(d_usd * 100, 1) == bu and round(d_krw * 100, 1) == bk
    print(f"{name} | {d_usd:+.1%} | {d_krw:+.1%} | {cushion:.1f}%p | {bu}/{bk} | {'같음' if ok else '다름'}")
    rows.append((name, p_usd, t_usd, p_krw, t_krw))

print()
print("고점·저점 날짜와 그 사이 원/달러 변화(달러 기준 낙폭 구간)")
for name, p_usd, t_usd, p_krw, t_krw in rows:
    f0, f1 = fx.loc[p_usd], fx.loc[t_usd]
    print(f"{name}: 달러 고점 {p_usd.date()} -> 저점 {t_usd.date()}, "
          f"원/달러 {f0:,.0f} -> {f1:,.0f} ({f1 / f0 - 1:+.1%})")
    print(f"{'':>12}원화 고점 {p_krw.date()} -> 저점 {t_krw.date()}")

print()
print("같은 날 고점·저점이라고 단순화하면 필요한 원화 약세 = (1+원화낙폭)/(1+달러낙폭)-1")
for name, a, b in CRISES:
    d_usd = worst_drawdown(spy[a:b])[0]
    d_krw = worst_drawdown(krw[a:b])[0]
    print(f"{name}: {(1 + d_krw) / (1 + d_usd) - 1:+.1%}")
