"""2장 직접 해 볼 것 1: 시험 후보 140종 목록과 대역 대조 파일을 직접 센다.
읽는 파일: data/kr/selected.csv, data/kr/_universe_list_*.csv, work/overlap_check.json, work/daily_v2_src.json"""
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("환경변수 ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
B = Path(os.environ["ETF_BOOK"])
KR = B / "data" / "kr"

print("상장 목록의 행 수(기준일별)")
for f in sorted(KR.glob("_universe_list_*.csv")):
    with f.open(encoding="utf-8-sig") as fh:
        print(f"  {f.stem[-8:]}: {sum(1 for _ in csv.DictReader(fh))}종")

with (KR / "selected.csv").open(encoding="utf-8-sig") as fh:
    rows = list(csv.DictReader(fh))
print(f"\n선정 {len(rows)}종, 2020-01-02 목록에 있던 것 {sum(r['in2020'] == 'True' for r in rows)}종")
for col in ("asset_class", "structure", "region"):
    print(f"  {col}:", dict(Counter(r[col] for r in rows).most_common()))
print("  bucket(분류) 18개:")
for b, n in Counter(r["bucket"] for r in rows).most_common():
    print(f"    {b:<22} {n}")

# 선정 코드(scripts/kr_step2.py)의 분류별 정원 Q 와 실제 선정 수를 맞대 본다
Q = {"kr_broad_size": 11, "kr_sector_theme": 13, "kr_div_factor": 7, "us_broad": 11, "us_sector_theme": 7,
     "us_div_factor": 5, "dev_global": 6, "em_country": 11, "foreign_div_factor": 2, "kr_bond": 11,
     "money_market": 7, "us_bond": 11, "other_bond": 3, "gold_commodity": 8, "reit_infra": 5, "fx": 3,
     "income": 9, "multi_asset": 6, "lev_inv": 8}
got = Counter(r["bucket"] for r in rows)
print(f"\n정원 합계 {sum(Q.values())}, 선정 {len(rows)}; 정원을 못 채운 분류:",
      {b: f"{got.get(b, 0)}/{q}" for b, q in Q.items() if got.get(b, 0) < q})
# 같은 분류 안에서 같은 기초지수(환헤지 여부 따로)는 최대 몇 개 남았나
same = Counter((r["bucket"], r["bssIdxIdxNm"] or r["srtnCd"], r["structure"] == "fx_hedged(H)") for r in rows)
print("같은 분류·같은 기초지수 묶음의 최대 개수:", max(same.values()),
      "| 2개인 묶음 수:", sum(v == 2 for v in same.values()))
print("선정 사유 예:", rows[0]["reason"])

ov = json.loads((B / "work" / "overlap_check.json").read_text(encoding="utf-8"))
src = json.loads((B / "work" / "daily_v2_src.json").read_text(encoding="utf-8"))
print(f"\n국내 주식 배당 보정: 월 {ov['div_adj_month']:.5f}, 연 {ov['div_adj_ann']:.2%} (겹친 달 {ov['div_overlap_months']}개)")
print("대역 대 실제 ETF (월 수익률 기준)")
for k, v in ov.items():
    if isinstance(v, dict) and "corr" in v:
        print(f"  {k:<18} 종목 {v['code']}  {v['months']:>3}개월  상관 {v['corr']:.3f}"
              f"  연 추적 차이 {v['te_ann']:.1%}  연 평균 차이 {v['mean_diff_ann']:+.2%}  ({v['from']}부터)")
m = src["mix_twin_vs_284430"]
print(f"  {'MIX_vs_284430':<18} {m['months']:>3}개월  상관 {m['corr']:.3f}  연 추적 차이 {m['te_ann']:.1%}  연 평균 차이 {m['mean_diff_ann']:+.2%}")
print("실제 ETF로 바꾼 시작일:", src["live_from"])
print("시험 일 자료:", src["first"], "~", src["last"], f"({src['rows']}행)")

# 선정 종목의 일 시세 파일(data/kr/hist/<종목코드>.parquet)에서 이력이 시작된 해를 센다
import pandas as pd
first = {r["srtnCd"]: pd.read_parquet(KR / "hist" / f"{r['srtnCd']}.parquet", columns=["date"])["date"].min() for r in rows}
print("\n이력이 시작된 해:", dict(sorted(Counter(d.year for d in first.values()).items())))
late = sorted((d, r["itmsNm"]) for r in rows for c, d in first.items() if c == r["srtnCd"] and d.year >= 2023)
print("2023년 이후 시작:", [f"{n}({d.date()})" for d, n in late])

# 보수 공시 파일: 실부담 = 총보수(A+B, TER) + 매매중개수수료(D)
fee = json.loads((B / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))
cost = {c: (v[2], v[2] + v[3], v[0]) for c, v in fee["kr_cost_pct"].items()}
print(f"\n보수 공시 {len(cost)}종 (단위 연 %): 보수 합계 {min(v[2] for v in cost.values())}~{max(v[2] for v in cost.values())},"
      f" 실부담 {min(v[1] for v in cost.values()):.3f}~{max(v[1] for v in cost.values()):.3f}")
for c in ("360750", "379810", "357870", "381180"):
    print(f"  {c}: 보수 합계 {cost[c][2]}  TER {cost[c][0]}  실부담 {cost[c][1]:.3f}")
