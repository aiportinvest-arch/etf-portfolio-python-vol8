"""7장: 시험 결과표(v2_scores.csv)에서 A 성향 후보 18개를 읽어 위성의 효과를 표로 본다.
환경변수 ETF_BOOK = 책 시험 폴더(sim/, results/ 를 가진 폴더)."""
import csv
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
rows = list(csv.DictReader(open(BOOK / "results" / "v2" / "v2_scores.csv", encoding="utf-8-sig")))
A = [r for r in rows if r["profile"] == "A"]
f = lambda r, k: float(r[k])
pc = lambda x: f"{x * 100:5.1f}"

print(f"A 후보 {len(A)}개, 예산(일 MDD) {A[0]['budget']}")
print("후보            설계  보류 실거래 | 설계MDD 보류MDD 실거래MDD | 전체CER 회전율 포획  보장  | ①②③ 통과")
for r in A:
    ok = "".join("O" if r[c] == "True" else "x" for c in ("c1", "c2", "c3"))
    print(f"{r['cand']:<14} {pc(f(r, 'design_ann'))} {pc(f(r, 'holdout_ann'))} {pc(f(r, 'live_ann'))} |"
          f" {pc(f(r, 'design_mdd_d'))}  {pc(f(r, 'holdout_mdd_d'))}   {pc(f(r, 'live_mdd_d'))}   |"
          f" {pc(f(r, 'full_cer'))}  {f(r, 'turnover_ann'):5.2f} {f(r, 'upcap_on'):5.2f} {pc(f(r, 'crisis_cut_avg'))} | {ok}  {r['pass']}")

passed = sorted([r for r in A if r["pass"] == "True"], key=lambda r: -f(r, "full_cer"))
print("\n세 기준 통과:", len(passed), "개 ->", ", ".join(r["cand"] for r in passed))
print("전체 CER 1위(처방):", passed[0]["cand"])

# 위성을 붙이기 전과 뒤: 같은 코어·같은 덮개끼리 짝을 지어 차이를 본다
print("\n같은 코어·덮개에서 위성(SR20) - 위성 없음(S0)")
print("코어-덮개   보류 연수익 차  설계 일MDD 차  회전율 차  포획 차")
by = {r["cand"]: r for r in A}
for c in ("AREV", "C80", "C100"):
    for o in ("O0", "OV", "OG"):
        s, n = by[f"{c}-{o}-SR20"], by[f"{c}-{o}-S0"]
        print(f"{c}-{o:<6} {(f(s, 'holdout_ann') - f(n, 'holdout_ann')) * 100:+11.2f}%p"
              f" {(f(s, 'design_mdd_d') - f(n, 'design_mdd_d')) * 100:+12.2f}%p"
              f" {f(s, 'turnover_ann') - f(n, 'turnover_ann'):+10.2f} {f(s, 'upcap_on') - f(n, 'upcap_on'):+8.2f}")

# 책 7장 표의 숫자와 대조
book = {"AREV-O0-SR20": (10.6, 12.3, 16.2, 11.1, -15.8, -14.4, -20.7, 1.11),
        "AREV-O0-S0": (10.8, 11.1, 16.6, 11.1, -20.0, -12.8, -22.3, 0.22),
        "C80-O0-S0": (9.1, 9.7, 15.5, 9.6, -25.1, -12.8, -25.1, 0.22)}
keys = ("design_ann", "holdout_ann", "live_ann", "full_cer", "design_mdd_d", "holdout_mdd_d", "live_mdd_d")
print("\n책 표와 대조(소수 첫째 자리 반올림)")
for cand, vals in book.items():
    got = tuple(round(f(by[cand], k) * 100, 1) for k in keys) + (round(f(by[cand], "turnover_ann"), 2),)
    print(f"{cand:<14} {'일치' if got == vals else '다름'} {got}")
r = by["AREV-O0-SR20"]
print("\nA 처방 위기 구간(정적 기준선이 15% 넘게 빠진 구간):")
for e in r["crisis_eps"].split(";"):
    print("  ", e)
print(f"설계 구간 최고점 아래 최장 거래일: 위성 {r['design_underwater_d']}, 위성 없음 {by['AREV-O0-S0']['design_underwater_d']},"
      f" 주식 80% {by['C80-O0-S0']['design_underwater_d']}")

# 1차(봉인) 설계 구간 시험: 위성 SM(상위 3개)·SD(듀얼) 대 S0(위성 없음)
d1 = list(csv.DictReader(open(BOOK / "results" / "design_sealed" / "design_all.csv", encoding="utf-8-sig")))
print(f"\n1차 설계 구간(2007~2014) 후보 {len(d1)}개")
for s in ("S0", "SM", "SD"):
    g = [r for r in d1 if r["sat"] == s]
    print(f"  {s}: {len(g)}개, 평균 CER {sum(f(r, 'cer') for r in g) / len(g):.2%}, 평균 회전율 {sum(f(r, 'turnover_ann') for r in g) / len(g):.2f},"
          f" 위성 켜진 달 비중 {max(f(r, 'sat_on_share') for r in g):.0%}")
for p in "ABCD":
    top = [r for r in d1 if r["profile"] == p and r["rank_ok"] and float(r["rank_ok"]) == 1.0]
    print(f"  {p} 1순위: " + ", ".join(f"{r['core']}-{r['overlay']}-{r['sat']}" for r in top))
