"""24장: 네 처방의 보류·실거래 연수익을 결과 파일에서 읽고, 덜어 읽은 숫자로 20년 뒤 금액과 가장 나빴던 해를 본다.
입력: ETF_BOOK/results/v2_fee2/v2_scores.csv, v2_fee2/v2_navs.parquet (매매 비용 + 실부담비용 반영)
      ETF_BOOK/results/v2/v2_scores.csv (매매 비용만), ETF_BOOK/spec/ledger.jsonl (시험 장부)"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch24/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
PICK = {"A": "AREV-O0-SR20", "B": "BREV-O0-S0", "C": "CREV-O0-S0", "D-2": "D2-O0-S0"}
fee = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv").set_index(["profile", "cand"])
v2 = pd.read_csv(BOOK / "results" / "v2" / "v2_scores.csv").set_index(["profile", "cand"])
key = lambda p: (p[0], PICK[p])

print("1) 보류·실거래 연수익 % (실부담 반영 / 매매 비용만)")
R = {}
for p in PICK:
    f, v = fee.loc[key(p)], v2.loc[key(p)]
    R[p] = (f.holdout_ann, f.live_ann)
    print(f"  {p:4s} 보류 {f.holdout_ann * 100:5.2f} / {v.holdout_ann * 100:5.2f}   실거래 {f.live_ann * 100:5.2f} / {v.live_ann * 100:5.2f}"
          f"   같은 주식 비중 정적 대비 실거래 {(f.live_ann - f.live_static_ann) * 100:+.2f}%p")

print("\n2) 1억 원, 20년: 두 구간 평균에서 덜어 읽기 (억 원)")
for p, (h, l) in R.items():
    m = (h + l) / 2
    cells = [f"{('-%.1f%%p' % cut) if cut else '덜기 전'} {(1 + m - cut / 100) ** 20:5.1f}" for cut in (0.0, 0.5, 1.0, 1.5)]
    print(f"  {p:4s} 평균 {m * 100:5.2f}%  " + "  ".join(cells))

print("\n3) 달력 연도로 가장 나빴던 해 (일별 평가금액의 연말 값으로 계산)")
nav = pd.read_parquet(BOOK / "results" / "v2_fee2" / "v2_navs.parquet")
for p in PICK:
    s = nav[f"{p[0]}:{PICK[p]}"]
    ye = s.groupby(s.index.year).last()
    yr = ye / ye.shift(1).fillna(s.iloc[0]) - 1
    w2 = yr.nsmallest(2)
    print(f"  {p:4s} " + ", ".join(f"{y}년 {r * 100:+.1f}%" for y, r in w2.items())
          + f"  (2008년 {yr.loc[2008] * 100:+.1f}%, 2022년 {yr.loc[2022] * 100:+.1f}%)")

print("\n4) 시험 장부(spec/ledger.jsonl)의 시도 수 N")
for line in (BOOK / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
    e = json.loads(line)
    n = e.get("N", e.get("N_total", e.get("N_after")))
    if n is not None and e["event"] != "spec_v5_ko_results":
        print(f"  seq {e['seq']:2d} {e['event']:34s} N={n}" + (f" (새로 {e['N_new']})" if "N_new" in e else ""))
