"""8장: 수수료·배당 화면(app/etfcost.html)과 ETF 세금 시점 화면(app/tax.html)의 계산식을 파이썬으로 옮겨
화면에 찍힌 숫자를 다시 만든다. 표준 라이브러리만 쓴다(입력은 예시 값)."""


def sim(init, contrib, years, rate):          # 매년 초 납입, 연 1회 성장 (etfcost.html:38)
    v = [init]
    for _ in range(years):
        v.append((v[-1] + contrib) * (1 + rate))
    return v


def etfcost(init, contrib, years, g, ter, dy, tax, td):
    rn = g - ter - td - dy * tax                  # etfcost.html:42
    e0, e1 = sim(init, contrib, years, g)[-1], sim(init, contrib, years, rn)[-1]
    dec = {"총보수만": sim(init, contrib, years, g - ter)[-1], "추적차이만": sim(init, contrib, years, g - td)[-1],
           "배당세만": sim(init, contrib, years, g - dy * tax)[-1]}
    return rn, e0, e1, dec


won = lambda x: f"{x:,.0f}원"
print("[수수료·배당] 초기 1,000만 원, 매년 600만 원, 20년, 총수익 7%, 총보수 0.35%, 배당 2%, 배당세 15.4%, 추적차이 0.10%")
rn, e0, e1, dec = etfcost(10_000_000, 6_000_000, 20, 0.07, 0.0035, 0.02, 0.154, 0.001)
print(f"  비용 반영 연 수익률 {rn:.2%}")
print(f"  비용 없는 끝 금액 {won(e0)}, 비용 반영 {won(e1)}, 줄어든 금액 {won(e0 - e1)} ({(e0 - e1) / e0:.1%})")
for k, v in dec.items():
    print(f"  {k:<6} 끝 금액 {won(v)}, 감소 {won(e0 - v)}")
print(f"  세 항목 감소의 합 {won(sum(e0 - v for v in dec.values()))} (한꺼번에 뺀 감소와 차이 {won(sum(e0 - v for v in dec.values()) - (e0 - e1))})")
for label, t in (("배당세 0%(연금·ISA 안이라고 가정)", 0.0), ("배당 4%·배당세 15.4%", None)):
    rn2, a, b, _ = etfcost(10_000_000, 6_000_000, 20, 0.07, 0.0035, 0.04 if t is None else 0.02, 0.154 if t is None else t, 0.001)
    print(f"  {label}: 순수익률 {rn2:.2%}, 줄어든 금액 {won(a - b)}")


def tax_screen(A=10_000_000, Y=10, rp=0.06, dy=0.02, other=0, isa_lim=2_000_000, isa_rate=0.099, cr_lim=9_000_000,
               cr_rate=0.165, pen_rate=0.055, div=0.154, fdiv=0.15, fr=0.22, ded=2_500_000):
    V, D, lastD = A, 0.0, 0.0                    # tax.html:48-51
    for _ in range(Y):
        lastD = V * dy
        D += lastD
        V *= 1 + rp + dy
    P = V - A
    G = P - D
    pos = lambda x: max(0.0, x)
    rows = {"ISA(한도 초과분 분리과세)": (pos(P - isa_lim) * isa_rate, 0),
            "연금계좌(IRP·연금저축)": (V * pen_rate, min(A, cr_lim) * cr_rate),
            "일반: 국내상장 주식형": (D * div, 0),
            "일반: 그 밖의 국내상장": ((pos(G) + D) * div, 0),
            "일반: 해외상장": (D * fdiv + pos(G - ded) * fr, 0)}
    return V, G, D, {k: (t, V - t, c, V - t + c) for k, (t, c) in rows.items()}


print("\n[ETF 세금 시점] 기본값: 1,000만 원, 10년, 가격 6%, 배당 2%")
V, G, D, rows = tax_screen()
print(f"  세전 끝 금액 {won(V)} = 원금 + 매매차익 {won(G)} + 받은 배당 {won(D)}")
for k, (t, after, c, net) in sorted(rows.items(), key=lambda kv: -kv[1][3]):
    print(f"  {k:<18} 세금 {won(t):>12}  세후 {won(after):>13}  공제 {won(c):>10}  공제 포함 {won(net):>13}")
for cr in (0.132, 0.0):
    V, G, D, rows = tax_screen(cr_rate=cr)
    k = "연금계좌(IRP·연금저축)"
    best = max(rows, key=lambda x: rows[x][3])
    print(f"  세액공제율 {cr:.1%}: 연금 공제 포함 {won(rows[k][3])}, 가장 큰 계좌 = {best}")
V, G, D, rows = tax_screen(Y=30)
print(f"  30년으로 늘리면: 세전 {won(V)}, 해외상장 세금 {won(rows['일반: 해외상장'][0])}, 그 밖의 국내상장 세금 {won(rows['일반: 그 밖의 국내상장'][0])}")
