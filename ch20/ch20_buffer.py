"""20장: 목돈 완충 — 전체 자산의 20% 를 단기금리에 두면 2020년 3월 하락이 얼마로 줄었나.
B 처방의 일별 평가액(v5_navs)과 시험의 단기금리 일 수익(CASH)을 섞는다. 사고팔지 않는 묶음(되돌리기 없음).
사용: ETF_BOOK=<책 시험 폴더> python ch20_buffer.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch20/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v5" / "v5_navs_primary.parquet")["B:BREV-O0-S0"].dropna()
cash = pd.read_parquet(BOOK / "work" / "daily_v5_ko.parquet")["CASH"]

a, b = "2020-01-01", "2020-12-31"
x = nav.loc[a:b] / nav.loc[:a].iloc[-1]                     # 2019년 마지막 날 = 1
c = (1 + cash.loc[a:b]).cumprod()
c = c.reindex(x.index).ffill()


def mdd(s):
    dd = s / s.cummax() - 1
    t = dd.idxmin()
    return dd.min(), s.loc[:t].idxmax().date(), t.date()


print("2020년, 2019년 말에 나눠 담고 그대로 둔 경우")
for share in (1.0, 0.9, 0.8, 0.7):
    blend = share * x + (1 - share) * c
    d, pk, tr = mdd(blend)
    print(f"  B 처방 {share * 100:3.0f}% + 단기금리 {100 - share * 100:3.0f}%: 최대낙폭 {d * 100:6.2f}% ({pk} → {tr})")
d0, _, _ = mdd(x)
print(f"단순 곱셈 0.8 × {d0 * 100:.1f}% = {0.8 * d0 * 100:.2f}%")
print(f"2020년 단기금리 누적 수익: {(c.iloc[-1] - 1) * 100:.2f}%")
print("B 처방 한도 −18% 와 비교: 80% 섞음은", "안" if mdd(0.8 * x + 0.2 * c)[0] > -0.18 else "밖")

# 같은 방법을 실거래 구간 끝의 하락(2026년)에도 적용: 2025년 말에 나눠 담은 경우
a2, b2 = "2026-01-01", "2026-10-31"
x2 = nav.loc[a2:b2] / nav.loc[:a2].iloc[-1]
c2 = (1 + cash.loc[a2:b2]).cumprod().reindex(x2.index).ffill()
print("\n2026년 1~10월, 2025년 말에 나눠 담고 그대로 둔 경우")
for share in (1.0, 0.8):
    d, pk, tr = mdd(share * x2 + (1 - share) * c2)
    print(f"  B 처방 {share * 100:3.0f}% + 단기금리 {100 - share * 100:3.0f}%: 최대낙폭 {d * 100:6.2f}% ({pk} → {tr})")
