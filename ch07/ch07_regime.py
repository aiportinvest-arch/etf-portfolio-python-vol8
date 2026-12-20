"""7장: 국면 위성의 켜짐 조건과 '상위 2개' 고르기를 직접 다시 짜서, 시험 엔진(engine_v2.py)의 판정과 맞춰 본다.
환경변수 ETF_BOOK = 책 시험 폴더(sim/, work/, data/ 를 가진 폴더). 그 폴더에는 아무것도 쓰지 않는다."""
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(BOOK / "sim"))
import numpy as np
import pandas as pd
import engine_v2 as E          # 시험 엔진(읽기만): 판정 대조용

r = pd.read_parquet(BOOK / "work" / "daily_v2.parquet").fillna(0.0)          # 자산별 원화 일 수익률
spy = pd.read_parquet(BOOK / "data" / "us" / "adjclose.parquet")["SPY"].reindex(r.index).ffill()   # 달러 수정종가
me = pd.DatetimeIndex(r.groupby(r.index.to_period("M")).apply(lambda x: x.index[-1]).values)      # 월 마지막 거래일
mret = (1 + r).groupby(r.index.to_period("M")).prod() - 1
mret.index = me
POOL = ("NQ", "SOX", "TECH", "GROW", "KR_EQ")      # 성장 바구니 다섯


def regime_on(t):
    s = spy.loc[:t]
    if len(s) < 260:
        return False
    above = s.iloc[-1] > s.iloc[-200:].mean()                       # ① 200거래일 평균 위
    su = s.resample("ME").last().pct_change().dropna()
    mom = (1 + su.iloc[-12:-1]).prod() - 1                           # ② 달러 12-1 수익 > 0
    vol = s.pct_change().iloc[-60:].std() * np.sqrt(252)            # ③ 60거래일 변동성 < 25%
    return bool(above and mom > 0 and vol < 0.25), above, mom > 0, vol < 0.25


def pick2(t):
    m = mret.loc[:t, list(POOL)]
    score = {a: ((1 + m[a].iloc[-12:-1]).prod() - 1 + (1 + m[a].iloc[-6:-1]).prod() - 1) / 2 for a in POOL}
    return tuple(sorted(sorted(score, key=score.get, reverse=True)[:2])), score


D = E.DataV2()
months = [t for t in me if pd.Timestamp("2007-01") <= t.to_period("M").to_timestamp() <= pd.Timestamp("2026-10")]
decide = [me[list(me).index(months[0]) - 1]] + months[:-1]          # 각 달은 지난달 말 종가로 정한다
rows, names, diff = [], None, 0
for d, t in zip(decide, months):
    on, c1, c2, c3 = regime_on(d)
    if names is None or d.month % 3 == 0:
        names, _ = pick2(d)
    diff += on != E.regime_on(D, d)
    rows.append((t, on, c1, c2, c3, names))
df = pd.DataFrame(rows, columns=["t", "on", "ma200", "mom", "vol", "names"]).set_index("t")
print(f"판정한 달 {len(df)}개, 시험 엔진과 켜짐 판정이 다른 달: {diff}개")
for wn, (a, b) in {"설계 2007~2014": ("2007", "2014"), "보류 2015~2019": ("2015", "2019"),
                   "실거래 2020~2026.10": ("2020", "2026"), "전체": ("2007", "2026")}.items():
    x = df.loc[a:b]
    print(f"{wn:<18} 켜진 달 {x.on.sum():3d}/{len(x):3d} ({x.on.mean():.0%})")
print("\n꺼진 달의 원인(조건별로 못 넘은 달 수, 겹침 포함)")
off = df[~df.on]
print(f"  200일 평균 아래 {(~off.ma200).sum()}, 12-1 수익 음수 {(~off.mom).sum()}, 60일 변동성 25% 이상 {(~off.vol).sum()}")
spells = (df.on != df.on.shift()).cumsum()
runs = df.groupby(spells).on.agg(["first", "size"])
print(f"켜짐 구간 {int(runs['first'].sum())}번(평균 {runs[runs['first']]['size'].mean():.1f}개월), "
      f"꺼짐 구간 {int((~runs['first']).sum())}번(평균 {runs[~runs['first']]['size'].mean():.1f}개월)")
print("\n분기마다 고른 두 자리(켜진 달만 셈)")
for k, v in Counter(df[df.on].names).most_common():
    print(f"  {'+'.join(k):<12} {v}개월")
print("\n최근 여섯 달")
for t, x in df.tail(6).iterrows():
    print(f"  {t.date()} 켜짐={x.on!s:<5} 조건(200일,12-1,변동성)={x.ma200!s:<5}{x.mom!s:<6}{x.vol!s:<6} 위성={'+'.join(x.names)}")
last = me[-1]
on, *_ = regime_on(last)
nm, sc = pick2(last)
print(f"\n{last.date()} 종가 기준: 켜짐={on}, 점수 " + ", ".join(f"{a} {v:+.1%}" for a, v in sorted(sc.items(), key=lambda kv: -kv[1])))
print("다음 분기에 담을 두 자리:", "+".join(nm))
