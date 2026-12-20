"""11장: 책 시험 결과 파일에서 처방 B 의 숫자를 다시 읽고 원래 책의 값과 맞춰 본다.

읽는 파일(책 시험 폴더 기준): results/v2/v2_scores.csv, results/v2/v2_pick.json,
results/v2/v2_navs.parquet, results/tax_v2c/after_tax_v2.csv, spec/fees_1114b.json.
환경변수 ETF_BOOK 이 필요하다.
"""
import json, os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없다. 책 시험 폴더가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results"
W = ["design", "holdout", "live"]
CANDS = {"BREV-O0-S0": "B 처방", "BREV-OR2-S0": "B + 이중 신호 덮개", "C70-O0-S0": "주식 70% 정적"}
BUDGET = -0.18

sc = pd.read_csv(RES / "v2/v2_scores.csv").drop_duplicates(["profile", "cand"]).set_index(["profile", "cand"])
print("== 1. 세 구간 (원화, 비용 후, 세전, 일 경로)")
for c, name in CANDS.items():
    r = sc.loc[("B", c)]
    over = [w for w in W if r[f"{w}_mdd_d"] < BUDGET]
    print(f"{name:<14} 연수익 " + " / ".join(f"{r[f'{w}_ann']:.1%}" for w in W)
          + "  일MDD " + " / ".join(f"{r[f'{w}_mdd_d']:.1%}" for w in W)
          + f"  CER {r.full_cer:.1%}  회전율 {r.turnover_ann:.2f}  예산 초과 구간 {over or '없음'}")
b = sc.loc[("B", "BREV-O0-S0")]
print(f"B 연 변동성 {b.design_vol:.2%} / {b.holdout_vol:.2%} / {b.live_vol:.2%},"
      f" 실거래 하위 5% 날 평균 손실 {b.live_cvar95_d:.2%} (정적 70% {sc.loc[('B', 'C70-O0-S0')].live_cvar95_d:.2%})")
print(f"보류 CER {b.holdout_cer:.2%} 대 같은 주식 비중 정적 {b.holdout_static_cer:.2%},"
      f" 위기 낙폭 감소 평균 {b.crisis_cut_avg:.1%}, 켜진 달 상승 포획 {b.upcap_on:.2f}배")
print("기준 ①②③:", "".join("O" if b[k] else "X" for k in ("c1", "c2", "c3")), " 채택(pass):", bool(b["pass"]))
print("v2_pick.json:", json.loads((RES / "v2/v2_pick.json").read_text()))

print("\n== 2. A 와 B 를 같은 잣대로 (같은 주식 비중 정적 대비 연수익 초과, %p)")
for p, c in [("A", "AREV-O0-SR20"), ("B", "BREV-O0-S0")]:
    r = sc.loc[(p, c)]
    print(f"{p}: 보류 {100 * (r.holdout_ann - r.holdout_static_ann):+.2f}  실거래 {100 * (r.live_ann - r.live_static_ann):+.2f}"
          f"  (평균 주식 비중 보류 {r.holdout_avg_eq}%, 실거래 {r.live_avg_eq}%)")

print("\n== 3. 2020년 3월 초과와 회복, 그리고 월말 기준")
nav = pd.read_parquet(RES / "v2/v2_navs.parquet")
for c in ("BREV-O0-S0", "BREV-OR2-S0", "C70-O0-S0"):
    v = nav[f"B:{c}"]
    peak = v[:"2020-02-19"].max()
    fall = v["2020-03-23"] / peak - 1
    after = v["2020-03-24":]
    back = after[after >= peak].index[0]
    live = v["2020-01-01":]
    m = pd.concat([v[:"2019-12-31"].iloc[-1:], live.resample("ME").last()])
    mdd_m = (m / m.cummax() - 1).min()
    fall26 = v["2026-10-26"] / v["2026-06-22"] - 1
    print(f"{CANDS[c]:<14} {fall:.1%} (예산 대비 {100 * (fall - BUDGET):+.1f}%p)  회복 {back.date()}"
          f" ({len(v['2020-03-24':back])}거래일)  실거래 월말 MDD {mdd_m:.1%}  2026-06-22->10-26 {fall26:.1%}")

print("\n== 4. 계좌별 세후 연수익 (1,000만 원 일시 투자)")
tx = pd.read_csv(RES / "tax_v2c/after_tax_v2.csv")
tx = tx[(tx.profile == "B") & (tx.rule == "BREV-O0-S0")]
for acc, g in tx.groupby("account", sort=False):
    g = g.set_index("window")
    print(f"{acc:<18} {g.loc['2015~2019', 'ann']:.2%} / {g.loc['2020~2026.10', 'ann']:.2%}"
          f"  세전보다 낮은 폭 {g.loc['2015~2019', 'drag_pp']:.2f} / {g.loc['2020~2026.10', 'drag_pp']:.2f}%p"
          f"  끝 {g.loc['2020~2026.10', 'end_만원']}만 원, 세금 {g.loc['2020~2026.10', 'tax_만원']}만 원")

print("\n== 5. 보수와 실부담비용 (spec/fees_1114b.json, 연 %)")
fee = json.loads((RES.parent / "spec/fees_1114b.json").read_text(encoding="utf-8"))["kr_cost_pct"]
PICKS = [("TIGERUS500", "360750", 30), ("MSCIDM", "251350", 10), ("K200TR", "278530", 10),
         ("TIGERDIV", "458730", 10), ("KODEXNQ100", "379810", 15), ("KTB10", "148070", 15), ("GOLDKRX", "411060", 10)]
ter = {a: w / 100 * fee[c][0] for a, c, w in PICKS}
allin = {a: w / 100 * (fee[c][2] + fee[c][3]) for a, c, w in PICKS}
for a, c, w in PICKS:
    print(f"{a:<11}{w:>4}%  보수 {fee[c][0]:.4f}  실부담 {fee[c][2] + fee[c][3]:.3f}  몫 {ter[a]:.4f} / {allin[a]:.4f}")
print(f"합계: 보수 연 {sum(ter.values()):.3f}% (MSCIDM 몫 {ter['MSCIDM'] / sum(ter.values()):.0%}),"
      f" 실부담 연 {sum(allin.values()):.3f}% (GOLDKRX+MSCIDM 몫 {(allin['GOLDKRX'] + allin['MSCIDM']) / sum(allin.values()):.0%})")
