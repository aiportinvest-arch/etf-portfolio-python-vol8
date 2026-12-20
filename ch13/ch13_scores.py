"""13장: 책 시험 결과(results/v2, v2_fee2)에서 D 성향 다섯 규칙의 숫자를 꺼내 원래 책 13장 표와 맞춰 본다.

v2 = 매매 비용만 반영, v2_fee2 = 국내 ETF 실부담비용까지 반영한 재채점.
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
RULES = ["D2-O0-S0", "D2-OT-S0", "D2-OG-S0", "D1-O0-S0", "CDC-O0-S0"]


def load(sub):
    df = pd.read_csv(BOOK / "results" / sub / "v2_scores.csv", encoding="utf-8-sig")
    return df[df.profile == "D"].set_index("cand").loc[RULES]


v2, fee = load("v2"), load("v2_fee2")
print("== 1. 구간별 연수익·일 최대낙폭 (v2_fee2, %)")
print(f"{'규칙':<10}{'설계':>6}{'보류':>6}{'실거래':>7}{'설계MDD':>8}{'보류MDD':>8}{'실거래MDD':>9}")
for r in RULES:
    x = fee.loc[r] * 100
    print(f"{r:<10}{x.design_ann:>6.1f}{x.holdout_ann:>6.1f}{x.live_ann:>7.1f}"
          f"{x.design_mdd_d:>8.1f}{x.holdout_mdd_d:>8.1f}{x.live_mdd_d:>9.1f}")

print("\n== 2. 전 구간 CER·회전율·위기 낙폭 감소(두 결과 파일 비교)")
print(f"{'규칙':<10}{'CER v2':>8}{'CER fee2':>9}{'회전 v2':>8}{'회전 fee2':>9}{'위기감소':>8}  c1 c2 c3")
for r in RULES:
    a, b = v2.loc[r], fee.loc[r]
    flags = " ".join("O" if b[c] else "X" for c in ("c1", "c2", "c3"))
    print(f"{r:<10}{a.full_cer:>8.2%}{b.full_cer:>9.2%}{a.turnover_ann:>8.2f}{b.turnover_ann:>9.2f}"
          f"{b.crisis_cut_avg:>8.0%}  {flags}")
print("같은 주식 비중 정적과 비교한 위기 구간(D-2):", fee.loc["D2-O0-S0", "crisis_eps"])
print("실거래 연 변동성: D-2 {:.1%}, D-1 {:.1%}, 주식 70% 정적 {:.1%}".format(
    *(fee.loc[r, "live_vol"] for r in ("D2-O0-S0", "D1-O0-S0", "CDC-O0-S0"))))

print("\n== 3. 선택 결과 파일(v2_pick.json)")
for sub in ("v2", "v2_fee2"):
    pick = json.loads((BOOK / "results" / sub / "v2_pick.json").read_text(encoding="utf-8"))
    print(f"{sub:<8}", pick)

print("\n== 4. 원래 책 13장 표와 대조")
book = {("D2-O0-S0", "full_cer"): 9.4, ("D2-O0-S0", "holdout_ann"): 9.9, ("D2-O0-S0", "live_ann"): 12.4,
        ("D1-O0-S0", "full_cer"): 9.0, ("D2-O0-S0", "live_mdd_d"): -16.9, ("D1-O0-S0", "live_mdd_d"): -16.1}
for (r, col), want in book.items():
    got_v2, got_fee = v2.loc[r, col] * 100, fee.loc[r, col] * 100
    tag = "같음" if round(got_fee, 1) == want else "다름"
    print(f"{r} {col:<12} 책 {want:>5}  v2 {got_v2:>6.2f}  fee2 {got_fee:>6.2f}  -> fee2 기준 {tag}")

print("\n== 5. 국내 ETF 비용(연 %): 총보수와 실부담(TER+매매중개)")
code = {"TIGERUS500": "360750", "MSCIDM": "251350", "KODEXNQ100": "379810", "GOLDKRX": "411060",
        "MIX5050": "284430", "CD91": "357870", "KTB10": "148070"}
ter = json.loads((BOOK / "spec" / "fees_1114.json").read_text(encoding="utf-8"))["kr_ter_pct"]
allin = json.loads((BOOK / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
mix = {"D-2": {"TIGERUS500": 30, "MSCIDM": 15, "KODEXNQ100": 15, "GOLDKRX": 10, "MIX5050": 25, "CD91": 5},
       "D-1": {"TIGERUS500": 30, "MSCIDM": 15, "KODEXNQ100": 15, "GOLDKRX": 10, "KTB10": 20, "CD91": 10}}
for a, c in code.items():
    print(f"{a:<11} 총보수 {ter[c]:.4f}  실부담 {allin[c][2] + allin[c][3]:.4f}")
for name, w in mix.items():
    t = sum(w[a] / 100 * ter[code[a]] for a in w)
    s = sum(w[a] / 100 * (allin[code[a]][2] + allin[code[a]][3]) for a in w)
    print(f"{name}: 가중 총보수 {t:.3f}%, 가중 실부담 {s:.3f}%")

print("\n== 6. D-2 계좌별 세후 연수익(tax_v2c, 1,000만 원 일시 투자)")
tx = pd.read_csv(BOOK / "results" / "tax_v2c" / "after_tax_v2.csv", encoding="utf-8-sig")
tx = tx[tx.rule == "D2-O0-S0"].pivot(index="account", columns="window", values="ann") * 100
print(tx.round(2).to_string())
