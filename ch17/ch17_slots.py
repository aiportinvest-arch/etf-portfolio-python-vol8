"""17장: 시험 명세(spec_v2·spec_v5_ko)의 구성을 일곱 칸으로 다시 묶는다.
위성이 켜진 달과 꺼진 달에 실제로 들고 있는 비중을 엔진 규칙대로 펼쳐 본다.
사용: ETF_BOOK=<책 시험 폴더> python ch17_slots.py
"""
import json, os, sys
from pathlib import Path

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK 환경변수가 없습니다. 책 시험 폴더가 없으면 ch17/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
BOOK = Path(os.environ["ETF_BOOK"])
V2 = json.loads((BOOK / "spec" / "spec_v2.json").read_text(encoding="utf-8"))
V5 = json.loads((BOOK / "spec" / "spec_v5_ko.json").read_text(encoding="utf-8"))["candidates"]

SLOT = {"KR_EQ": "주식", "US_EQ": "주식", "WORLD_DEV": "주식", "NQ": "주식", "DIV": "주식",
        "SAT_A": "주식", "KTB10": "장기채", "UST30H": "장기채", "KTB3": "중기채", "TIPS": "물가채",
        "GOLD": "금", "CMDTY": "원자재", "CASH": "현금", "REIT": "리츠", "MIX": "혼합형"}
COLS = ["주식", "장기채", "중기채", "물가채", "금", "원자재", "현금", "리츠", "혼합형"]
SAFE = ("KTB3", "KTB10", "CASH", "MIX")


def core(code):
    if code in V5:
        return dict(V5[code]["weights"])
    for prof in V2["profiles"].values():
        if code in prof["cores"]:
            return {k: v for k, v in prof["cores"][code].items() if isinstance(v, float)}
    raise KeyError(code)


def held(code, sat_cap, on):
    """engine_v5.run 의 위성·한도 규칙을 한 달치로 줄여 옮긴 것."""
    w = core(code)
    sat = w.pop("SAT", 0) + w.pop("SAT_NQ", 0)          # B·D 의 나스닥 위성(내장형)
    if sat:
        key = "NQ" if on else "CASH"
        w[key] = w.get(key, 0) + sat
        if code == "D2" and not on:
            w["KTB10"] = w.get("KTB10", 0) + w.pop("MIX", 0)
    if sat_cap:                                         # A 의 국면 위성(바깥형, 전체를 줄여 자리를 냄)
        w = {a: x * (1 - sat_cap) for a, x in w.items()}
        key = "SAT_A" if on else "CASH"
        w[key] = w.get(key, 0) + sat_cap
    if code.startswith("D"):                            # DC·IRP 위험자산 70% 한도
        risky = sum(x for a, x in w.items() if a not in SAFE)
        if risky > 0.70 + 1e-9:
            f = 0.70 / risky
            ex = sum(x * (1 - f) for a, x in w.items() if a not in SAFE)
            w = {a: (x if a in SAFE else x * f) for a, x in w.items()}
            w["KTB10"] = w.get("KTB10", 0) + ex
    out = dict.fromkeys(COLS, 0.0)
    for a, x in w.items():
        out[SLOT[a]] += x
    return out


RUNS = [("A 처방", "AREV", 0.20), ("A 변형", "AAW", 0.20), ("B 처방", "BREV", 0),
        ("B 변형", "BAW", 0), ("C 처방", "CREV", 0), ("D-2 처방", "D2", 0),
        ("D 변형", "DAW", 0), ("정석 5칸", "AW5", 0), ("정석형 7칸", "AW7", 0)]
for on in (True, False):
    print("위성 켜짐" if on else "위성 꺼짐", "(단위 %, 실제 보유 비중)")
    print(f"{'구성':<10}" + "".join(f"{c:>6}" for c in COLS) + "   합   채운 칸")
    for name, code, cap in RUNS:
        s = held(code, cap, on)
        filled = sum(1 for c in COLS[:7] if s[c] > 1e-9)
        print(f"{name:<10}" + "".join(f"{s[c] * 100:6.1f}" for c in COLS)
              + f" {sum(s.values()) * 100:5.1f} {filled:4d}")
    print()

# 명세 표 그대로(위성 자리 포함 100) 대 실제 보유(A 는 0.8 배): A 변형의 방어 칸
raw = core("AAW")
print("A 변형 명세 비중:", {k: round(v * 100, 2) for k, v in raw.items()})
print("A 처방 명세 비중:", {k: round(v * 100, 2) for k, v in core("AREV").items()})
eq = lambda w: sum(v for k, v in w.items() if SLOT.get(k) == "주식")
print(f"명세의 주식 합: A 처방 {eq(core('AREV')) * 100:.1f}, A 변형 {eq(raw) * 100:.1f}")
print(f"위성 켜짐 실제 주식 합: A 처방 {held('AREV', .2, True)['주식'] * 100:.1f}, "
      f"A 변형 {held('AAW', .2, True)['주식'] * 100:.1f}")
