"""13장: app/preset.js 의 처방 표와 안전자산 목록을 소스에서 읽어 DC·IRP 배지를 다시 계산한다.

배지(장부상 위험자산)와, 채권혼합형 속 주식 몫까지 센 실질 노출을 나란히 낸다.
"""
import os
import re
import sys
from pathlib import Path

if "ETF_SITE" not in os.environ:
    print("ETF_SITE(사이트 소스 루트)가 없다. 사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
SITE = Path(os.environ["ETF_SITE"])
src = (SITE / "app" / "preset.js").read_text(encoding="utf-8")

# 1) 국내 처방 표(PRESETS_KR)와 안전자산 목록(SAFE_KR)을 소스 글자에서 그대로 뽑는다
block = src.split("const PRESETS_KR = {")[1].split("};")[0]
PRESETS = {}
for k, body in re.findall(r"\b([A-D]): \[(.*?)\],\n", block):
    PRESETS[k] = [(a, float(w)) for a, w in re.findall(r'\["(\w+)", ([\d.]+)\]', body)]
SAFE = set(re.findall(r'"(\w+)"', src.split("const SAFE_KR = new Set([")[1].split("])")[0]))
print("안전자산으로 세는 종목:", ", ".join(sorted(SAFE)))


def risky_share(picks):
    """preset.js 25~26행: 비중 합으로 나눈 뒤 안전자산 몫을 1에서 뺀다."""
    tot = sum(w for _, w in picks) or 1
    return 1 - sum(w for a, w in picks if a in SAFE) / tot


def badge(picks):
    """preset.js 51~52행: 70% 에 1e-9 여유를 두고 넘으면 초과 폭을 적는다."""
    r = risky_share(picks)
    if r > 0.70 + 1e-9:
        return r, f"한도 초과 {r - 0.70:.0%}p"
    return r, "한도 안"


def real_exposure(picks, mix_eq=0.40):
    """배지와 달리 채권혼합형(MIX5050) 안의 주식 몫을 위험자산으로 더한다."""
    tot = sum(w for _, w in picks)
    risky = sum(w for a, w in picks if a not in SAFE)
    mix = sum(w for a, w in picks if a == "MIX5050")
    return (risky + mix_eq * mix) / tot


# 2) 비교용 구성 두 가지(원래 책 13장 처방 카드의 D-1, 그리고 국면이 꺼진 달의 D-2)
d2 = dict(PRESETS["D"])
D1 = [(a, w) for a, w in PRESETS["D"] if a not in ("MIX5050", "CD91")] + [("KTB10", 20.0), ("CD91", 10.0)]
D2_OFF = [("TIGERUS500", d2["TIGERUS500"]), ("MSCIDM", d2["MSCIDM"]), ("GOLDKRX", d2["GOLDKRX"]),
          ("KTB10", d2["MIX5050"]), ("CD91", d2["CD91"] + d2["KODEXNQ100"])]
rows = [("A", PRESETS["A"]), ("B", PRESETS["B"]), ("C", PRESETS["C"]),
        ("D-2", PRESETS["D"]), ("D-1", D1), ("D-2 꺼짐", D2_OFF)]

print("\n== 1. 배지와 실질 노출(혼합형 주식 몫 40%)")
print(f"{'처방':<8}{'배지':>6}  {'판정':<14}{'실질 노출':>8}")
for name, picks in rows:
    r, verdict = badge(picks)
    print(f"{name:<8}{r:>6.0%}  {verdict:<14}{real_exposure(picks):>8.1%}")

print("\n== 2. 혼합형 주식 몫 가정에 따른 D-2 실질 노출")
for eq in (0.30, 0.40, 0.41, 0.50):
    print(f"주식 몫 {eq:.0%}: {real_exposure(PRESETS['D'], eq):.2%}")

print("\n== 3. D-2 에서 혼합형 비중을 바꿀 때(빠지는 몫은 TIGERUS500 에서 덜어 냄)")
for mix in (0, 10, 25, 40):
    picks = [("TIGERUS500", 30 + 25 - mix), ("MSCIDM", 15), ("KODEXNQ100", 15),
             ("GOLDKRX", 10), ("MIX5050", mix), ("CD91", 5)]
    r, verdict = badge(picks)
    print(f"MIX5050 {mix:>2}%: 배지 {r:.0%} ({verdict}), 실질 노출 {real_exposure(picks):.1%}")
