# 효창운동장: 트랙·잔디 줄, 계단 관람석, 본부석 지붕, 앞면(벽돌·유리), 조명탑, 전광판
from kit import *
WHT = '#eef0ec'; SF = Fr(STC, (0, 1), FH, B)
# ── 경기장 줄 ──
CN = [np.array(D(*q)) for q in ((1394.5, 917), (1486, 1044.5), (1406, 1103), (1312, 977.5))]; PC_ = sum(CN) / 4; uL = U_((CN[1] - CN[0]) / 2 + (CN[2] - CN[3]) / 2); uW = np.array((-uL[1], uL[0])); PL, PW = 104 / 2, 67 / 2
pq = lambda a, b: tuple(PC_ + (uL * a + uW * b) * S); fl = C(FH + .06)
def ln(Q, w=.19): strip(B, [pq(*q) for q in Q], w, fl, WHT, .02, .8) if len(Q) > 6 else [strip(B, [pq(*p), pq(*q)], w, fl, WHT, .02, 60) for p, q in zip(Q, Q[1:])]
ln([(-PL, -PW), (PL, -PW), (PL, PW), (-PL, PW), (-PL, -PW)]); ln([(0, -PW), (0, PW)]); ln([(9.15 * cos(t), 9.15 * sin(t)) for t in np.linspace(0, 2 * pi, 49)]); ln([(.2 * cos(t), .2 * sin(t)) for t in np.linspace(0, 2 * pi, 9)], .3)
for e in (-1, 1):
    ln([(e * PL, -20.16), (e * (PL - 16.5), -20.16), (e * (PL - 16.5), 20.16), (e * PL, 20.16)]); ln([(e * PL, -9.16), (e * (PL - 5.5), -9.16), (e * (PL - 5.5), 9.16), (e * PL, 9.16)]); a = acos(5.5 / 9.15); ln([(e * (PL - 11 - 9.15 * cos(t)), 9.15 * sin(t)) for t in np.linspace(-a, a, 15)]); ln([(e * (PL - 11.2), 0), (e * (PL - 10.8), 0)], .4)
    for s in (-1, 1): ln([(e * (PL - cos(t)), s * (PW - sin(t))) for t in np.linspace(0, pi / 2, 7)]); q = pq(e * PL, s * PW); B.bar('paint', V(*q, FH), V(*q, FH + 2.3), .025, '#e8e4d0', 4)
    g = Fr(pq(e * PL, 0), -uL * e, FH, B)                # 골대
    for s in (-1, 1): g.bar('paint', (s * 3.66, 0, 0), (s * 3.66, 0, 2.44), .06, '#f6f7f5', 6); g.bar('paint', (s * 3.66, 0, 2.44), (s * 3.66, -1.0, 2.3), .035, '#f6f7f5', 4); g.bar('paint', (s * 3.66, -1.0, 2.3), (s * 3.66, -2.1, .05), .035, '#f6f7f5', 4); g.quad('net', (s * 3.66, 0, 0), (s * 3.66, -2.1, 0), (s * 3.66, -1.0, 2.3), (s * 3.66, 0, 2.44), uv=((0, 1.5), (1.3, 1.5), (.7, 0), (0, 0)))
    g.bar('paint', (-3.66, 0, 2.44), (3.66, 0, 2.44), .06, '#f6f7f5', 6); g.bar('paint', (-3.66, -2.1, .05), (3.66, -2.1, .05), .035, '#f6f7f5', 4); g.quad('net', (-3.66, -2.1, .05), (3.66, -2.1, .05), (3.66, -1.0, 2.3), (-3.66, -1.0, 2.3), uv=((0, 1.6), (4.6, 1.6), (4.6, 0), (0, 0))); g.quad('net', (-3.66, -1.0, 2.3), (3.66, -1.0, 2.3), (3.66, 0, 2.44), (-3.66, 0, 2.44), uv=((0, .6), (4.6, .6), (4.6, 0), (0, 0)))
for k in range(0, 7):                                     # 트랙 줄
    g = GRASS.buffer((.25 + 1.22 * k) * S).intersection(STI.buffer(-.4)); [strip(B, r.exterior, .09 * S, C(FH), '#e9ddd2', .04, 5) for r in geoms(g)]
for q, r in (((1352, 905), 0), ((1446, 939), 0), ((1318, 1040), 0)): pass
for s in (-1, 1):                                         # 선수 대기석(본부석 맞은편·앞)
    for b in (-1,): f = Fr(pq(s * 13, b * (PW + 3.2)), uW * (1 if b < 0 else -1), FH, B); f.box('paint', -3, 3, -1.2, -1.1, .1, 2.1, '#dfe6e8', 'fk'); f.quad('glassc', (-3, .5, 2.2), (3, .5, 2.2), (3, -1.2, 2.1), (-3, -1.2, 2.1)); [f.bar('paint', (a, .5, 0), (a, .5, 2.2), .03, '#4f5a60', 4) for a in (-3, 0, 3)]; f.box('paint', -2.8, 2.8, -1.0, -.6, .38, .44, '#2f6fb0')
# ── 계단 관람석 ── 각도마다 안쪽 점 I, 바깥 점 O를 잇고 줄 16개로 나눈다
NR, H0, RS = 16, 1.5, .4; TOP = H0 + NR * RS                 # 앞벽 높이, 한 줄 높이, 꼭대기(7.9m)
def angles(a, b, step, aisle):                            # 통로(세로 계단)를 끼워 넣은 각도 목록 → [(각도0, 각도1, 통로?)]
    b = b if b > a else b + 360; A, o = a, []; w = .62 * S / 150 * 57.3; c = a + aisle * .5; cs = []
    while c < b - 2: cs.append(c); c += aisle
    for c in cs + [None]:
        e = b if c is None else c - w; n = max(1, round((e - A) / step)); o += [(A + (e - A) * i / n, A + (e - A) * (i + 1) / n, False) for i in range(n)]
        if c is not None: o.append((c - w, c + w, True)); A = c + w
    return o
io = {}
def IO(t):
    t = round(t % 360, 4)
    if t not in io: io[t] = (rayhit(STI, t), rayhit(STO, t))
    return io[t]
pt = lambda t, f: (lambda q: q[0] + (q[1] - q[0]) * f)(IO(t)); BV = lambda p, y: V(*p, FH + y * S)
def stands(a, b, seat, aisle=13.5, conc='conc'):
    sec = angles(a, b, 1.9, aisle)
    for t0, t1, ais in sec:
        q = lambda t, f, y: BV(pt(t, f), y); B.quad(conc, q(t0, 0, -.1), q(t1, 0, -.1), q(t1, 0, H0), q(t0, 0, H0), col='#d9d3c6'); seat_ = seat(t0) if callable(seat) else seat
        for i in range(NR):
            f0, f1 = i / NR, (i + 1) / NR; y = H0 + i * RS; wide = i in (5, 10); B.quad('conc', q(t0, f0, y), q(t1, f0, y), q(t1, f1, y), q(t0, f1, y), col='#efece4' if wide or ais else '#c9c3b7')
            if ais and i < NR - 1: m = (f0 + f1) / 2 + .2 / NR; B.quad('conc', q(t0, m, y), q(t1, m, y), q(t1, m, y + RS / 2), q(t0, m, y + RS / 2), col='#dedad0'); B.quad('conc', q(t0, m, y + RS / 2), q(t1, m, y + RS / 2), q(t1, f1, y + RS / 2), q(t0, f1, y + RS / 2), col='#e6b84a')
            if i < NR - 1: yr = y + RS / 2 if ais else y; B.quad('conc', q(t0, f1, yr), q(t1, f1, yr), q(t1, f1, y + RS), q(t0, f1, y + RS), col='#bdb7ab')     # 통로는 낮은 챌면만(걷기 판정)
            if not ais and not wide and i:                # 긴 의자
                g0, g1 = f0 + .5 / NR, f0 + .9 / NR; B.quad('paint', q(t0, g0, y + .36), q(t1, g0, y + .36), q(t1, g1, y + .36), q(t0, g1, y + .36), col=seat_); B.quad('paint', q(t0, g0, y + .12), q(t1, g0, y + .12), q(t1, g0, y + .36), q(t0, g0, y + .36), col=seat_)
    return sec
SW = stands(GAPE[1], GAPN[0], lambda t: ('#77655c', '#6f5f58')[int(t / 27) % 2]); SE_ = stands(GAPN[1], GAPE[0], lambda t: ('#d98a62', '#cf7d58', '#dd9a76')[int(t / 9) % 3], 11.5)
def rows(sec, f, y0, y1, m, col=None, off=0.):             # 관람석을 따라 도는 벽
    for t0, t1, _ in sec:
        p, q = [pt(t, f) + U_(IO(t)[1] - IO(t)[0]) * off for t in (t0, t1)]; w = np.hypot(*(q - p)) / S; k = TXK(m); s0 = radians(t0) * 96; B.quad(m, BV(p, y0), BV(q, y0), BV(q, y1), BV(p, y1), uv=((s0 / k, (y1 - y0) / k), ((s0 + w) / k, (y1 - y0) / k), ((s0 + w) / k, 0), (s0 / k, 0)) if k else None, col=col)
GST = [x for sec in (SW, SE_) for x in [e for e in sec if e[2]][1::3]]      # 잔디밭에서 관람석으로 오르는 작은 계단(통로 앞, 벽을 따라 낮은 단 여덟)
for t0, t1, _ in GST:
    n_ = U_(IO(t0)[1] - IO(t0)[0]); u_ = U_(pt(t1, 0) - pt(t0, 0)); m_ = (pt(t0, 0) + pt(t1, 0)) / 2
    f = Fr(m_, -n_, FH, B); GW = 1.7; f.top('conc', -.9, .7, -.12, GW, H0, '#dedad0'); f.face('conc', -.9, .7, GW, -.1, H0, col='#cfc9bd'); f.side('conc', -.9, -.12, GW, -.1, H0, False, col='#cfc9bd'); f.bar('paint', (-.9, GW - .03, H0 + .95), (.7, GW - .03, H0 + .95), .03, '#4f6f8f', 4); [f.bar('paint', (a, GW - .03, H0), (a, GW - .03, H0 + .95), .03, '#4f6f8f', 4) for a in (-.9, -.1, .7)]
    for k in range(8):                                    # 챌면은 낮은 것만 그린다(속에 묻힌 면이 있으면 게임이 벽으로 본다)
        a = .7 + .32 * k; y1, y0 = H0 * (8 - k) / 8, H0 * (7 - k) / 8; f.side('conc', a, -.12, GW, y0, y1, True, col='#c9c3b7')
        if k < 7: f.top('conc', a, a + .32, -.12, GW, y0, '#dedad0' if k % 2 else '#e6ddc4'); f.face('conc', a, a + .32, GW, -.1, y0, col='#cfc9bd')
for sec in (SW, SE_):                                     # 앞 난간
    for t0, t1, _ in [e for e in sec if e not in GST]: p, q = pt(t0, 0), pt(t1, 0); [B.bar('paint', BV(p, H0 + h), BV(q, H0 + h), .03, '#4f6f8f', 4) for h in (.5, .95)]; B.bar('paint', BV(p, H0), BV(p, H0 + .95), .03, '#4f6f8f', 4)
for t in (GAPE[1], GAPN[0], GAPN[1], GAPE[0]):             # 들머리 옆벽
    for i in range(NR): p, q = pt(t, i / NR), pt(t, (i + 1) / NR); y = H0 + i * RS; B.quad('conc', BV(p, -.2), BV(q, -.2), BV(q, y + .9), BV(p, y + .9), col='#cfc9bd')
# 서쪽·북서쪽: 통로 뒤 크림색 벽, 남쪽: 바깥벽
inW = lambda t: STW.distance(Point(pt(t, 1.0) + U_(IO(t)[1] - IO(t)[0]) * 3)) < .5
for t0, t1, a in SW:
    c = inW((t0 + t1) / 2)
    if not c: rows([(t0, t1, a)], 1.0, -1.5, TOP + 1.3, 'conc', '#d8d2c4', .5); rows([(t0, t1, a)], 1.0, TOP - .1, TOP + 1.3, 'conc', '#e3ddcf', 0); p, q = pt(t0, 1), pt(t1, 1); n_ = [U_(IO(t)[1] - IO(t)[0]) * .5 for t in (t0, t1)]; B.quad('conc', BV(p, TOP + 1.3), BV(q, TOP + 1.3), BV(q + n_[1], TOP + 1.3), BV(p + n_[0], TOP + 1.3), col='#efeae0')
W_ext = [e for e in edge(STW, 5) if STO.distance(Point((e[0] + e[1]) / 2)) > 3.2]
for a, b, o in W_ext:
    y0 = min(gh(*(a + o * 1.2)), gh(*(b + o * 1.2)), CONC) - .5
    for off, c in ((0, '#e4d8b8'), (-.45, '#eadfc2')): B.quad('conc', V(*(a + o * off), y0), V(*(b + o * off), y0), V(*(b + o * off), CONC + 2.5 * S), V(*(a + o * off), CONC + 2.5 * S), col=c)
    B.quad('conc', V(*a, CONC + 2.5 * S), V(*b, CONC + 2.5 * S), V(*(b - o * .45), CONC + 2.5 * S), V(*(a - o * .45), CONC + 2.5 * S), col='#f2ead6')
# ── 본부석 쪽 건물 앞면 ── 각도 순서대로: 벽돌 구간(북쪽) → 정문 → 흰 벽·분홍 기둥(효창원로 쪽)
a0, a1 = GAPN[1], GAPE[0] + 360; AW_ = ang(D(1511, 975)); AW_ += 360 * (AW_ < a0); FT = TOP + 2.1; EX = []; t = a0
while t < a1 - .2: e = min(t + 2.05, a1); EX.append((t, e)); t = e
OFF = .6; pe = lambda t, o=OFF: pt(t, 1) + U_(IO(t)[1] - IO(t)[0]) * o
def panel(t0, t1, y0, y1, m, col=None, o=OFF, uv=None):
    p, q = pe(t0, o), pe(t1, o); w = np.hypot(*(q - p)) / S; k = TXK(m); s0 = radians(t0) * 92; B.quad(m, BV(q, y0), BV(p, y0), BV(p, y1), BV(q, y1), uv=uv or (((s0 + w) / k, (y1 - y0) / k), (s0 / k, (y1 - y0) / k), (s0 / k, 0), ((s0 + w) / k, 0)) if k else ((1, 1), (0, 1), (0, 0), (1, 0)), col=col)
def ledge(t0, t1, y, o0, o1, m='conc', col=None): B.quad(m, *[BV(pe(t, o), y) for t, o in ((t0, o0), (t0, o1), (t1, o1), (t1, o0))], col=col)
for i, (t0, t1) in enumerate(EX):
    brick = t1 <= AW_ + .5
    if brick:
        panel(t0, t1, -1.5, 3.1, 'dglass' if i % 4 in (1, 2) else 'obrick', None, OFF - (.9 if i % 4 in (1, 2) else 0)); [B.quad('obrick', *[BV(pe(t0, o), y) for o, y in ((OFF - .9, -1.5), (OFF, -1.5), (OFF, 2.7), (OFF - .9, 2.7))], uv=((0, 2.6), (.6, 2.6), (.6, 0), (0, 0))) for _ in (0,) if i % 4 in (1, 3)]; panel(t0, t1, 2.7, 4.2, 'obrick', None, OFF + .25); ledge(t0, t1, 2.7, OFF - .9, OFF + .25, 'conc', '#8d8478'); ledge(t0, t1, 4.2, OFF - .2, OFF + .25, 'conc', '#3d3a5c'); panel(t0, t1, 4.2, 6.7, 'tglass'); panel(t0, t1, 6.7, FT - .9, 'obrick', None, OFF + .1); panel(t0, t1, FT - .9, FT, 'paint', '#7c2434', OFF + .35); ledge(t0, t1, FT, -.6, OFF + .35, 'paint', '#8d2c3e'); ledge(t0, t1, FT - .9, OFF, OFF + .35, 'paint', '#641a28')
    else:
        panel(t0, t1, -1.5, 3.3, 'dglass', None, OFF - .8); panel(t0, t1, 3.3, 4.0, 'paint', '#e9ebea', OFF); ledge(t0, t1, 3.3, OFF - .8, OFF, 'paint', '#c9cdcc'); panel(t0, t1, 4.0, 5.7, 'tglass', None, OFF - .1); panel(t0, t1, 5.7, FT, 'paint', '#eef0ef', OFF); ledge(t0, t1, FT, -.6, OFF, 'paint', '#dcdfde')
        if i % 2 == 0: p = pe(t0, OFF); d = U_(pe(t0, 2) - p); f = Fr(p, d, FH, B); f.box('paint', -.35, .35, -.5, .3, -1.5, 5.7, '#b24b62', 'frl')
        if i % 4 == 1: p = (pe(t0, OFF) + pe(t1, OFF)) / 2; f = Fr(p, U_(pe(t0, 2) - pe(t0, 0)), FH, B); f.quad('rooft', (-1.9, 1.5, 2.75), (1.9, 1.5, 2.75), (1.9, 0, 3.25), (-1.9, 0, 3.25))      # 가게 차양
rows([(t0, t1, 0) for t0, t1 in EX], 1.0, TOP - .1, FT, 'paint', '#dfe0dc', 0)
t = ang(D(1459, 905)) + 360; t = t if t < a1 else t - 360; TS = t                                      # "효창운동장" 글자는 정문 위 벽돌에
def arcsign(k, t, y, h, o):                               # 굽은 벽을 따라 글자를 조각내어 붙인다
    w = h * AS[k]; n = 8; r = np.hypot(*(pe(t, o) - np.array(STC))) / S; da = degrees(w / r) * 1.08
    for i in range(n): u0, u1 = i / n, (i + 1) / n; A, C_ = t + da * (.5 - u0) * -1, t + da * (.5 - u1) * -1; B.quad(k, BV(pe(C_, o), y), BV(pe(A, o), y), BV(pe(A, o), y + h), BV(pe(C_, o), y + h), uv=((1 - u1, 1), (1 - u0, 1), (1 - u0, 0), (1 - u1, 0)))
arcsign('s_std', TS, 7.05, 2.3, OFF + .2); arcsign('s_stde', TS, 6.72, .75, OFF + .2)
f = Fr(pe(TS, OFF + .2), U_(pe(TS, 2) - pe(TS, 0)), hp(PT['주차장 길']['f'], *pe(TS, 3)), B); f.box('paint', -4.2, 4.2, 0, 2.1, 3.0, 3.25, '#7c2434'); [f.cyl('paint', a, 1.9, -.2, 3.0, .11, n=8, col='#7c2434') for a in (-4, 4)]      # 정문 차양
# ── 본부석: 청록 지붕, 기둥, 중계석 ──
RC = sum(np.array(p) for p in ROOFST) / 4; RF = Fr(RC, U_(np.array(STC) - RC), FH, B); hb_ = np.hypot(*(np.array(ROOFST[1]) - ROOFST[0])) / 2 / S; hd_ = np.hypot(*(np.array(ROOFST[0]) - ROOFST[3])) / 2 / S
Yr = lambda b: 13.9 - .9 * (b + hd_) / (2 * hd_) if 0 else 13.0 + .8 * (b + hd_) / (2 * hd_)
RF.quad('rooft', (-hb_, hd_, Yr(hd_)), (hb_, hd_, Yr(hd_)), (hb_, -hd_, Yr(-hd_)), (-hb_, -hd_, Yr(-hd_)), uv=((0, 2 * hd_ / 4), (2 * hb_ / 4, 2 * hd_ / 4), (2 * hb_ / 4, 0), (0, 0))); RF.quad('paint', (-hb_, -hd_, Yr(-hd_) - .5), (hb_, -hd_, Yr(-hd_) - .5), (hb_, hd_, Yr(hd_) - .5), (-hb_, hd_, Yr(hd_) - .5), col='#e6e9e8')
RF.face('paint', -hb_, hb_, hd_, Yr(hd_) - .95, Yr(hd_) + .05, col='#f4f5f3'); RF.face('paint', -hb_, hb_, -hd_, Yr(-hd_) - .7, Yr(-hd_) + .05, col='#f4f5f3', back=True); [RF.quad('paint', *(q if e > 0 else q[::-1]), col='#eceeec') for e in (1, -1) for q in [[(e * hb_, hd_, Yr(hd_) - .95), (e * hb_, -hd_, Yr(-hd_) - .7), (e * hb_, -hd_, Yr(-hd_) + .05), (e * hb_, hd_, Yr(hd_) + .05)]]]
for a in np.linspace(-hb_ + .8, hb_ - .8, 6):
    for b in (-hd_ + 1.2, -hd_ + 8): RF.cyl('paint', a, b, 4.5, Yr(b) - .5, .2, n=8, col='#eef0ee')
    RF.bar('paint', (a, -hd_ + 1, Yr(-hd_) - .7), (a, hd_ - .2, Yr(hd_) - .7), .12, '#dfe3e2', 4)
RF.box('paint', -9, 9, -hd_ + 4.0, -hd_ + 7.6, TOP - 2, TOP + 3.0, '#e9eae6'); [RF.face('dglass', a, a + 2.7, -hd_ + 7.64, TOP + .9, TOP + 2.4) for a in np.arange(-8.6, 8, 2.9)]      # 중계석
RF.box('paint', -5, 5, hd_ - 5.5, hd_ - 1.2, 2.6, 4.2, '#f1f2ee', 'frlt'); RF.face('paint', -4.6, 4.6, hd_ - 1.17, 2.9, 3.9, col='#3f8f86'); [RF.box('paint', a - .28, a + .28, hd_ - 3, hd_ - 2.5, 4.2, 4.75, '#2c5f8f') for a in np.linspace(-4, 4, 8)]
# ── 지붕 위 태양광판 ──
for s0, s1 in ((ang(D(1399, 873)), ang(D(1446, 899))), (ang(D(1510, 981)), ang(D(1523, 1021)))):
    s1 = s1 if s1 > s0 else s1 + 360; n = max(4, round((s1 - s0) / 1.6))
    for i in range(n): t0, t1 = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; P = [BV(pt(t0, 1) + U_(IO(t0)[1] - IO(t0)[0]) * 1.2, FT + .25), BV(pt(t1, 1) + U_(IO(t1)[1] - IO(t1)[0]) * 1.2, FT + .25), BV(pt(t1, .74), FT + 1.9), BV(pt(t0, .74), FT + 1.9)]; B.quad('solar', *P[::-1], uv=((0, 0), (1.9, 0), (1.9, 3.6), (0, 3.6))); B.quad('paint', *[(p[0], p[1] - .08, p[2]) for p in P], col='#9aa0a4'); p = pt(t0, .76); B.bar('paint', BV(p, H0 + 12 * RS), BV(p, FT + 1.8), .07, '#b9bec1', 4)
# ── 조명탑 ──
for q in TOWERS:
    d = U_(np.array(STC) - q); f = Fr(q, d, gh(*q), B); g0 = -1.5; HT = 30. + (FH - gh(*q)) / S
    for s in (-1, 1): f.quad('conc', (s * 2.6 - .5, .5, g0), (s * 2.6 + .5, .5, g0), (s * 1.9 + .4, .4, HT), (s * 1.9 - .4, .4, HT), col='#eceeec'); f.quad('conc', (s * 2.6 + .5, -.5, g0), (s * 2.6 - .5, -.5, g0), (s * 1.9 - .4, -.4, HT), (s * 1.9 + .4, -.4, HT), col='#e0e3e1'); [f.quad('conc', *(z if e > 0 else z[::-1]), col='#d9dcda') for e in (1, -1) for z in [[(s * 2.6 + e * .5, .5, g0), (s * 2.6 + e * .5, -.5, g0), (s * 1.9 + e * .4, -.4, HT), (s * 1.9 + e * .4, .4, HT)]]]
    for y in (HT * .3, HT * .55, HT * .8): f.box('conc', -2.1, 2.1, -.22, .22, y, y + .5, '#e2e5e3')
    for j in range(4): y = HT - 1.6 + j * 1.25; f.box('paint', -3.9, 3.9, -.12, 0, y, y + .1, '#8f979b'); [(f.box('paint', a - .34, a + .34, .05, .5, y + .12, y + .9, '#596166', 'rlktb'), f.face('paint', a - .3, a + .3, .51, y + .16, y + .86, col='#fbf7e6')) for a in np.linspace(-3.4, 3.4, 8)]
    [f.bar('paint', (a, -.1, HT - 1.9), (a, -.1, HT + 3.2), .07, '#7f878b', 4) for a in (-3.8, -1.3, 1.3, 3.8)]
# ── 전광판과 유리 방송실(북서쪽 통로) ──
def onconc(px, py): q = np.array(D(px, py)); d = U_(np.array(STC) - q); return Fr(q, d, CONC, B)
f = onconc(1302, 884); f.box('paint', -5.4, 5.4, -1.1, -.3, 2.2, 8.4, '#2b4468', 'frlktb'); f.box('paint', -5.0, 5.0, -.3, -.22, 2.9, 8.0, '#15191d', 'f'); f.face('paint', -4.9, 4.9, -.2, 2.3, 2.8, col='#dfe6ea'); [f.box('paint', a - .2, a + .2, -.9, -.5, -.1, 2.2, '#5f6a70', 'frlk') for a in (-4.4, -1.5, 1.5, 4.4)]
f = onconc(1283, 901); f.box('paint', -4.2, 4.2, -1.8, .6, 0, 2.9, '#e8ece9', 'rlkt'); f.face('tglass', -4.2, 4.2, .62, .5, 2.6, uv=((0, 1), (4, 1), (4, 0), (0, 0))); f.face('paint', -4.2, 4.2, .61, 0, .5, col='#d9dedb'); f.box('paint', -4.5, 4.5, -2.0, .9, 2.9, 3.1, '#3f9a8c')
f = onconc(1266, 958); f.box('paint', -2.2, 2.2, -1.4, .4, 0, 2.7, '#dfe3e0'); f.face('dglass', -1.7, 1.7, .42, .9, 2.1)
# 들머리 문: 북쪽 계단 위, 남동쪽 차량 문
tg = (GAPN[0] + GAPN[1]) / 2; f = Fr(pt(tg, 1.02), U_(IO(tg)[1] - IO(tg)[0]), HGN, B); w = np.hypot(*(pt(GAPN[0], 1) - pt(GAPN[1], 1))) / 2 / S; [f.box('conc', s * w - .35, s * w + .35, -.35, .35, -1, 3.0, '#d9d2c2') for s in (-1, 1)]; f.box('paint', -w, w, -.25, .25, 3.0, 3.7, '#7c2434')
tg = (GAPE[0] + GAPE[1]) / 2; f = Fr(pt(tg, 1.03), U_(IO(tg)[1] - IO(tg)[0]), FH, B); w = np.hypot(*(pt(GAPE[0], 1) - pt(GAPE[1], 1))) / 2 / S; [f.box('conc', s * w - .4, s * w + .4, -.4, .4, -1.5, 4.6, '#e3e4e0') for s in (-1, 1)]; f.box('rooft', -w - .4, w + .4, -4.5, 1.0, 4.6, 4.85); f.face('paint', -w, w, 1.02, 3.9, 4.6, col='#eef0ee')
for s in (-1, 1): rail(B, [tuple(pt(GAPN[0] + .25 if s < 0 else GAPN[1] - .25, q)) for q in (1, .5, .03)], 1.0, ST_N['lin'], '#6a7378')
