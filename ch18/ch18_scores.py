"""18장: 제2부 추가 시험(v5)의 채점표를 읽어 처방과 일곱 칸 변형을 같은 줄에 놓는다.
사용: ETF_BOOK=<책 시험 폴더> python ch18_scores.py
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch18/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
R = Path(os.environ["ETF_BOOK"]) / "results"
p = pd.read_csv(R / "v5" / "v5_scores_primary.csv", encoding="utf-8-sig")
s = pd.read_csv(R / "v5" / "v5_scores_stand.csv", encoding="utf-8-sig")
v2 = pd.read_csv(R / "v2" / "v2_scores.csv", encoding="utf-8-sig")
NAME = {"AREV-O0-SR20": "A 처방", "AAW-O0-SR20": "A 변형", "AAW-O0-S0": "A 변형·위성 없음",
        "BREV-O0-S0": "B 처방", "BAW-O0-S0": "B 변형", "D2-O0-S0": "D-2 처방", "DAW-O0-S0": "D 변형",
        "CREV-O0-S0": "C 처방", "AW5-O0-S0": "정석 5칸", "AW7-O0-S0": "정석형 7칸"}
ORDER = list(NAME)
WIN = {"design": "설계 2007~14", "holdout": "보류 2015~19", "live": "실거래 2020~26.10"}


def row(df, cand):
    return df[df.cand == cand].iloc[0]


for w, title in WIN.items():
    print(f"[{title}] 연수익  변동성  CER    일MDD   정적대비  회전율  수중최장")
    for c in ORDER:
        for tag, df in (("", p), ("(전 구간 대역)", s)):
            if c not in set(df.cand):
                continue
            r = row(df, c)
            ex = (r[f"{w}_ann"] - r[f"{w}_static_ann"]) * 100
            print(f"  {(NAME[c] + tag):<18}{r[f'{w}_ann'] * 100:6.2f} {r[f'{w}_vol'] * 100:6.2f} "
                  f"{r[f'{w}_cer'] * 100:6.2f} {r[f'{w}_mdd_d'] * 100:7.2f} {ex:+7.2f} "
                  f"{r[f'{w}_turn_ann'] * 100:6.0f}% {int(r[f'{w}_underwater_d']):6d}")

print("\n처방 대 일곱 칸 변형: CER 차(처방 − 변형, %p)")
lower = 0
for pre, var in (("AREV-O0-SR20", "AAW-O0-SR20"), ("BREV-O0-S0", "BAW-O0-S0"), ("D2-O0-S0", "DAW-O0-S0")):
    d = [(row(p, pre)[f"{w}_cer"] - row(p, var)[f"{w}_cer"]) * 100 for w in WIN]
    lower += sum(x > 0 for x in d)
    print(f"  {NAME[pre]:<8}" + "  ".join(f"{x:5.2f}" for x in d))
print(f"  변형이 처방보다 CER 이 낮은 칸: {lower} / 9")
print("평균 주식 비중(설계·보류·실거래):",
      {NAME[c]: [int(row(p, c)[f"{w}_avg_eq"]) for w in WIN] for c in ("AREV-O0-SR20", "AAW-O0-SR20", "BREV-O0-S0", "BAW-O0-S0")})

print("\n처방 재실행(v5) 대 2차 시험(v2) 연수익 최대 차이")
for c in ("AREV-O0-SR20", "BREV-O0-S0", "CREV-O0-S0", "D2-O0-S0"):
    m = max(abs(row(p, c)[f"{w}_ann"] - row(v2, c)[f"{w}_ann"]) for w in WIN)
    print(f"  {NAME[c]:<8} {m:.2e}")

print("\n같은 주식 비중 정적 대비 초과(v2, %p)")
pos = zero = 0
for c, n in (("AREV-O0-SR20", "A"), ("BREV-O0-S0", "B"), ("CREV-O0-S0", "C"), ("D2-O0-S0", "D-2"), ("D1-O0-S0", "D-1")):
    r = row(v2, c)
    ex = [(r[f"{w}_ann"] - r[f"{w}_static_ann"]) * 100 for w in WIN]
    pos += sum(round(x, 1) > 0 for x in ex); zero += sum(round(x, 1) == 0 for x in ex)
    print(f"  {n:<4}" + "  ".join(f"{x:+6.2f}" for x in ex))
print(f"  소수 첫째 자리에서 플러스 {pos}칸, 0.0 {zero}칸 (15칸 중)")

print("\n실거래 구간 최대낙폭 구간과 칸별 몫(%p): 정석 올웨더와 C 처방")
cb = pd.read_csv(R / "v5" / "v5_contrib_primary.csv", encoding="utf-8-sig")
SL = ["주식", "장기채", "중기채", "물가채", "금", "원자재", "현금", "리츠"]
for c in ("AW5-O0-S0", "AW7-O0-S0", "CREV-O0-S0"):
    r = row(p, c)
    x = cb[(cb.cand == c) & (cb.window == "live") & (cb.kind == "mdd_episode_contrib")].set_index("slot")["value"]
    print(f"  {NAME[c]:<8}{r['live_mdd_peak']}→{r['live_mdd_trough']} "
          + " ".join(f"{s} {x[s] * 100:+.1f}" for s in SL if s in x) + f" | NAV {x['_nav_mdd_episode'] * 100:.1f}")
