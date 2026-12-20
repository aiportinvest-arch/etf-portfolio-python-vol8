"""17장: 물가채·원자재 가상 ETF(상장 전 대역 + 상장 후 실제)의 겹침 검증표와 구간별 대역 비율.
사용: ETF_BOOK=<책 시험 폴더> python ch17_virtual.py
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch17/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
V5 = BOOK / "results" / "v5"

# 1) 저장된 겹침 검증표
val = pd.read_csv(V5 / "virtual_validation.csv", encoding="utf-8-sig")
meta = json.loads((V5 / "virtual_meta.json").read_text(encoding="utf-8"))
print("겹침 검증표 (월 수익, 연 수치)")
for _, r in val.iterrows():
    print(f"  {r.pair[:52]:<52} {r.months:4d}개월 상관 {r["corr"]:6.3f} 추적 {r.te_ann * 100:5.2f}% "
          f"대역 {r.ann_virtual * 100:5.2f}% 실제 {r.ann_real * 100:5.2f}% 차 {r.ann_diff * 100:+5.2f}%p")
print("상장 후 실제로 바꾼 날:", meta["TIPS_live_from"], "(물가채),", meta["WTI_live_from"], "(원유·구리 자료 시작)")
print(f"468370 종가만 쓸 때 대역과의 연 차이: {meta['TIPS_clpr_vs_TIPKRW_gap_ann'] * 100:.2f}%p → 분배 몫 보정 {meta['TIPS_dist_added']}")

# 2) 책 본문(원래 책 17.2)의 값과 맞대기
book = {"TIPS virtual(TIP KRW) vs 468370 (+TIP dist share)": (0.953, 0.0014),
        "CMDTY virtual blend vs real blend": (0.958, 0.0212),
        "DBC KRW (stand-in) vs real blend (information)": (0.806, 0.0297)}
for k, (c, d) in book.items():
    r = val[val.pair == k].iloc[0]
    ok = abs(r["corr"] - c) < 5e-4 and abs(r.ann_diff - d) < 5e-5
    print(f"  책 값 대조 {k[:40]:<40} 상관 {c} 차 {d * 100:.2f}%p → {'같음' if ok else '다름'}")

# 3) 시험에 들어간 일별 계열: 구간별 연수익과 '대역 비율'
d = pd.read_parquet(BOOK / "work" / "daily_v5_ko.parquet")
WIN = {"설계": ("2007-01-01", "2014-12-31"), "보류": ("2015-01-01", "2019-12-31"),
       "실거래": ("2020-01-01", "2026-10-31")}
live = {"TIPS": pd.Timestamp(meta["TIPS_live_from"]), "CMDTY": pd.Timestamp(meta["WTI_live_from"])}
print("\n구간별 연수익(원화) · 상장 후 실제 자료 비율")
for col, alt in (("TIPS", "TIPS_S"), ("CMDTY", "CMDTY_S")):
    for wn, (a, b) in WIN.items():
        x = d.loc[a:b]
        yrs = (x.index[-1] - x.index[0]).days / 365.25
        ann = (1 + x[col]).prod() ** (1 / yrs) - 1
        ann_s = (1 + x[alt]).prod() ** (1 / yrs) - 1
        real = (x.index > live[col]).mean()
        print(f"  {col:<6}{wn:<4} 연결 계열 {ann * 100:6.2f}%  전 구간 대역 {ann_s * 100:6.2f}%  실제 비율 {real * 100:5.1f}%")
