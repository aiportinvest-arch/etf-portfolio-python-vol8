"""14장: 책 시험 엔진(sim/engine_v2.py)을 그대로 불러 다섯 처방의 월별 운용 기록을 만들고,
거래가 일어난 달이 '분기 말'인지 '국면 전환'인지 나누어 센다. 시험 폴더에는 아무것도 쓰지 않는다.
"""
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK(책 시험 폴더)이 없다. 시험 폴더가 없으면 ch14/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
os.environ["V2_DATA"] = "daily_v2_fee2.parquet"      # 실부담비용 반영 판(v2_fee2)과 같은 입력
sys.dont_write_bytecode = True
sys.path.insert(0, str(BOOK / "sim"))
import engine_v2 as E  # noqa: E402
import pandas as pd    # noqa: E402

D = E.DataV2()
RULES = [("A", "AREV", "O0", "SR20"), ("B", "BREV", "O0", "S0"), ("C", "CREV", "O0", "S0"),
         ("D-1", "D1", "O0", "S0"), ("D-2", "D2", "O0", "S0")]
scores = pd.read_csv(BOOK / "results" / "v2_fee2" / "v2_scores.csv", encoding="utf-8-sig").drop_duplicates("cand").set_index("cand")

print(f"{'처방':<5}{'달':>4}{'켜짐':>5}{'전환':>5}{'거래달':>6}{'분기말':>6}{'전환만':>6}"
      f"{'회전(분기말)':>11}{'회전(전환)':>10}{'연회전':>7}{'장부값':>7}")
logs = {}
for name, core, ovl, sat in RULES:
    nav, log = E.run(name[0], core, ovl, sat, D)
    lg = pd.DataFrame(log)
    lg["t"] = pd.to_datetime(lg["t"])               # t = 보유하는 달, 판단은 그 앞 달 마지막 거래일 종가
    lg["decide"] = lg["t"].shift(1)
    lg["switch"] = lg["on"] != lg["on"].shift(1)
    lg.loc[0, "switch"] = False                      # 첫 달은 처음 사는 달
    lg["qend"] = lg["decide"].dt.month.isin([3, 6, 9, 12])   # 판단한 날이 분기 말(3·6·9·12월)인가
    traded = lg["turn"] > 0
    first = lg.index == 0
    q_turn = lg.loc[traded & lg.qend & ~first, "turn"].sum()
    s_turn = lg.loc[traded & ~lg.qend & ~first, "turn"].sum()
    yrs = len(lg) / 12
    ann = lg["turn"].sum() / yrs
    book = scores.loc[f"{core}-{ovl}-{sat}", "turnover_ann"]
    print(f"{name:<5}{len(lg):>4}{int(lg.on.sum()):>5}{int(lg.switch.sum()):>5}{int(traded.sum()):>6}"
          f"{int((traded & lg.qend).sum()):>6}{int((traded & ~lg.qend & ~first).sum()):>6}"
          f"{q_turn / yrs:>11.2f}{s_turn / yrs:>10.2f}{ann:>7.2f}{book:>7.2f}")
    logs[name] = lg

print("\n첫 달(2007-01)의 처음 매수 회전 1.00 은 연회전에 들어 있다(238개월이면 연 0.05).")

print("\n== D-2 의 국면 전환 달(실거래 구간 2020-01 ~ 2026-10)")
lg = logs["D-2"]
sw = lg[lg.switch & (lg.t >= "2020-01-01")]
for _, row in sw.iterrows():
    w = row["w"]
    state = "켜짐" if row["on"] else "꺼짐"
    print(f"{row.decide.date()} 판단 -> {state}: NQ {w.get('NQ', 0):.2f}  MIX {w.get('MIX', 0):.2f}  "
          f"KTB10 {w.get('KTB10', 0):.2f}  CASH {w.get('CASH', 0):.2f}  회전 {row.turn:.2f}")

print("\n== D-2 월별 기록의 마지막 여섯 줄")
for _, row in lg.tail(6).iterrows():
    print(f"{row['decide'].date()} 판단, {row['t'].date()} 까지 보유  켜짐={row['on']!s:<5} 주식 몫 {row['eq']:.3f}  회전 {row['turn']:.2f}")
