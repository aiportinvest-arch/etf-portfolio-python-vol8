"""19장: A 처방과 일곱 칸 A 변형의 칸별 기여(연 기여·최대낙폭 구간 기여)와 계좌별 세후 연수익.
사용: ETF_BOOK=<책 시험 폴더> python ch19_contrib.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
V5 = Path(os.environ["ETF_BOOK"]) / "results" / "v5"
cb = pd.read_csv(V5 / "v5_contrib_primary.csv", encoding="utf-8-sig")
sc = pd.read_csv(V5 / "v5_scores_primary.csv", encoding="utf-8-sig")
tax = pd.read_csv(V5 / "tax" / "after_tax_v2.csv", encoding="utf-8-sig")
SLOTS = ["주식", "장기채", "중기채", "물가채", "금", "원자재", "현금"]
CANDS = {"AREV-O0-SR20": "A 처방", "AAW-O0-SR20": "A 변형", "AAW-O0-S0": "A 변형·위성 없음"}
WIN = {"design": "설계", "holdout": "보류", "live": "실거래"}

for kind, title, tot in (("annual_contrib", "연 기여(%p)", "_nav_ann"),
                         ("mdd_episode_contrib", "최대낙폭 구간 기여(%p)", "_nav_mdd_episode")):
    print(f"[{title}]  " + "".join(f"{s:>7}" for s in SLOTS) + "     합   NAV")
    for w, wn in WIN.items():
        for c, n in CANDS.items():
            x = cb[(cb.cand == c) & (cb.window == w) & (cb.kind == kind)].set_index("slot")["value"]
            vals = [x.get(s) for s in SLOTS]
            cells = "".join("      —" if v is None else f"{v * 100:7.2f}" for v in vals)
            total = sum(v for v in vals if v is not None)
            print(f"  {wn} {n:<12}{cells} {total * 100:6.2f} {x[tot] * 100:6.2f}")
    print()

print("최대낙폭 구간(고점 → 저점)")
for c, n in CANDS.items():
    r = sc[sc.cand == c].iloc[0]
    print(f"  {n:<12}" + "  ".join(f"{WIN[w]} {r[w + '_mdd_peak']}→{r[w + '_mdd_trough']}" for w in WIN))

print("\n계좌별 세후 연수익(%, 1,000만 원 일시 투자·구간 끝 전액 인출)")
ACC = ["pretax", "general", "us_direct", "ISA", "pension_credit132", "pension_credit165", "pension_no_credit"]
print("  " + " " * 24 + "".join(f"{a[:10]:>11}" for a in ACC))
for win in ("2015~2019", "2020~2026.10"):
    for c, n in CANDS.items():
        t = tax[(tax.rule == c) & (tax.window == win)].set_index("account")["ann"]
        print(f"  {win:<13}{n:<12}" + "".join(f"{t[a] * 100:11.2f}" for a in ACC))
g = tax[(tax.rule == "AREV-O0-SR20")].pivot(index="window", columns="account", values="ann")
print("A 처방 일반계좌가 세전보다 낮은 폭(%p):", (g["pretax"] - g["general"]).mul(100).round(2).to_dict())
