"""12장: 인출 시험에 들어간 월 수익률 입력이 무엇이었는지 확인한다.

읽는 파일(책 시험 폴더 기준): work/withdraw_v2_inputs.parquet(인출 시험 입력), work/daily_v2.parquet(원화 일 수익률)
시험 코드 sim/run_withdraw_v2.py 7~9행은 전천후(CREV)를 버킷(CASH+KTB3)과 나머지로 나눠 각각 비중을 다시 맞춘다.
환경변수 ETF_BOOK 이 필요하다.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없다. 책 시험 폴더가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
inp = pd.read_parquet(BOOK / "work/withdraw_v2_inputs.parquet")
r = pd.read_parquet(BOOK / "work/daily_v2.parquet").fillna(0.0)
m = (1 + r).groupby(r.index.to_period("M")).prod() - 1
m = m.reindex(inp.index)

CREV = {"US_EQ": .20, "DIV": .10, "KR_EQ": .10, "KTB10": .20, "UST30H": .10,
        "GOLD": .10, "REIT": .05, "CASH": .10, "KTB3": .05}          # spec_v2.json 39행
BUCKET = ("CASH", "KTB3")


def mix(w):
    return sum(m[a] * x for a, x in w.items()) / sum(w.values())


rest = {a: x for a, x in CREV.items() if a not in BUCKET}
cands = {"전천후 9칸 전체(현금 15 포함)": mix(CREV),
         "버킷을 뺀 7칸, 합 1로 다시 맞춤": mix(rest),
         "버킷 2칸(CASH 10 + KTB3 5)": mix({a: CREV[a] for a in BUCKET})}
print("입력 기간:", inp.index[0], "~", inp.index[-1], f"({len(inp)}개월)")
print("\n== 1. 입력 열 G_CREV, K_CREV 는 어느 조합과 같은가 (가장 큰 차이)")
for name, s in cands.items():
    print(f"{name:<24} G_CREV {np.abs(inp['G_CREV'] - s).max():.1e}   K_CREV {np.abs(inp['K_CREV'] - s).max():.1e}")
eq = sum(rest[a] for a in ("US_EQ", "DIV", "KR_EQ")) / sum(rest.values())
print(f"버킷을 뺀 7칸의 주식 몫: {eq:.1%}")

print("\n== 2. 2007-01 ~ 2026-10 월 수익률로 본 세 조합 (매달 비중 재조정, 매매 비용 없음, 원화, 세전)")
win = slice(pd.Period("2007-01", "M"), pd.Period("2026-10", "M"))
rows = {"G_CREV(실질 고정·지출 상하한에 쓰인 것)": inp["G_CREV"],
        "전천후 9칸 전체": cands["전천후 9칸 전체(현금 15 포함)"],
        "G_C50(주식 50% 정적)": inp["G_C50"]}
for name, s in rows.items():
    x = s[win]
    ann = (1 + x).prod() ** (12 / len(x)) - 1
    vol = x.std() * 12 ** 0.5
    nav = (1 + x).cumprod()
    mdd = (nav / nav.cummax() - 1).min()
    print(f"{name:<30} 연수익 {ann:.2%}  연 변동성 {vol:.2%}  월말 최대낙폭 {mdd:.1%}")
print("\n버킷 규칙(BKG)만 버킷 15를 따로 들고 시작한다(run_withdraw_v2.py 12행, wcore.py 7행).")
