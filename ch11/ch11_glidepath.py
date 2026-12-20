"""11장: 처방 B 의 배지·주식 몫, 목돈 완충, 생애 주기 이행표 (표준 라이브러리만).

프리셋 B 와 안전자산 목록은 사이트 소스 app/preset.js 9행과 22행을 옮겨 적었다.
가구 숫자(금융자산 1억 원, 목돈 2,000만 원, 은퇴까지 12년)는 설명용 가정이다.
"""
PRESET_B = [("TIGERUS500", 30), ("MSCIDM", 10), ("K200TR", 10), ("TIGERDIV", 10),
            ("KODEXNQ100", 15), ("KTB10", 15), ("GOLDKRX", 10)]
SAFE_KR = {"KTB3", "KTB10", "KTB30", "CD91", "KOFR", "STBOND", "UST10", "UST30H", "MIX5050"}
EQUITY = {"TIGERUS500", "MSCIDM", "K200TR", "TIGERDIV", "KODEXNQ100"}
SAT = "KODEXNQ100"                      # 국면 위성: 꺼지면 CD91 로
B_2020_DAILY = -0.204                   # 원래 책: B 처방 2020-02-19 -> 03-23 일 기준 하락


def share(picks, names):
    tot = sum(w for _, w in picks)
    return sum(w for a, w in picks if a in names) / tot


def off(picks):
    return [(a, w) for a, w in picks if a != SAT] + [("CD91", dict(picks)[SAT])]


print("== 1. 배지와 주식 몫")
for title, p in [("위성 켜짐", PRESET_B), ("위성 꺼짐", off(PRESET_B))]:
    risky = 1 - share(p, SAFE_KR)
    over = f"한도 70%를 {risky - 0.70:.0%} 넘음" if risky > 0.70 + 1e-9 else "한도 안"
    print(f"{title}: 위험자산 {risky:.0%} ({over}), 주식 몫 {share(p, EQUITY):.0%}")

print("\n== 2. 목돈 완충: 금융자산 1억 원 중 2,000만 원을 운용 밖 단기금리에")
total, buffer = 100_000_000, 20_000_000
invest = total - buffer
for a, w in PRESET_B:
    print(f"{a:<11}{w:>4}%  {invest * w / 100 / 10_000:>7,.0f}만 원")
eq_in = share(PRESET_B, EQUITY)
print(f"운용 안 주식 몫 {eq_in:.0%} -> 전체 1억 원 기준 {eq_in * invest / total:.0%}")
print(f"2020년 3월 같은 하락이 왔다면(완충은 움직이지 않았다고 가정): "
      f"전체 {B_2020_DAILY * invest / total:.1%} (운용만 {B_2020_DAILY:.1%})")
for b in (0, 10_000_000, 20_000_000, 30_000_000):
    print(f"  완충 {b // 10_000:>5,}만 원 -> 전체 주식 몫 {eq_in * (total - b) / total:.0%},"
          f" 2020년 3월 전체 하락 {B_2020_DAILY * (total - b) / total:.1%}")

print("\n== 3. 생애 주기 이행표: 75% -> 65% -> 50% 세 점, 사이는 같은 폭")
anchors = {10: 75, 5: 65, 0: 50}
rows = []
for left in range(10, -1, -1):
    if left >= 5:
        cap = 75 - (10 - left) * (75 - 65) / 5
    else:
        cap = 65 - (5 - left) * (65 - 50) / 5
    rows.append((left, cap))
prev = None
for left, cap in rows:
    step = "" if prev is None else f"{prev - cap:.0f}%p"
    move = max(0.0, eq_in * 100 - cap)
    print(f"은퇴까지 {left:>2}년  주식 상한 {cap:>3.0f}%  한 해 줄이는 폭 {step:>4}"
          f"  지금 구성에서 줄일 몫 {move:>4.0f}%p ({invest * move / 100 / 10_000:>5,.0f}만 원)")
    prev = cap
print(f"열 해 동안 모두 {rows[0][1] - rows[-1][1]:.0f}%p, 한 해 평균 {(rows[0][1] - rows[-1][1]) / 10:.1f}%p")
assert all(abs(dict(rows)[k] - v) < 1e-9 for k, v in anchors.items())
