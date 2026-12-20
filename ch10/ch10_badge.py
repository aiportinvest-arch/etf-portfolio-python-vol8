"""10장: 처방 A 의 DC·IRP 배지와 위성 크기 계산 (표준 라이브러리만, 환경변수 필요 없음).

프리셋 구성과 안전자산 목록은 사이트 소스 app/preset.js 의 8행과 22행을 옮겨 적은 것이다.
배지 규칙(25~26행, 51~52행)을 파이썬으로 다시 써서 같은 숫자가 나오는지 본다.
"""

# app/preset.js:8 — 국면 위성이 켜진 2026-10 구성
PRESET_A = [("TIGERUS500", 35), ("KODEXNQ100", 15), ("K200TR", 20),
            ("KTB10", 12), ("GOLDKRX", 8), ("TIGERSEMI", 10)]
# app/preset.js:22 — 안전자산으로 세는 종목(가정)
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
# 역할 나누기: K200TR 20 은 코어 10 + 위성 10
ROLE = {"TIGERUS500": [("코어 주식", 35)], "KODEXNQ100": [("코어 주식", 15)],
        "K200TR": [("코어 주식", 10), ("국면 위성", 10)], "KTB10": [("금리 방어", 12)],
        "GOLDKRX": [("물가·통화 방어", 8)], "TIGERSEMI": [("국면 위성", 10)]}


def risky_share(picks, safe=SAFE_KR):
    """preset.js 25~26행: 비중 합으로 나눈 뒤 안전자산 몫을 1에서 뺀다."""
    tot = sum(w for _, w in picks) or 1
    return 1 - sum(w for a, w in picks if a in safe) / tot


def badge(picks, safe=SAFE_KR):
    """preset.js 51~52행: 70% 에 1e-9 여유를 두고 넘으면 초과 폭을 함께 적는다."""
    r = risky_share(picks, safe)
    if r > 0.70 + 1e-9:
        return f"위험자산 {r:.0%} - 한도 70%를 {r - 0.70:.0%} 넘음"
    return f"위험자산 {r:.0%} / 한도 70% - 한도 안"


def satellite_off(picks):
    """국면이 꺼지면 위성 20(K200TR 의 위성 몫 10 + TIGERSEMI 10)이 CD91 로 간다."""
    out = []
    for a, w in picks:
        if a == "K200TR":
            out.append((a, w - 10))
        elif a != "TIGERSEMI":
            out.append((a, w))
    return out + [("CD91", 20)]


print("== 1. 프리셋 A 를 역할별로 나누기 (1,000만 원 기준)")
amount = 10_000_000
by_role = {}
for a, w in PRESET_A:
    print(f"{a:<11} {w:>3}%  {amount * w / 100 / 10_000:>6,.0f}만 원  "
          + " + ".join(f"{r} {x}" for r, x in ROLE[a]))
    for r, x in ROLE[a]:
        by_role[r] = by_role.get(r, 0) + x
print("역할 합계:", ", ".join(f"{r} {x}" for r, x in by_role.items()))
core = sum(x for r, x in by_role.items() if r != "국면 위성")
print(f"코어 {core}% + 위성 {by_role['국면 위성']}% = {core + by_role['국면 위성']}%")

print("\n== 2. 배지 세 가지")
print("위성 켜짐(프리셋 그대로)  :", badge(PRESET_A))
off = satellite_off(PRESET_A)
print("위성 꺼짐(위성 20 -> CD91):", badge(off))
print("  꺼진 달 구성:", ", ".join(f"{a} {w}" for a, w in off))
print("금을 안전자산으로 본다면 :", badge(PRESET_A, SAFE_KR | {"GOLDKRX"}))

print("\n== 3. 비중 합이 100이 아닐 때(비율로 판정)")
half = [(a, w / 2) for a, w in PRESET_A]
print(f"모든 비중을 절반으로(합 {sum(w for _, w in half):g}):", badge(half))
edge = [("TIGERUS500", 70), ("KTB10", 30)]
print("정확히 70% 인 구성:", badge(edge))

print("\n== 4. 하드 스톱이 전체 자산에 옮기는 손실의 크기")
sat = by_role["국면 위성"] / 100
for name, stop in [("한 달 -8%", -0.08), ("위성 고점 대비 -20%", -0.20)]:
    print(f"{name:<16} -> 전체 자산 {sat * stop:+.1%}p  (1,000만 원이면 {amount * sat * stop / 10_000:+,.0f}만 원)")
