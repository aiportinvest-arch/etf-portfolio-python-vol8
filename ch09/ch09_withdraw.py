"""9장: 인출 규칙 세 가지(실질 고정 W, 지출 상하한 GR, 버킷 가드레일 BKG)를 한 경로용으로 다시 짜서
시험 입력(work/withdraw_v2_inputs.parquet)의 역사 경로 96개로 돌리고, 시험 결과 요약과 부트스트랩 결과를 함께 본다.
환경변수 ETF_BOOK = 책 시험 폴더."""
import csv
import os
import sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 이 없습니다. 책 시험 폴더가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
import pandas as pd

BOOK = Path(os.environ["ETF_BOOK"])
inp = pd.read_parquet(BOOK / "work" / "withdraw_v2_inputs.parquet")     # 월 수익: 성장 몫 G, 버킷 몫 K, 물가 INFL


def path(G, K, INF, rate, rule, bk0):
    """시작 100. 반환: 소진 여부, 실질 최저, 끝 실질, 실질 인출 합계, 가장 적은 해 실질 인출."""
    sp = rate * 100
    bucket = (100 * bk0 if bk0 else 2 * sp) if rule == "BKG" else 0.0
    grow, cpi, peak, frozen = 100 - bucket, 1.0, 100 - bucket, False
    minw, spent, years, cum, ruin = 100.0, 0.0, [], [], False
    for t in range(len(G)):
        if t % 12 == 0 and t > 0:
            y_inf = cum[t - 1] / (cum[t - 13] if t >= 13 else 1.0)          # 지난 12개월 물가
            yr = 1.0
            for x in G[t - 12:t]:
                yr *= 1 + x
            if rule == "W":
                sp *= y_inf
            elif rule == "GR":                                           # ±20% 경계를 넘으면 10% 조정
                sp *= y_inf
                now = sp / max(grow + bucket, 1e-9)
                sp = sp * 0.9 if now > rate * 1.2 else sp * 1.1 if now < rate * 0.8 else sp
            else:                                                        # BKG: 멈춘 해는 물가 인상 없음
                sp = sp if frozen else sp * y_inf
                frozen = False
                if yr - 1 > 0.08:                                        # 좋은 해에 버킷을 2년 치로
                    mv = min(max(2 * sp - bucket, 0), max(grow, 0))
                    grow, bucket = grow - mv, bucket + mv
        cpi *= 1 + INF[t]
        cum.append(cpi)
        grow *= 1 + G[t]
        bucket *= 1 + K[t]
        peak = max(peak, grow)
        m = sp / 12
        if rule == "BKG":
            tr12 = 1.0
            for x in G[max(0, t - 11):t + 1]:
                tr12 *= 1 + x
            bad = grow / peak - 1 < -0.05 or tr12 - 1 < 0                # 나쁜 때는 주식을 팔지 않고 버킷에서
            frozen = frozen or bad
            use_b = min(bucket, m) if bad else 0.0
            bucket -= use_b
            grow -= m - use_b
        else:
            grow -= m
        if grow + bucket <= 0:
            ruin = True
            break
        spent += m / cpi
        years.append(m / cpi)
        minw = min(minw, (grow + bucket) / cpi)
    ann = [sum(years[i:i + 12]) for i in range(0, len(years) // 12 * 12, 12)]
    return ruin, minw, (grow + bucket) / cpi, spent, min(ann)


BK0 = {"C50": None, "CREV": 0.15}
summ = {(r["alloc"], r["rate"], r["rule"]): r for r in csv.DictReader(open(BOOK / "results" / "v2" / "withdraw_v2_hist_summary.csv", encoding="utf-8-sig")) if r["set"] == "main"}
starts = pd.period_range("2007-01", "2014-12", freq="M")
print("역사 경로: 시작 달 2007-01~2014-12 (96개), 각 경로 2026-10 까지")
print("배분  인출률 규칙 | 소진  실질 최저(최악/중앙)  끝 실질(중앙)  가장 적은 해(최악) | 시험 요약: 최저 최악, 끝 중앙")
for alloc in ("C50", "CREV"):
    for rate in (0.04, 0.05):
        for rule in ("W", "GR", "BKG"):
            res = []
            for s in starts:
                x = inp.loc[s:]
                res.append(path(x["G_" + alloc].values, x["K_" + alloc].values, x["INFL"].values, rate, rule, BK0[alloc]))
            mins = sorted(r[1] for r in res)
            ends = sorted(r[2] for r in res)
            ref = summ[(alloc, str(rate), rule)]
            print(f"{alloc:<5} {rate:.0%}   {rule:<3} | {sum(r[0] for r in res):2d}   {mins[0]:6.1f} / {mins[47] / 2 + mins[48] / 2:5.1f}"
                  f"        {ends[47] / 2 + ends[48] / 2:6.1f}        {min(r[4] for r in res):5.2f}"
                  f"       | {float(ref['min_w_worst']):6.1f}  {float(ref['end_w_med']):6.1f}")

print("\n30년 부트스트랩(시험 결과 파일, 5,000경로, 평균 6개월 블록)")
print("배분  인출률 규칙 | 30년 소진  실질 최저 p5  끝 중앙  끝 p5  가장 적은 해 p5  인출 합계 중앙")
for r in csv.DictReader(open(BOOK / "results" / "v2" / "boot_v2_out.csv", encoding="utf-8-sig")):
    if r["set"] == "main":
        print(f"{r['alloc']:<5} {float(r['rate']):.0%}   {r['rule']:<3} | {float(r['ruin30']):7.2%}   {float(r['min_w_p05']):8.0f}"
              f"   {float(r['end_w_med']):6.0f} {float(r['end_w_p05']):6.0f}   {float(r['min_y_p05']):8.2f}     {float(r['spend_med']):8.0f}")
    else:
        print(f"[커버드콜 비교 2013~] {r['alloc']:<10} 끝 중앙 {float(r['end_w_med']):.0f}, 끝 p5 {float(r['end_w_p05']):.0f},"
              f" 실질 최저 p5 {float(r['min_w_p05']):.0f}, 인출 합계 중앙 {float(r['spend_med']):.0f}")
