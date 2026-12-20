"""15장: 사이트의 사전 등록 기록(data/etf/prereg.json)을 읽어 판정 상태를 다시 계산하고,
화면 문구(i18n/ko.json)와 등록 매개변수, 소스 폴더의 등록부 파일을 맞춰 본다. 끝으로 가격 누출 점검 두 겹을 돌린다.
"""
import json
import os
import re
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
pre = json.loads((SITE / "data" / "etf" / "prereg.json").read_text(encoding="utf-8"))
reg = pre["registry"]

print("== 1. 공개 파일의 등록부와 상태")
print("자료 기준일", pre["asof"], "/ 등록일", reg["registered"], "/ 평가 기간", reg["evaluation_months"], "개월")
need = reg["evaluation_months"] * 21                      # derive_etf.py:249 와 같은 환산
oos = pre["out_of_sample_days_so_far"]
print(f"표본 밖 거래일 {oos} / 필요 {need} -> 다시 계산한 상태: {'evaluation pending' if oos < need else 'due'}"
      f" (파일 값: {pre['status']})")
for s in reg["studies"]:
    print(f"  {s['id']} {s['asset']:<9} {s['rule']:<9} {s['metric']:<22} {s['params']}")
print("표본 내 탐색 결과는 다른 키(exploratory_in_sample)에 따로 있다")
for k, o in pre["exploratory_in_sample"].items():
    for tk, r in o.items():
        a, b = r["strategy"], r["buy_hold"]
        print(f"  {k:<10} {tk}: 규칙 연 {a['cagr']:+.1%} 낙폭 {a['mdd']:.1%} 샤프 {a['sharpe0']:.2f}"
              f" | 그냥 보유 연 {b['cagr']:+.1%} 낙폭 {b['mdd']:.1%} 샤프 {b['sharpe0']:.2f}  ({r['from']}~{r['to']})")
keys = sorted({tk for o in pre["exploratory_in_sample"].values() for tk in o})
print("탐색 결과의 키:", keys, "/ research.html:35 가 그냥 보유 줄을 붙이는 키: t40 ->", "있음" if "t40" in keys else "없음")

print("\n== 2. 화면 문구와 등록 매개변수")
ko = json.loads((SITE / "i18n" / "ko.json").read_text(encoding="utf-8"))
for key in ("res.h.H1", "res.h.H3"):
    nums = re.findall(r"(\d+)(%|일)", ko[key])
    print(f"{key}: 문구 속 숫자 {nums}")
print("등록값: H1 target =", reg["studies"][0]["params"]["target"], "/ H3 vol_window =", reg["studies"][2]["params"]["vol_window"])

print("\n== 3. 소스 폴더의 등록부 파일(pipeline/registry_etf.json)과 공개 파일의 등록부")
src_reg = json.loads((SITE / "pipeline" / "registry_etf.json").read_text(encoding="utf-8"))
print("소스 파일:", src_reg["registered"], [s["asset"] for s in src_reg["studies"]])
print("공개 파일:", reg["registered"], [s["asset"] for s in reg["studies"]])
print("같은 등록부인가:", src_reg == reg)

print("\n== 4. 누출 점검 ① 값: derive_etf.py:414 의 정규식(가상의 마지막 가격 241.93)")
px = 241.93
pat = rf"(?<![\d.])({re.escape(f'{px:.2f}')}|{round(px)}\.0+)(?![\d])"
print("정규식:", pat)
for txt in ['{"cur_dd":-0.432}', '{"x":241.93}', '{"x":242.0}', '{"x":1241.93}', '{"x":241.935}', '{"x":242}']:
    print(f"{txt:<20} {'누출로 잡음' if re.search(pat, txt) else '통과'}")

print("\n== 5. 누출 점검 ② 이름: build.py:117 의 금지 키를 공개 파일 data/etf/*.json 에 적용")
FORBID = {"close", "price", "ohlc", "open", "high", "low", "o", "h", "l", "qv_med30", "qv_med365", "amihud90", "adj_close", "last_price"}


def walk(o, found, where):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in FORBID:
                found.append(f"{where}:{k}")
            walk(v, found, where)
    elif isinstance(o, list):
        for v in o:
            walk(v, found, where)


files = sorted((SITE / "data" / "etf").glob("*.json"))
found = []
for f in files:
    walk(json.loads(f.read_text(encoding="utf-8")), found, f.name)
print(f"파일 {len(files)}개, 금지 키 {len(found)}개", found[:5])
