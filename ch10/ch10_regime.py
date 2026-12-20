"""10장: 책 시험 엔진의 국면 판정(regime_on)과 위성 종목 고르기(pick2)를 다시 계산한다.

읽는 파일(책 시험 폴더 기준): work/daily_v2.parquet(원화 일 수익률), data/us/adjclose.parquet(SPY 달러 종가)
시험 엔진 sim/engine_v2.py 37~47행의 규칙을 그대로 옮겼다. 환경변수 ETF_BOOK 이 필요하다.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없다. 책 시험 폴더가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
r = pd.read_parquet(BOOK / "work/daily_v2.parquet").fillna(0.0)
spy = pd.read_parquet(BOOK / "data/us/adjclose.parquet")["SPY"].reindex(r.index).ffill()
me = pd.DatetimeIndex(r.groupby(r.index.to_period("M")).apply(lambda x: x.index[-1]).values)
mret = (1 + r).groupby(r.index.to_period("M")).prod() - 1
mret.index = me
SAT_POOL = ("NQ", "SOX", "TECH", "GROW", "KR_EQ")


def regime(t):
    """켜짐 = SPY(달러)가 200일 평균 위 + 12-1개월 수익 > 0 + 60일 변동성 < 25%."""
    s = spy.loc[:t]
    if len(s) < 260:
        return False, np.nan, np.nan, np.nan
    su = s.resample("ME").last().pct_change().dropna()
    mom = (1 + su.iloc[-12:-1]).prod() - 1
    vol = s.pct_change().iloc[-60:].std() * np.sqrt(252)
    gap = s.iloc[-1] / s.iloc[-200:].mean() - 1
    return bool(gap > 0 and mom > 0 and vol < 0.25), gap, mom, vol


def scores(t):
    """성장 바구니 다섯 칸의 (12-1 수익 + 6-1 수익) / 2, 원화 기준."""
    m = mret.loc[:t, list(SAT_POOL)]
    return {a: (((1 + m[a].iloc[-12:-1]).prod() - 1) + ((1 + m[a].iloc[-6:-1]).prod() - 1)) / 2
            for a in SAT_POOL}


print("== 결정일(월말)의 국면 판정. 결정은 다음 달 보유를 정한다")
print(f"{'결정일':<12}{'200일선 대비':>10}{'12-1 수익':>10}{'60일 변동성':>11}  판정")
for a, b in [("2020-01-01", "2020-07-31"), ("2026-03-01", "2026-09-30")]:
    for t in me[(me >= a) & (me <= b)]:
        on, gap, mom, vol = regime(t)
        print(f"{t.date()!s:<12}{gap:>10.1%}{mom:>10.1%}{vol:>11.1%}  {'켜짐' if on else '꺼짐'}")
    print("-" * 52)

t = me[me <= "2026-09-30"][-1]
sc = scores(t)
print(f"\n== {t.date()} 성장 바구니 점수 (분기 말이라 위성 종목을 다시 고르는 달)")
for a, v in sorted(sc.items(), key=lambda kv: -kv[1]):
    print(f"{a:<6} {v:+.1%}")
top2 = sorted(sorted(sc, key=sc.get, reverse=True)[:2])
print("상위 2개:", top2, "-> 국내 실행 K200TR(KR_EQ), TIGERSEMI(SOX)")

print("\n== 2007-01 ~ 2026-10 보유 달 가운데 국면이 켜진 달")
dec = me[(me >= "2006-12-01") & (me <= "2026-09-30")]
hold = (dec.to_period("M") + 1)                     # 결정일 다음 달이 보유 달
flags = pd.Series([regime(t)[0] for t in dec], index=hold)
print(f"켜짐 {flags.sum()}달 / {len(flags)}달 ({flags.mean():.0%})")
switch = int((flags != flags.shift()).iloc[1:].sum())
print(f"켜짐<->꺼짐 전환 {switch}번 (한 해 평균 {switch / (len(flags) / 12):.1f}번)")
for y0, y1 in [(2007, 2014), (2015, 2019), (2020, 2026)]:
    f = flags[(flags.index.year >= y0) & (flags.index.year <= y1)]
    print(f"  {y0}~{y1}: 켜짐 {f.sum()}달 / {len(f)}달 ({f.mean():.0%})")
