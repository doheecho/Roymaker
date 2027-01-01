# 본관. 높이는 열린마당(P0)에서 잰 m. 비례는 위키미디어 공용 사진(정면·열린마당·서관·거울못 쪽)에서 쟀다: 큰 벽 31m, 가운데 뚫린 곳 66 x 23.7m, 지붕 띠 7.3m
TOPH, VOIDH, WT_ = 31., 23.7, 3.0; yP = lambda m: P0 + m * S
FP = [np.array(R(*p)) for p in FR_S]; fx = lambda px: np.array(R(px, np.interp(px, [p[0] for p in FR_S], [p[1] for p in FR_S])))      # 큰 벽 위의 점(px x)
def wallpiece(x0, x1, y0, y1, holes=(), cap=True, ends=(False, False)):      # 큰 벽 한 토막. 구멍 [(px0, px1, y0, y1)]
    br = sorted({x0, x1, *[p[0] for p in FR_S if x0 < p[0] < x1], *[v for h in holes for v in h[:2]]})
    for xa, xb in zip(br, br[1:]):
        sd = Side(fx(xa), fx(xb), P0, B); sp = [(y0, y1)]
        for h0, h1, a, b in holes:
            if h0 <= xa and xb <= h1: sp = [q for s0, s1 in sp for q in ((s0, a), (b, s1)) if q[1] - q[0] > .01]
        s0_ = np.hypot(*(fx(xa) - FP[0])) / S
        for a, b in sp:
            for lo, hi, mt in ((a, min(b, 15.), 'wallsr'), (max(a, 15.), b, 'wallst')):
                if hi - lo > .01:
                    k = 12; sd.quad(mt, (0, 0, lo), (sd.L, 0, lo), (sd.L, 0, hi), (0, 0, hi), uv=((s0_ / k, -lo / k), ((s0_ + sd.L) / k, -lo / k), ((s0_ + sd.L) / k, -hi / k), (s0_ / k, -hi / k)))
            sd.quad('wallst', (sd.L, -WT_, a), (0, -WT_, a), (0, -WT_, b), (sd.L, -WT_, b), uv=((sd.L / 12, -a / 12), (0, -a / 12), (0, -b / 12), (sd.L / 12, -b / 12)))
        if cap: sd.box('paint', 0, sd.L, -WT_ - .08, .1, y1, y1 + .28, '#d9d4c8')
    for e, xe in ((0, x0), (1, x1)):
        if ends[e]: sd = Side(fx(xe - .1), fx(xe + .1), P0, B); q = ((0, -WT_, y0), (0, 0, y0), (0, 0, y1), (0, -WT_, y1)) if e == 0 else ((sd.L, 0, y0), (sd.L, -WT_, y0), (sd.L, -WT_, y1), (sd.L, 0, y1)); sd.quad('wallsr', *q, uv=((0, -y0 / 12), (WT_ / 12, -y0 / 12), (WT_ / 12, -y1 / 12), (0, -y1 / 12)))
XV0, XV1, XE = 1143., 1341., 1893.; WIN, SLOT = (1393., 1422., 10., 17.2), (1565., 1581., 1.2, 29.)
wallpiece(1027.5, XV0, -2., TOPH, ends=(True, True)); wallpiece(XV0, XV1, VOIDH, TOPH); wallpiece(XV1, XE, -.6, TOPH, (WIN, SLOT), ends=(True, True))
sd = Side(fx(XV0), fx(XV1), P0, B); sd.quad('wallst', (0, -WT_, VOIDH), (sd.L, -WT_, VOIDH), (sd.L, 0, VOIDH), (0, 0, VOIDH), uv=((0, 0), (sd.L / 12, 0), (sd.L / 12, .25), (0, .25)), col='#b9b4a9')
for (x0, x1, y0, y1), dp, mt in ((WIN, 2.2, 'rglass'), (SLOT, .7, 'tglass')):      # 깊은 네모 창 · 세로 유리 틈
    sd = Side(fx(x0), fx(x1), P0, B); L = sd.L; sd.face(mt, 0, L, -dp, y0, y1); [sd.quad('wallst', *q, col='#cfcabe') for q in (((0, 0, y0), (0, -dp, y0), (0, -dp, y1), (0, 0, y1)), ((L, -dp, y0), (L, 0, y0), (L, 0, y1), (L, -dp, y1)), ((0, -dp, y1), (L, -dp, y1), (L, 0, y1), (0, 0, y1)), ((0, 0, y0), (L, 0, y0), (L, -dp, y0), (0, -dp, y0)))]
    sd.grid(0, L, -dp, y0, y1, 4 if mt == 'rglass' else 3, 3 if mt == 'rglass' else 18, '#33403f' if mt == 'rglass' else '#3c6a6a')
r_ = np.random.RandomState(12); LW = np.hypot(*(fx(XE) - fx(XV1))) / S      # 성벽처럼 튀어나온 돌
for i in range(1500):
    xa = r_.uniform(1030, XE - 6); w = r_.uniform(.5, 1.5); y = .75 * int(r_.beta(1, 1.9) * 24); xb = xa + w * 3
    if (xa < XV0 - 1 and xb > XV0 - 1) or XV0 - 1 <= xa <= XV1 + .5 or any(xb > h[0] - 1 and xa < h[1] + 1 and y + .8 > h[2] and y < h[3] for h in (WIN, SLOT)): continue
    sd = Side(fx(xa), fx(xb), P0, B); t = r_.randint(-16, 6); sd.box('paint', 0, sd.L, -.05, r_.uniform(.05, .13), y + .03, y + .72, '#%02x%02x%02x' % (217 + t, 215 + t, 208 + t))
# ── 지붕과 천장 ──
prism(B, ROOF, yP(VOIDH + .6), yP(30.2), 'wallst', 'zinc'); flat('grille', ROOF, C(yP(VOIDH + .6)), 12, None, False, B); parapet(B, ROOF, yP(30.2), .7, .4)
rc = np.array(ROT); e0, e1 = np.array(R(1118, 600)), np.array(R(1404, 616)); ue = (e1 - e0) / np.hypot(*(e1 - e0)); ve = np.array((ue[1], -ue[0]))
for i in range(16):
    for j in range(10):
        p = e0 + ue * (i * 6 + 3) * S + ve * (j * 6 + 2) * S
        if ROOF.buffer(-3).contains(Point(p)) and np.hypot(*(p - rc)) > 24 * S: y = yP(VOIDH + .58); c = (X(p[0]), Z(p[1])); B.box('paint', c, ue, .42, .42, y / S - .06, y / S + .05, col='#a9a79f'); q = [(c[0] + a * .24, y / S - .07, c[1] + b * .24) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B.quad('s_lite', *q, uv=((0, 0), (1, 0), (1, 1), (0, 1)))
NB = [np.array(R(1096, 418.5)), np.array(R(1410, 437.5))]; nb = Side(NB[1], NB[0], P0, B); nb.box('wallst', 0, nb.L, -2.4, .05, 21.6, VOIDH + .8, back=True)      # 북쪽 보
for a, b in ((.3, .9),): [nb.box('skyg', nb.L * (.02 + .12 * i), nb.L * (.02 + .12 * i + .11), -3.9, -2.9, 30.25, 30.5) for i in range(8)]; s2 = Side(fx(1116), fx(1300), P0, B); [s2.box('skyg', s2.L * .125 * i + .3, s2.L * .125 * (i + 1) - .3, -6.2, -4.6, 30.25, 30.5) for i in range(7)]
# ── 으뜸홀(둥근 유리 홀)과 지붕 원반 ──
RB0, RB1, NF = 20.4, 18.3, 60; rr = lambda y: RB0 + (RB1 - RB0) * y / 21.6; YS = [0, 2.7, 5.4, 8.6, 11.8, 15., 18.2, 21.6]
lathe(B, 'fglass', ROT, [(rr(y), yP(y)) for y in YS[:4]], NF); lathe(B, 'rglass', ROT, [(rr(y), yP(y)) for y in YS[3:]], NF)
for y in YS[1:-1]: k = .5 if y in (5.4, 8.6) else .14; lathe(B, 'paint', ROT, [(rr(y) - .05, yP(y - .12)), (rr(y) + k, yP(y - .1)), (rr(y) + k, yP(y + .1)), (rr(y) - .05, yP(y + .12))], NF, '#4b5452')
for i in range(NF): t = 2 * pi * i / NF; c, s_ = cos(t), sin(t); B.bar('paint', (X(ROT[0]) + (RB0 + .07) * c, P0 / S, Z(ROT[1]) + (RB0 + .07) * s_), (X(ROT[0]) + (RB1 + .07) * c, P0 / S + 21.6, Z(ROT[1]) + (RB1 + .07) * s_), .085, '#4b5452', 4)
lathe(B, 'paint', ROT, [(RB1 - .2, yP(21.3)), (RB1 + 2.3, yP(21.9)), (RB1 + 2.3, yP(22.5)), (RB1 - .2, yP(22.9)), (RB1 - .2, yP(VOIDH + .6))], NF, '#8d908d')
lathe(B, 'rglass', ROT, [(20.3, yP(30.1)), (20.3, yP(32.7))], 72); [B.bar('paint', V(ROT[0] + 21 * S * cos(t), ROT[1] + 21 * S * sin(t), yP(30.1)), V(ROT[0] + 21 * S * cos(t), ROT[1] + 21 * S * sin(t), yP(32.7)), .14, '#c9ccca', 5) for t in np.linspace(0, 2 * pi, 25)[:-1]]
lathe(B, 'zinc', ROT, [(20., yP(32.6)), (22.5, yP(33.0)), (22.6, yP(33.5)), (22.0, yP(33.8)), (14., yP(34.4)), (6.2, yP(34.75)), (6.0, yP(35.0)), (1.6, yP(35.05)), (.02, yP(35.3))], 72)
aa, ab = radians(126), radians(256); RD = 22.0                    # 전시관 들어가는 돌벽
lathe(B, 'wallst', ROT, [(RD, yP(3.0)), (RD, yP(5.3)), (RD - .5, yP(5.35)), (RB0 - 1, yP(5.4))], 40, None, aa, ab)
for a, b in ((126, 146), (174, 180), (202, 208), (236, 256)): lathe(B, 'wallst', ROT, [(RD, yP(0)), (RD, yP(3.02))], 8, None, radians(a), radians(b))
for a0, a1, k in ((146, 174, 5), (180, 202, 4), (208, 236, 5)):
    for i in range(k): t0, t1 = radians(a0 + (a1 - a0) * i / k), radians(a0 + (a1 - a0) * (i + 1) / k); p0, p1 = [np.array(ROT) + np.array((cos(t), sin(t))) * (RD - .7) * S for t in (t0, t1)]; a, b = outward(p0, p1, ROT); Side(a, b, P0, B).face('doors', 0, np.hypot(*(b - a)) / S, 0, 0, 3.0)
for t in (126, 256): t = radians(t); p0, p1 = [np.array(ROT) + np.array((cos(t), sin(t))) * r * S for r in (RB0 - .5, RD)]; [B.quad('wallst', V(*a, yP(0)), V(*b, yP(0)), V(*b, yP(5.3)), V(*a, yP(5.3))) for a, b in ((p0, p1), (p1, p0))]
def onrot(t, dy): t = radians(t); p = np.array(ROT) + np.array((cos(t), sin(t))) * (RD + .05) * S; w = np.array((-sin(t), cos(t))) * 6 * S; a, b = outward(p - w, p + w, ROT); return Side(a, b, P0, B)
s_ = onrot(191, 0); s_.sign('s_hall', 6, .05, 3.95, .75); s_.sign('s_hall_en', 6, .05, 3.5, .28); s_ = onrot(160, 0); s_.sign('s_in', 6, .1, 3.5, .36); s_ = onrot(222, 0); s_.sign('s_out', 6, .1, 3.5, .36)
# 큰 벽 안쪽(동쪽)과 둥근 홀 사이: 유리문 칸과 발코니
ea = Side(R(1399, 628), R(1410.5, 440), P0, B); ea.face('wallst', 0, ea.L, .05, 0, VOIDH + .6)
p0, p1 = fx(1352) + np.array((0, -WT_ * S - .2)), np.array(R(1352, 590)); a, b = outward(p0, np.array(R(1352, 594)), R(1400, 600)); sd = Side(a, b, P0, B); sd.box('wallst', 0, sd.L, -4, 0, 4.6, 6.0); sd.face('tglass', 0, sd.L, -.4, 0, 4.6); rail(LineString([tuple(a), tuple(b)]), 1.1, C(yP(6.0)), glass=True, T=B)
# ── 서관 동쪽 면(열린마당 안) ── 앞쪽은 유리 상자, 안쪽은 특별전시실 들머리와 발코니
WA, WB_ = np.array(R(1112.2, 610)), np.array(R(1121.5, 452)); we = Side(WA, WB_, P0, B); LE = we.L; M1 = LE * .5
def curt(sd, s0, s1, d, y0, y1, fl=3.9, mod=1.5, mat='tglass'):      # 유리벽 + 도드라진 창살
    sd.face(mat, s0, s1, d, y0, y1); nx = max(1, round((s1 - s0) / mod / 2)); ny = max(1, round((y1 - y0) / (fl / 3)))
    for i in range(nx + 1): q = s0 + (s1 - s0) * i / nx; sd.box('paint', q - .05, q + .05, d, d + .16, y0, y1, '#5b8584')
    for j in range(ny + 1): q = y0 + (y1 - y0) * j / ny; big_ = j % 3 == 0; sd.box('paint', s0, s1, d, d + (.14 if big_ else .07), q - (.09 if big_ else .035), q + (.09 if big_ else .035), '#507b7a' if big_ else '#6f9896')
curt(we, 0, M1, 0, 0, VOIDH + .6); curt(we, M1, LE, 0, 14.4, VOIDH + .6); we.face('wallst', M1, LE, -3.5, 0, 14.4); we.quad('paint', (M1, -3.5, 14.4), (LE, -3.5, 14.4), (LE, 0, 14.4), (M1, 0, 14.4), col='#b5b0a5')
we.quad('wallst', (M1, 0, 0), (M1, -3.5, 0), (M1, -3.5, 14.4), (M1, 0, 14.4)); we.box('wallst', M1 + 1, M1 + 15, -3.5, 1.2, 5.2, 7.2); we.box('wallst', M1 + 1, M1 + 15, -3.5, .6, 12.4, 14.4); we.box('glassr', M1 + 1.1, M1 + 14.9, 1.05, 1.1, 7.2, 8.3); we.face('doors', M1 + 3, M1 + 12, -3.4, 0, 3.0); we.face('rglass', M1 + 3, M1 + 13, -3.4, 7.3, 11.6); we.sign('s_sp', M1 + 7.5, 1.22, 5.8, .8)
we.box('paint', 1, 11, 0, 2.6, 5.3, 5.75, '#a9a59a'); we.face('doors', 3, 10, .03, 0, 3.0); we.box('paint', 2.7, 10.3, 0, .25, 3.0, 3.3, '#5d605f')
def esc(sd, s0, s1, d0, d1, y0, y1):                     # 에스컬레이터
    n = 18; [sd.box('paint', s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, d0, d1, -.1, y0 + (y1 - y0) * (i + 1) / n, '#3c4043') for i in range(n)]
    for d in (d0, d1): [sd.quad('glassr', (s0, d, y0), (s1, d, y1), (s1, d, y1 + .95), (s0, d, y0 + .95))]; B.bar('paint', sd.p(s0, d, y0 + .98), sd.p(s1, d, y1 + .98), .06, '#1e2022', 5)
esc(we, LE - 15.5, LE - 3.5, 2.4, 3.9, 0, (DK - P0) / S); we.box('gslab', LE - 3.5, LE + 1, 2.3, 4.0, -.1, (DK - P0) / S)
# ── 서관 ──
WH, TH = 25., 27.; WMAIN = WING.difference(THEA).difference(COURT1).difference(COURT2).buffer(0); WMAIN = big(WMAIN)
prism(B, WMAIN, yP(-2), yP(WH), 'wallst', 'roofc'); parapet(B, Polygon(WMAIN.exterior), yP(WH)); prism(B, THEA, yP(-1), yP(TH), 'wallst', 'roofc'); parapet(B, THEA, yP(TH))
prism(B, PENT.difference(COURT1.buffer(.3)), yP(WH), yP(WH + 3.6), 'wallst', 'roofc'); parapet(B, big(PENT.difference(COURT1.buffer(.3))), yP(WH + 3.6), .5, .35)
for q in (COURT1, COURT2): flat('grass', q, C(yP(6)), 0, None, True, B); parapet(B, q.buffer(.9, join_style=2).difference(q), yP(WH), .9, .5) if 0 else None
WS0, WS1 = np.array(R(787.5, 539)), np.array(R(1110.5, 590)); ws = Side(WS0, WS1, P0, B); curt(ws, .5, ws.L - .3, .12, .5, WH - .4, 4.05, 1.5); ws.box('paint', 0, ws.L, 0, .35, WH - .4, WH + .1, '#cfcac0')      # 남쪽 유리벽
for a, b, y0, y1, n in ((R(788, 538), R(791, 506), 4, 20, 2), (R(784, 450), R(789, 368), 8, 12, 5), (R(784, 450), R(789, 368), 17, 21, 5)):      # 서쪽 창
    a, b = outward(a, b, R(900, 450)); sd = Side(a, b, P0, B)
    for i in range(n): q0 = sd.L * (i + .25) / n; q1 = sd.L * (i + .75) / n; sd.box('paint', q0 - .15, q1 + .15, 0, .12, y0 - .15, y1 + .15, '#bdb8ad'); sd.face('rglass', q0, q1, .14, y0, y1)
BW = [np.array(R(*p)) for p in BWL]                      # 서관 앞 돌벽(큰 벽과 이어진다)
for a, b in zip(BW, BW[1:]): c = (a + b) / 2; u = b - a; B.box('wallsr', (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S, .6, P0 / S - 4.5, P0 / S + 9.4); B.box('paint', (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S + .05, .7, P0 / S + 9.4, P0 / S + 9.65, col='#dcd7cb')
for p, y0, y1, mt in ((WLOW, -2, 9, 'wallst'), (WG2, -2, 7, 'wallst')): prism(B, p, yP(y0), yP(y1), mt, 'roofc'); parapet(B, p, yP(y1), .6, .35)
g = WGRID; parapet(B, g, yP(-1), 11, .6); bb = [np.array(R(*p)) for p in c1((55, 300), (176, 312), (170, 412), (48, 408))]      # 서쪽 마당 위 돌격자
for t in np.linspace(.08, .5, 6): a, b = bb[0] + (bb[1] - bb[0]) * t, bb[3] + (bb[2] - bb[3]) * t; B.bar('paint', V(*a, yP(9.6)), V(*b, yP(9.6)), .2, '#cfcabe', 4)
for t in np.linspace(.05, .95, 9): a, b = bb[0] + (bb[3] - bb[0]) * t, bb[1] + (bb[2] - bb[1]) * t; b = a + (b - a) * .5; B.bar('paint', V(*a, yP(9.5)), V(*b, yP(9.5)), .2, '#cfcabe', 4)
# 북쪽 면: 극장 용 유리 상자
N0, N1 = np.array(R(1054, 364)), np.array(R(788.5, 367.5)); tn = Side(N0, N1, P0, B); q0, q1 = 6, 21; tn.box('wallst', q0 - 1.2, q1 + 1.2, 0, 1.0, 8.0, TH + .2); tn.face('rglass', q0, q1, .2, 5.6, 8.0)
curt(tn, q0, q1, 1.02, 9.6, TH - .6, 4.2, 1.5); tn.box('paint', q0 - 4, q1 + 3, 0, 4.2, 12.4, 12.95, '#d8d3c7'); tn.sign('s_yong', (q0 + q1) / 2 + 1.5, 1.3, TH - 3.9, 1.9); tn.face('doors', q0 + 2, q1 - 2, .25, 5.7, 8.6)
tn.box('wallst', -1.5, 26, 0, 7.5, -1, (DK - P0) / S); rail([tuple(tn.xz(-1.5, 7.3)), tuple(tn.xz(26, 7.3)), tuple(tn.xz(26, .3))], 1.1, C(DK), glass=True, T=B)      # 극장 앞 높은 마루(북쪽 마당과 이어진다)
for i in range(7): q = 32 + i * 7; tn.box('paint', q - .15, q + 3.15, 0, .1, 15.85, 19.15, '#bdb8ad'); tn.face('rglass', q, q + 3, .12, 16, 19)
cw = Side(*outward(R(744, 470), R(746, 440), R(900, 450)), P0, B); cw.face('doors', 1, cw.L - 1, .05, -1.6, 1.4); cw.box('paint', 0, cw.L, 0, 2.6, 2.0, 2.35, '#dcd8cd'); cw.sign('s_child', cw.L / 2, 2.62, 2.45, .8)      # 어린이박물관 쪽 문
# 옥상: 유리 돔, 실외기, 지붕 살, 설비
DM = R(994, 423.5); lathe(B, 'paint', DM, [(8.9, yP(TH)), (8.9, yP(TH + 1.0)), (8.3, yP(TH + 1.05))], 32, '#dfe2e0'); lathe(B, 'skyg', DM, [(8.3 * cos(a), yP(TH + 1 + 3.4 * sin(a))) for a in np.linspace(0, pi / 2 * .99, 7)], 16)
for i in range(16): t = 2 * pi * i / 16; A = [V(DM[0] + 8.35 * cos(a) * cos(t) * S, DM[1] + 8.35 * cos(a) * sin(t) * S, yP(TH + 1.03 + 3.4 * sin(a))) for a in np.linspace(0, pi / 2, 6)]; [B.bar('paint', p, q, .07, '#f2f4f3', 4) for p, q in zip(A, A[1:])]
for i in range(10): a, b = [np.array(R(*c1(p)[0])) for p in ((106, 142 + i * 16.5), (250, 150 + i * 16.5))]; B.bar('paint', V(*a, yP(TH + .35)), V(*b, yP(TH + .35)), .28, '#d4cfc3', 4)
def unit(px, w=3.2, h=2.6, n=2):                          # 냉각탑
    c = np.array(R(*px)); B.box('louv', (X(c[0]), Z(c[1])), (1, .1), w / 2, w / 2, yP(WH) / S, yP(WH) / S + h)
    for a in (-1, 1):
        for b in (-1, 1)[:n]: q = c + np.array((a, b)) * w / 4 * S; lathe(B, 'paint', q, [(w * .21, yP(WH + h)), (w * .21, yP(WH + h + .35))], 10, '#9fa5a6'); flat('paint', Point(q).buffer(w * .2 * S, 4), C(yP(WH + h + .1)), 0, '#3b4042', True, B)
for p in c1((258, 466), (302, 469), (348, 471), (404, 468), (216, 340), (240, 342)): unit(p, 6.4 if p[1] > 500 else 3.8)
b_ = PG(c1((130, 428), (188, 432), (186, 468), (128, 464))); prism(B, b_, yP(WH), yP(WH + 2.6), 'wallst', 'roofc'); c = np.array(R(*c1((650, 246))[0])); B.box('skyg', (X(c[0]), Z(c[1])), (1, .06), 20, 2, yP(WH) / S, yP(WH) / S + .7)
# ── 전시동(상설전시관) ──
EH = 30.; EBODY = EAST.difference(Polygon([fx(x) for x in np.linspace(1390, 1900, 20)] + [fx(x) + np.array((0, -WT_ * S - .3)) for x in np.linspace(1900, 1390, 20)]).buffer(.2)); EBODY = big(EBODY)
prism(B, EBODY, yP(-1), yP(EH), 'wallst', 'roofc'); parapet(B, EBODY, yP(EH), .9, .5); EN = big(EASTN.difference(EAST.buffer(.05))); prism(B, EN, yP(-1), yP(20), 'wallst', 'roofc'); parapet(B, EN, yP(20), .9, .5)
ET = big(ETER.difference(unary_union([EAST, EASTN]).buffer(.05))); prism(B, ET, yP(-2), yP(12), 'wallst', 'gslab'); parapet(B, ET, yP(12), 1.0, .5); SB_ = big(SEB.difference(Polygon([fx(x) for x in (1855, 1880, 1905)] + [fx(x) + np.array((0, -WT_ * S - .3)) for x in (1905, 1880, 1855)]).buffer(.2))); prism(B, SB_, yP(-1), yP(18), 'wallst', 'roofc'); parapet(B, SB_, yP(18))
prism(B, ANNEX, yP(-2), yP(12), 'wallst', 'roofc'); parapet(B, ANNEX, yP(12), .8, .45)
k = np.array([R(*p) for p in c2((115, 443), (910, 500), (906, 572), (112, 520))]); u = (k[1] - k[0]) / np.hypot(*(k[1] - k[0])); n = np.array((-u[1], u[0])); Ls = np.hypot(*(k[1] - k[0])) / S; Ws = (k[3] - k[0]) @ n / S; cs = k[0] + u * Ls * S / 2 + n * Ws * S / 2; B.box('paint', (X(cs[0]), Z(cs[1])), u, Ls / 2 + .3, Ws / 2 + .3, yP(EH) / S, yP(EH) / S + 1.5, col='#dfe3e2')      # 역사의 길 위 긴 천창
for i in range(11):
    a = k[0] + u * Ls * S * i / 11; b = k[0] + u * Ls * S * (i + 1) / 11 - u * .3; q = lambda p, t, h: V(*(p + n * Ws * S * t), yP(EH + 1.5 + h)); [B.quad('skyg', q(a, t1, h1), q(b, t1, h1), q(b, t0, h0), q(a, t0, h0), uv=((0, t1), (1, t1), (1, t0), (0, t0))) for t0, h0, t1, h1 in ((0, .1, .5, 1.5), (.5, 1.5, 1, .1))]
    for s in (0, 1): p = (a, b)[s]; T3 = [q(p, 0, .1), q(p, 1, .1), q(p, .5, 1.5)]; B.tri('paint', T3 if s else T3[::-1], col='#e4e8e7')
    if i: a_ = a - u * .15; [B.bar('paint', q(a_, t0, h0), q(a_, t1, h1), .12, '#eef0ef', 4) for t0, h0, t1, h1 in ((0, .15, .5, 1.55), (.5, 1.55, 1, .15))]
def solarf(p4, y, rows):                                # 태양광판 밭
    p4 = [np.array(R(*p)) for p in p4]
    for j in range(rows): t0, t1 = (j + .04) / rows, (j + .9) / rows; q = lambda s, t: p4[0] + (p4[1] - p4[0]) * s + (p4[3] - p4[0]) * t; A = [V(*q(0, t1), yP(y + .35)), V(*q(1, t1), yP(y + .35)), V(*q(1, t0), yP(y + .95)), V(*q(0, t0), yP(y + .95))]; L = np.hypot(*(p4[1] - p4[0])) / S; w = np.hypot(*(p4[3] - p4[0])) / S / rows; B.quad('solar', *A, uv=((0, w / 2.6), (L / 2.6, w / 2.6), (L / 2.6, 0), (0, 0))); B.quad('paint', *A[::-1], col='#85898c')
solarf(c2((175, 316), (475, 336), (472, 400), (172, 378)), EH, 4); solarf(c2((584, 342), (685, 348), (683, 398), (582, 390)), EH, 3); solarf(c2((143, 560), (746, 602), (742, 666), (140, 624)), EH, 4)
for q4, h in ((c2((62, 330), (128, 335), (125, 411), (58, 407)), 1.6), (c2((838, 397), (898, 400), (895, 447), (836, 443)), 2.4), (c2((62, 530), (112, 535), (110, 572), (58, 568)), 2.0)): b_ = PG(q4); prism(B, b_, yP(EH), yP(EH + h), 'wallst', 'roofc')
for p, h, w in ((c2((522, 344))[0], .9, 6), (c2((155, 259))[0], .6, 4), (c2((825, 306))[0], .6, 4)): c = np.array(R(*p)); y = yP(EH if p[1] > 465 else 20); B.box('skyg', (X(c[0]), Z(c[1])), (1, .06), w, 3.4 if w == 6 else 1.9, y / S, y / S + h)
for p in c2((136, 430), (424, 450), (493, 455), (536, 458), (612, 462), (898, 483), (414, 566), (484, 574), (533, 578), (604, 582), (891, 602)): c = np.array(R(*p)); B.box('paint', (X(c[0]), Z(c[1])), (1, .06), 1.0, .9, yP(EH) / S, yP(EH) / S + 1.0, col='#ecebe6')
# 북쪽·동쪽 창
es = Side(*outward(R(1412, 385), R(1842, 415), R(1620, 450)), P0, B)
for i in range(18):
    q = 5 + i * 7.6
    if es.xz(q + 1, 0)[0] < R(1773, 0)[0] and es.xz(q + 1, 0)[0] > R(1625, 0)[0]: y0 = 14.2
    else: y0 = 9.
    es.box('paint', q - .15, q + 3.35, 0, .12, y0 - .15, 17.15, '#bdb8ad'); es.face('rglass', q, q + 3.2, .14, y0, 17)
te = Side(*outward(R(1988, 425), R(1981, 592), R(1900, 500)), P0, B); [(te.box('paint', q - .15, q + 5.15, 0, .12, y - .15, y + 3.15, '#bdb8ad'), te.face('tglass', q, q + 5, .14, y, y + 3)) for q in np.arange(4, te.L - 7, 7.5) for y in (1.2, 7.2)]
pg = [np.array(R(*p)) for p in c2((985, 508), (1120, 517), (1118, 578), (984, 574))]      # 동쪽 옥상 그늘 시렁
for i in range(7): a, b = pg[0] + (pg[1] - pg[0]) * i / 6, pg[3] + (pg[2] - pg[3]) * i / 6; B.bar('paint', V(*a, yP(15.6)), V(*b, yP(15.6)), .13, '#f0efea', 4); [B.bar('paint', V(*p, yP(12)), V(*p, yP(15.6)), .13, '#e6e4de', 4) for p in (a, b) if i % 2 == 0]
for i in range(6): a, b = pg[0] + (pg[3] - pg[0]) * i / 5, pg[1] + (pg[2] - pg[1]) * i / 5; B.bar('paint', V(*a, yP(15.75)), V(*b, yP(15.75)), .1, '#f0efea', 4)
SC = big(SEC.difference(SEB.buffer(.05))); flat('turf', SC, C(yP(3)), 0, None, True, B); parapet(B, SC, yP(-1), 7.2, .9, 'wallst'); sc = Side(*outward(R(1983, 604), R(1981, 655), R(1940, 630)), P0, B); sc.face('tglass', 1.5, sc.L - 1.5, .05, .3, 5)      # 동남쪽 식당 마당
