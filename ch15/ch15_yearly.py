"""15장: 출간 뒤 공개할 '맞은 해와 틀린 해' 형식을 시험 결과(v2_fee2 일 평가액)로 미리 만들어 본다.

처방마다 해마다의 수익과 같은 성향 비교 기준의 수익, 그해 일 최대낙폭이 예산을 넘었는지를 한 줄씩 적는다.
"""
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
P = {"A": ("A:AREV-O0-SR20", "A:C80-O0-S0", -0.25), "B": ("B:BREV-O0-S0", "B:C70-O0-S0", -0.18),
     "C": ("C:CREV-O0-S0", "C:C50-O0-S0", -0.12), "D-2": ("D:D2-O0-S0", "D:CDC-O0-S0", -0.15)}


def year_table(rx, bx, budget):
    s, b = nav[rx], nav[bx]
    ye_s, ye_b = s.groupby(s.index.year).last(), b.groupby(b.index.year).last()
    rows = []
    for y in ye_s.index:
        prev_s = ye_s.get(y - 1, s.iloc[0])
        prev_b = ye_b.get(y - 1, b.iloc[0])
        part = s.loc[str(y)]
        path = pd.concat([pd.Series([prev_s]), part.reset_index(drop=True)])
        mdd = float((path / path.cummax() - 1).min())   # 그해 안에서 잰 일 최대낙폭
        rows.append((y, ye_s[y] / prev_s - 1, ye_b[y] / prev_b - 1, mdd, mdd < budget))
    return rows


print("== 1. 해마다 처방 대 비교 기준(%, 2007 은 1월 3일부터, 2026 은 10월 말까지)")
summary = {}
for k, (rx, bx, bud) in P.items():
    rows = year_table(rx, bx, bud)
    win = sum(r[1] > r[2] for r in rows)
    over = [r[0] for r in rows if r[4]]
    summary[k] = (win, len(rows), over)
    if k == "D-2":
        print(f"{'해':<5}{'D-2':>7}{'정적70':>8}{'차이':>7}{'그해 일MDD':>11}  예산 넘음")
        for y, a, b, m, o in rows:
            print(f"{y:<5}{a * 100:>7.1f}{b * 100:>8.1f}{(a - b) * 100:>7.1f}{m * 100:>11.1f}  {'예' if o else ''}")

print("\n== 2. 처방별 요약: 비교 기준보다 나았던 해, 일 MDD 가 예산을 넘은 해")
for k, (win, n, over) in summary.items():
    print(f"{k:<4} {win}/{n}해 앞섬, 예산 넘은 해: {over if over else '없음'}")

print("\n== 3. 출발점 표(보류·실거래 구간, 2020-03-23 저점 뒤 회복)")
scores = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv", encoding="utf-8-sig").drop_duplicates("cand").set_index("cand")
cols = {"A": "A:AREV-O0-SR20", "B": "B:BREV-O0-S0", "C": "C:CREV-O0-S0", "D-2": "D:D2-O0-S0", "D-1": "D:D1-O0-S0",
        "정적80": "A:C80-O0-S0", "정적70": "D:CDC-O0-S0", "정적50": "C:C50-O0-S0"}
print(f"{'':<6}{'보류MDD':>8}{'실거래MDD':>9}{'보류연':>7}{'실거래연':>8}  회복")
for k, c in cols.items():
    sc = scores.loc[c.split(":")[1]]
    s = nav[c].loc["2020-01-01":]
    low = s.loc["2020-03-01":"2020-03-31"].idxmin()
    after = s.loc[low:]
    rec = after[after >= s.loc[:low].max()].index[0]
    print(f"{k:<6}{sc.holdout_mdd_d:>8.1%}{sc.live_mdd_d:>9.1%}{sc.holdout_ann:>7.1%}{sc.live_ann:>8.1%}"
          f"  {len(after.loc[:rec]) - 1}거래일({rec.date()})")
