"""8장: 계좌별 세후 시험 결과(results/tax_v2c)와 실부담비용 반영 전후 채점(results/v2, v2_fee2)을 읽어 책의 표와 대조한다.
환경변수 ETF_BOOK = 책 시험 폴더."""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig")))

# 1) 실부담비용을 넣기 전(v2)과 뒤(v2_fee2)의 연수익 차이
PRES = {"A": ("A", "AREV-O0-SR20"), "B": ("B", "BREV-O0-S0"), "C": ("C", "CREV-O0-S0"),
        "D-2": ("D", "D2-O0-S0"), "D-1": ("D", "D1-O0-S0")}
base = {(r["profile"], r["cand"]): r for r in read(RES / "v2" / "v2_scores.csv")}
fee = {(r["profile"], r["cand"]): r for r in read(RES / "v2_fee2" / "v2_scores.csv")}
print("실부담비용 반영 - 미반영 (연수익 %p)")
print("처방   설계   보류  실거래  전체CER | 위험 한도 확인 c1(전/후)")
for name, key in PRES.items():
    d = [(float(fee[key][k]) - float(base[key][k])) * 100 for k in ("design_ann", "holdout_ann", "live_ann", "full_cer")]
    print(f"{name:<5}" + "".join(f"{x:+7.2f}" for x in d) + f"  | {base[key]['c1']}/{fee[key]['c1']}")

# 2) 계좌별 세후 연수익
rows = read(RES / "tax_v2c" / "after_tax_v2.csv")
ACC = {"pretax": "세전", "general": "일반(국내 상장)", "us_direct": "일반(미국 주식만 미국 상장)", "ISA": "ISA",
       "pension_credit132": "연금(공제 13.2%)", "pension_credit165": "연금(공제 16.5%)", "pension_no_credit": "연금(공제 없음)"}
NAME = {"A": "A", "B": "B", "C": "C", "D": "D-2"}
tab = {(r["profile"], r["window"], r["account"]): r for r in rows}
wins = ("2015~2019", "2020~2026.10")
print("\n계좌별 세후 연수익(%), 1,000만 원 일시 투자·구간 끝 전부 인출")
print(f"{'계좌':<26}{'구간':<14}" + "".join(f"{NAME[p]:>8}" for p in "ABCD"))
for ac, lab in ACC.items():
    for w in wins:
        print(f"{lab:<26}{w:<14}" + "".join(f"{float(tab[(p, w, ac)]['ann']) * 100:8.2f}" for p in "ABCD"))

drag = defaultdict(list)
for (p, w, ac), r in tab.items():
    drag[ac].append(-float(r["drag_pp"]))
print("\n세전 대비 연수익 차이(%p), 네 처방·두 구간의 범위")
for ac, lab in ACC.items():
    if ac != "pretax":
        print(f"  {lab:<26} {min(drag[ac]):+.2f} ~ {max(drag[ac]):+.2f}")
print("\n일반(국내 상장)에서 낸 세금(만 원)과 끝 금액(만 원)")
for p in "ABCD":
    for w in wins:
        g, pre = tab[(p, w, "general")], tab[(p, w, "pretax")]
        print(f"  {NAME[p]:<4}{w:<14} 세금 {int(g['tax_만원']):4d}  끝 금액 {int(g['end_만원']):5d} (세전 {int(pre['end_만원'])})")

# 3) 시험에 넣은 국내 ETF 비용(spec/fees_1114b.json): 실부담 = 보수 합계 + 기타비용 + 매매·중개수수료
fees = json.loads((RES.parent / "spec" / "fees_1114b.json").read_text(encoding="utf-8"))
print("\n국내 ETF 비용(연 %): 코드  보수합계  기타비용  매매중개  실부담  실부담/보수")
for code, (a, b, ter, d) in sorted(fees["kr_cost_pct"].items(), key=lambda kv: kv[1][2] + kv[1][3]):
    print(f"  {code}  {a:7.4f}  {b:7.4f}  {d:7.4f}  {ter + d:6.3f}  {(ter + d) / a:6.1f}배")
print("미국 상장 ETF 보수(연 %):", ", ".join(f"{k} {v}" for k, v in fees["us_er_pct"].items()))
