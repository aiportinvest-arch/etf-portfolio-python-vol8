"""10장: 책 시험 결과 파일에서 처방 A 의 숫자를 다시 읽고, 원래 책의 값과 맞춰 본다.

읽는 파일(책 시험 폴더 기준): results/v2/v2_scores.csv, results/pocket/pocket.csv,
results/tax_v2c/after_tax_v2.csv, results/v2/v2_navs.parquet, spec/fees_1114b.json.
환경변수 ETF_BOOK 이 필요하다.
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없다. 책 시험 폴더가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
W = ["design", "holdout", "live"]
CANDS = {"AREV-O0-SR20": "A 처방", "AREV-O0-S0": "위성 없는 코어", "C80-O0-S0": "주식 80% 정적"}
# 원래 책 10장 표의 값(%, 소수 첫째 자리)
BOOK = {"AREV-O0-SR20": [10.6, 12.3, 16.2, -15.8, -14.4, -20.7, 11.1],
        "AREV-O0-S0": [10.8, 11.1, 16.6, -20.0, -12.8, -22.3, 11.1],
        "C80-O0-S0": [9.1, 9.7, 15.5, -25.1, -12.8, -25.1, 9.6]}

sc = pd.read_csv(RES / "v2/v2_scores.csv").drop_duplicates(["profile", "cand"])
sc = sc[sc.profile == "A"].set_index("cand")
print("== 1. 세 구간 연수익·일 최대낙폭·전체 CER (원화, 비용 후, 세전)")
for c, name in CANDS.items():
    r = sc.loc[c]
    vals = [r[f"{w}_ann"] * 100 for w in W] + [r[f"{w}_mdd_d"] * 100 for w in W] + [r.full_cer * 100]
    same = all(abs(round(v, 1) - b) < 0.05 for v, b in zip(vals, BOOK[c]))
    print(f"{name:<9} 연수익 " + " / ".join(f"{v:.1f}" for v in vals[:3])
          + "  일MDD " + " / ".join(f"{v:.1f}" for v in vals[3:6])
          + f"  CER {vals[6]:.1f}  회전율 {r.turnover_ann:.2f}  기준 {'O' if r.c1 else 'X'}{'O' if r.c2 else 'X'}{'O' if r.c3 else 'X'}"
          + f"  책과 {'일치' if same else '다름'}")
a = sc.loc["AREV-O0-SR20"]
print(f"보류 CER: A {a.holdout_cer:.2%} 대 같은 주식 비중 정적 {a.holdout_static_cer:.2%}")
print(f"위기 구간 낙폭 감소 평균 {a.crisis_cut_avg:.1%}, 국면 켜진 달 상승 포획 {a.upcap_on:.2f}배")
print(f"연 변동성 설계/보류/실거래 {a.design_vol:.2%} / {a.holdout_vol:.2%} / {a.live_vol:.2%}")

print("\n== 2. 단기 주머니 규칙(1차 시험) 연수익과 최대낙폭")
pk = pd.read_csv(RES / "pocket/pocket.csv")
tab = pk.pivot(index="rule", columns="window", values="ann")[W] * 100
mdd = pk.pivot(index="rule", columns="window", values="mdd")[W] * 100
for rule in ["BRK", "BRK+STOP", "REV", "REV+STOP", "LEV", "LEV+STOP", "HOLD(same assets)", "HOLD(leveraged)"]:
    print(f"{rule:<18}" + "".join(f"{tab.loc[rule, w]:>8.1f}({mdd.loc[rule, w]:>4.0f})" for w in W))
hold = tab.loc["HOLD(same assets)"]
wins = [r for r in ["BRK", "REV", "LEV"] if all(tab.loc[r, w] > hold[w] for w in W)]
print("세 구간 모두 '같은 자산 그냥 보유'를 이긴 규칙:", wins or "없음")

print("\n== 3. 계좌별 세후 연수익 (1,000만 원 일시 투자)")
tx = pd.read_csv(RES / "tax_v2c/after_tax_v2.csv")
tx = tx[(tx.profile == "A") & (tx.rule == "AREV-O0-SR20")]
for acc, g in tx.groupby("account", sort=False):
    g = g.set_index("window")
    print(f"{acc:<18} 2015~2019 {g.loc['2015~2019', 'ann']:.2%}  2020~2026.10 {g.loc['2020~2026.10', 'ann']:.2%}"
          f"  끝 {g.loc['2020~2026.10', 'end_만원']}만 원 / 세금 {g.loc['2020~2026.10', 'tax_만원']}만 원")

print("\n== 4. 일 경로에서 두 하락 구간과 회복")
nav = pd.read_parquet(RES / "v2/v2_navs.parquet")
for c, name in CANDS.items():
    v = nav[f"A:{c}"]
    fall = v["2020-03-23"] / v[:"2020-02-19"].max() - 1
    peak = v[:"2020-03-23"].max()
    after = v["2020-03-24":]
    back = after[after >= peak].index[0]
    days = len(v["2020-03-24":back])
    fall26 = v["2026-10-26"] / v["2026-06-22"] - 1
    print(f"{name:<9} 2020-02-19->03-23 {fall:.1%}, 회복 {back.date()} ({days}거래일), 2026-06-22->10-26 {fall26:.1%}")

print("\n== 5. 보수와 실부담비용 (spec/fees_1114b.json, 연 %)")
fee = json.loads((RES.parent / "spec/fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
CODE = {"TIGERUS500": "360750", "KODEXNQ100": "379810", "K200TR": "278530", "KTB10": "148070",
        "GOLDKRX": "411060", "TIGERSEMI": "381180", "CD91": "357870"}
PARTS = {"코어 80": [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 10), ("KTB10", 12), ("GOLDKRX", 8)],
         "위성 20": [("K200TR", 10), ("TIGERSEMI", 10)]}
for a, code in CODE.items():
    f = fee[code]
    print(f"{a:<11} 보수 {f[0]:.4f}  실부담(TER+매매중개) {f[2] + f[3]:.3f}")
for part, picks in PARTS.items():
    ter = sum(w / 100 * fee[CODE[a]][0] for a, w in picks)
    allin = sum(w / 100 * fee[CODE[a]][2] + w / 100 * fee[CODE[a]][3] for a, w in picks)
    print(f"{part}: 보수 몫 연 {ter:.3f}%, 실부담 몫 연 {allin:.3f}%")
