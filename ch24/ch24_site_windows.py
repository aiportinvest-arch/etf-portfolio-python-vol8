"""24장: 사이트 화면이 책 처방을 불러왔을 때 계산에 쓰는 공통 기간과, 자료 파일이 스스로 밝히는 한계 문구를 읽는다.
입력: ETF_SITE/data/etf/monthly.json, meta.json, seasonality.json, ETF_SITE/app/preset.js"""
import json, os, re, sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE 가 없습니다. 사이트 소스가 없으면 ch24/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
load = lambda n: json.loads((SITE / "data" / "etf" / n).read_text(encoding="utf-8"))
M, meta, sea = load("monthly.json"), load("meta.json"), load("seasonality.json")

# preset.js 에서 국내 보기 처방(PRESETS_KR)만 잘라 읽는다
js = (SITE / "app" / "preset.js").read_text(encoding="utf-8")
block = js[js.index("const PRESETS_KR"):js.index("};", js.index("const PRESETS_KR"))]
presets = {k: re.findall(r'\["(\w+)", (\d+)\]', body) for k, body in re.findall(r"(\w): \[(.*?)\],\n", block)}


def common_window(keys):  # engine.js 의 commonWindow: 끝에서부터 모든 종목에 값이 있는 구간
    T = len(M["months"]); s = T
    for t in range(T - 1, -1, -1):
        if all(M["returns"][k][t] is not None for k in keys):
            s = t
        else:
            break
    return s


print(f"월 자료: {M['months'][0]}~{M['months'][-1]} ({len(M['months'])}개월), 일 자료 기준일 {meta['asof']}")
for k, picks in presets.items():
    keys = [a for a, _ in picks]
    s = common_window(keys)
    first = {a: next(i for i, x in enumerate(M["returns"][a]) if x is not None) for a in keys}
    late = max(first, key=first.get)
    print(f"  {k}: {len(keys)}종목, 합 {sum(int(w) for _, w in picks)}%, 공통 기간 {M['months'][s]}~{M['months'][-1]}"
          f" ({len(M['months']) - s}개월), 가장 늦게 시작한 종목 {late}({M['months'][first[late]]})")

print("\n이력이 짧은 종목(meta.short_history, 거래일):", meta.get("short_history"))
print("계절성 통계의 방법 문구(seasonality.json):")
print("  " + sea["method"])
print("자료 출처 문구(meta.attribution) 앞부분:")
print("  " + meta["attribution"][:150])
