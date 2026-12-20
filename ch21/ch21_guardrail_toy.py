"""21장: 지출 상하한 규칙이 한 경로에서 어떻게 움직이는지 보는 합성 예시(실제 자료 아님).
연 단위로 단순화했다. 시작 100, 첫해 5 인출, 물가 연 2.5%, 상하한: 인출률이 처음의 1.2배를 넘으면
인출을 10% 줄이고, 0.8배 밑이면 10% 늘린다(책 시험 엔진의 GR 규칙을 연 단위로 줄인 것)."""

INFL = 0.025
RATE = 0.05
# 합성 수익률 30년: 첫 3년에 하락이 몰린 나쁜 순서, 그 뒤는 같은 다섯 해가 되풀이된다.
BAD_START = [-0.18, -0.08, 0.03]
CYCLE = [0.12, 0.06, 0.14, -0.04, 0.10]
RETS = BAD_START + CYCLE * 5 + [0.06, 0.05]
assert len(RETS) == 30


def run(rets, rule):
    w, spend, cut, raise_ = 100.0, RATE * 100, 0, 0
    real_spend, low = [], 100.0
    for y, r in enumerate(rets):
        if y > 0:
            spend *= 1 + INFL
            if rule == "GR":
                now = spend / w
                if now > RATE * 1.2:
                    spend *= 0.9; cut += 1
                elif now < RATE * 0.8:
                    spend *= 1.1; raise_ += 1
        w = max(w - spend, 0.0)          # 해 초에 한 해 치를 꺼낸다
        w *= 1 + r
        deflator = (1 + INFL) ** (y + 1)
        real_spend.append(spend / (1 + INFL) ** y)
        low = min(low, w / deflator)
        if w <= 0:
            return dict(ruin=y + 1, end=0.0, low=0.0, spend=real_spend, cut=cut, raise_=raise_)
    return dict(ruin=None, end=w / (1 + INFL) ** 30, low=low, spend=real_spend, cut=cut, raise_=raise_)


def geo(rets):
    g = 1.0
    for r in rets:
        g *= 1 + r
    return g ** (1 / len(rets)) - 1


print(f"합성 경로: 기하 평균 연 {geo(RETS):.2%}, 첫 3년 누적 {(1 - 0.18) * (1 - 0.08) * 1.03 - 1:+.1%}")
for label, rets in (("나쁜 순서(하락이 앞)", RETS), ("같은 수익을 거꾸로(하락이 뒤)", RETS[::-1])):
    print(f"\n[{label}]")
    for rule in ("W", "GR"):
        o = run(rets, rule)
        name = "실질 고정" if rule == "W" else "상하한  "
        sp = o["spend"]
        tail = f"소진 {o['ruin']}년째" if o["ruin"] else f"끝 실질 {o['end']:6.1f}"
        print(f"  {name}: {tail}, 실질 최저 {o['low']:5.1f}, 실질 인출 최소 {min(sp):4.2f} 최대 {max(sp):4.2f},"
              f" 30년 합계 {sum(sp):6.1f}, 감축 {o['cut']}번 증액 {o['raise_']}번")
o = run(RETS, "GR")
print("\n나쁜 순서 + 상하한, 해마다 실질 인출(앞 12년):")
print("  " + " ".join(f"{x:4.2f}" for x in o["spend"][:12]))
