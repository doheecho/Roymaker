# 하나·유보라 상가(왕십리로): 1층 가게, 2층 테두리 창, 벽돌 간판 띠, 3층 유리, 회색 세로판. s = 동쪽 끝에서 서쪽으로(m)
PART[0] = '하나·유보라 상가'; w = fw((555, 333), (163, 320), (360, 200)); L = w.L; y = Y(PF); k_ = L / 83.; sc = lambda s: s * k_
F2, BB_, F3, TP, RT = 4.6, 9.0, 11.2, 14.7, 17.4; W2 = sc(71.5)      # 층 높이, 서쪽 낮은 끝
bodyE = PD.intersection(G_((215, 250), (600, 250), (600, 450), (215, 450))) if 0 else PD
_cutx = lambda s: w.P(s, 0, 0)
def px_at(s, o=0): p = w.P(s, o, 0); return (p[0] * S + OX, p[2] * S + OZ)
a_, b2 = np.array(px_at(W2)), np.array(px_at(W2, -60)); west = Polygon([a_, b2, b2 + (a_ - np.array(px_at(W2 - 60))), a_ + (a_ - np.array(px_at(W2 - 60)))]).buffer(0).intersection(PD); east = PD.difference(west.buffer(.01)); TWS = unary_union([TW['HN101'], TW['HN102']])
def glassf(m, s0, s1, o, y0, y1, rep=None): band(w, m, s0, s1, y0, y1, o, rep)
def reveal(s0, s1, y0, y1, dp, m='pdark', col=None):    # 안으로 들어간 칸의 옆·위·아래
    w.rt(m, s0, -dp, 0, y0, y1, col); w.lt(m, s1, -dp, 0, y0, y1, col); w.bot('paint', s0, s1, -dp, 0, y1, '#3a3d40'); w.top('conc', s0, s1, -dp, 0, y0)
def framebox(s0, s1, y0, y1, col, t=.32, d=.28):        # 2층 둥근 색 테두리
    w.box('paint', s0, s1, 0, d, y1 - t, y1, col, 'frltb'); w.box('paint', s0, s0 + t, 0, d, y0, y1, col, 'frltb'); w.box('paint', s1 - t, s1, 0, d, y0, y1, col, 'frltb')
# ── 지붕·뒷벽·동쪽 벽 ──
flat_('croof', east.difference(TWS), y + TP); flat_('croof', west, y + 9.7)
for q, top_ in ((east, RT), (west, 10.7)):
    for v in ring(q)[0]:
        c = v.P(v.L / 2, 0, 0); p = (c[0] * S + OX, c[2] * S + OZ)
        if abs((np.array(c)[[0, 2]] - w.a) @ w.n) < .3 and abs(v.n @ w.n) > .9: continue      # 앞면은 따로
        if TWS.buffer(.6).contains(Point(p)): continue
        inner = q is west and east.distance(Point(p)) < .3
        if inner: continue
        ey = P_(*p)[0] > 545; lo = y - .6
        if q is east and west.distance(Point(p)) < .3: v.face('hst', 0, v.L, 0, y + 9.7, y + top_)
        elif q is east: v.face('pbrick' if ey else 'hst', 0, v.L, 0, lo, y + F3); v.face('pscr', 0, v.L, 0, y + F3, y + top_)
        else: v.face('pbrick', 0, v.L, 0, y + F2, y + top_)
        v.back('pscr', 0, v.L, -.3, y + (TP if q is east else 9.7), y + top_); v.top('paint', 0, v.L, -.3, .04, y + top_, '#8b9093')
# ── 1층 ── (종류, 시작, 끝)
w.face('pbrick', 0, sc(5), 0, y - .6, y + F3); w.box('pdark', sc(5), W2, -.05, .12, y + 3.7, y + F2, None, 'frlb'); w.face('pdark', sc(5), W2, 0, y - .6, y + .05)
def shopf(s0, s1, m='pglass', h=3.7): glassf(m, s0, s1, 0, y, y + h); [w.box('pdark', s - .12, s + .12, 0, .1, y, y + h, None, 'frl') for s in (s0, s1)]
shopf(sc(5), sc(9.5))
s0, s1 = sc(9.5), sc(18.5); reveal(s0, s1, y - .1, y + 3.7, 9, 'gren'); w.face('paint', s0, s1, -9, y - .1, y + 3.7, None, '#17181a'); w.box('paint', s0 + .2, s1 - .2, .0, .16, y + 3.3, y + 3.72, '#e9d23a', 'frltb'); lab(w, 'parkb', (s0 + s1) / 2, y + 3.32, .36, .18); tx_(w, 'hana', (s0 + s1) / 2, y + 3.78, .72, .18)
[w.box('paint', s - .12, s + .12, .5, .75, y - .2, y + .85, '#26282a', 'frltk') for s in (sc(5.8), sc(8), s0 - .3, s1 + .4)]
w.box('plouv', sc(18.5), sc(23.5), 0, .25, y - .2, y + 3.4, None, 'frlt')
shopf(sc(23.5), sc(37)); tx_(w, 'sushi', sc(28.5), y + 3.82, .62, .18); bdl(w, 'sushib', sc(31), y + 2.95, .68, .2, '#d9d3d6')
for s in (24.6, 27.6, 28.6, 33): w.box('paint', sc(s) - .35, sc(s) + .35, .5, .58, y, y + 1.9, _q.choice(['#f1ece6', '#e8e1da', '#f6efe9']), 'frltk'); w.box('paint', sc(s) - .28, sc(s) + .28, .58, .6, y + .7, y + 1.75, _q.choice(['#c9543a', '#d88a4a', '#b0432e']), 'f')
s0, s1 = sc(37), sc(42); reveal(s0, s1, y, y + 3.7, 5, 'hst'); w.face('pglass', s0, s1, -5, y, y + 3.7); [w.box('hst', s - .35, s + .35, -.7, .05, y, y + 3.7, None, 'frlk') for s in (s0 + .35, s1 - .35)]
shopf(sc(42), sc(48)); bdl(w, 'bank', sc(45), y + 3.72, .62, .2, '#1f4fa8')
shopf(sc(48), sc(54.5)); tx_(w, 'pharm', sc(51.2), y + 3.78, .72, .18); w.box('paint', sc(48.3), sc(54.2), .1, 1.1, y + 3.0, y + 3.5, '#2350a8', 'frltb'); [tx_(w, 'pharm2', sc(s), y + .7, 1.7, .08) for s in (49.1, 53.6)]
shopf(sc(54.5), sc(63.5)); tx_(w, 'udon', sc(59), y + 3.76, .74, .18); w.box('paint', sc(54.7), sc(63.3), .1, 1.0, y + 2.95, y + 3.2, '#d8cdb8', 'frltb'); [w.box('kwood', sc(s), sc(s) + 1.1, .0, .3, y, y + 2.95, None, 'frl') for s in (54.8, 57.8, 62)]; [w.box('paint', sc(s), sc(s) + .9, .4, .8, y + .05, y + .95, '#e4e6e6', 'frltk') for s in (55.2, 56.5, 60.4, 61.5)]
shopf(sc(63.5), sc(69)); tx_(w, 'gym', sc(68.3), y + .3, 2.0, .2); w.box('hst', sc(69), W2, -.05, .12, y - .5, y + F2, None, 'frlb')
# ── 2층 ──
w.box('pdark', sc(5), W2, -.02, .06, y + F2, y + F2 + .25, None, 'f')
framebox(sc(5.3), sc(23.6), y + F2 + .2, y + BB_, '#d9602e'); glassf('navy', sc(5.6), sc(23.3), 0, y + F2 + .2, y + BB_ - .3); w.box('paint', sc(5.7), sc(23.2), 0, .1, y + BB_ - 1.95, y + BB_ - .36, '#1d2a6e', 'fb'); tx_(w, 'sdwin', sc(14.4), y + BB_ - 1.9, 1.45, .12)
framebox(sc(24), sc(41), y + F2 + .2, y + BB_, '#e6b52c'); glassf('teal', sc(24.3), sc(40.7), 0, y + F2 + .2, y + BB_ - .3); w.box('paint', sc(24.4), sc(40.6), 0, .1, y + BB_ - 1.75, y + BB_ - .36, '#2f8f97', 'fb'); tx_(w, 'on1', sc(32.5), y + BB_ - 1.72, 1.3, .12); tx_(w, 'on2', sc(32.5), y + F2 + .55, 1.95, .08)
def terrace(s0, s1, m, frame=None, n=0):                # 안으로 들어간 2층 테라스: 뒤 유리, 앞 난간, 돌기둥
    reveal(s0, s1, y + F2, y + BB_, 2.6, 'hst'); glassf(m, s0, s1, -2.6, y + F2, y + BB_); P = [px_at(s, -.1) for s in np.linspace(s0, s1, 6)]; fence(P, 'krail', 1.1, None, [(y + F2) * S] * 6)
    [w.box('hst', s - .45, s + .45, -.95, -.05, y + F2, y + BB_, None, 'frl') for s in np.linspace(s0, s1, n + 2)[1:-1]]
    frame and framebox(s0 - .1, s1 + .1, y + F2 + .1, y + BB_, frame)
terrace(sc(41.3), sc(47.2), 'pgl2'); terrace(sc(47.6), sc(66.4), 'navy', '#d9602e', 3); terrace(sc(66.8), W2 - .1, 'pgl2')
for k, s in (('md1', 50), ('md2', 54.6), ('md3', 59.6), ('md1', 64.2)): tx_(w, k, sc(s), y + F2 + (1.9 if k != 'md2' else 1.35), .78 if k != 'md2' else 1.9, -2.5)
# ── 벽돌 띠와 간판 ──
w.face('pbrick', sc(5), W2, 0, y + BB_, y + F3); w.bot('paint', sc(5), W2, -.1, 0, y + BB_, '#5a4038'); w.box('paint', 0, W2, 0, .1, y + F3 - .12, y + F3, '#6f747777'[:7], 'frltb')
for k, s, h in (('gam', 9, .72), ('slp', 15.2, 1.0), ('slp2', 20.6, .78), ('eng', 27, .78), ('yudam', 33.4, .74), ('on365b', 39.6, .72), ('pt', 45.4, .85), ('bwork', 50.8, .76), ('sdm', 57.0, .62), ('sd24', 63.1, .86), ('talk', 67.3, .74)): tx_(w, k, sc(s), y + BB_ + (F3 - BB_ - h) / 2, h, .12)
# ── 3층 유리와 회색 세로판 ──
w.face('pscr', 0, sc(5), -.8, y + F3, y + RT); glassf('pgl3', sc(5), W2, -.8, y + F3, y + TP); w.top('croof', 0, W2, -.8, 0, y + F3); w.face('pscr', sc(5), W2, -.6, y + TP, y + RT); w.bot('paint', sc(5), W2, -.8, -.6, y + TP, '#5d6265'); w.back('pscr', 0, W2, -1.0, y + TP, y + RT); w.top('paint', 0, W2, -1.0, -.55, y + RT, '#8b9093'); w.rt('pscr', W2, -1.0, -.6, y + F3, y + RT); [w.box('pdark', s - .1, s + .1, -.85, -.7, y + F3, y + TP, None, 'frl') for s in np.arange(sc(5), W2, 4.6)]
# 옥상 설비
for s, o in ((12, -4), (18, -4.5), (38, -5), (43, -6)): p = px_at(sc(s), o); f = Fr(*p, 0); east.buffer(-3).difference(TWS.buffer(2)).contains(Point(p)) and box3('paint', f, -1.3, 1.3, -.8, .8, y + TP, y + TP + 1.6, '#d3d6d7')
# ── 서쪽 끝: 필로티 위 벽돌 상자(GS25) ──
w.face('pbrick', W2, L, 0, y + F2, y + 10.7); w.back('pbrick', W2, L, -.3, y + 9.7, y + 10.7); w.top('paint', W2, L, -.3, .04, y + 10.7, '#8b9093'); flat_('paint', west, y + F2, '#4a4d50'); tx_(w, 'gs25', sc(77), y + 6.3, 1.25, .1); P = [px_at(s, -.15) for s in np.linspace(W2, L, 5)]; fence(P, 'krail', 1.1, None, [(y + 10.7) * S] * 5)
for g_ in geoms(west, .1):                               # 필로티 천장(아래를 보는 면)
    V, T_ = earcut(g_)
    for i0, i1, i2 in T_:
        if (V[i1][0] - V[i0][0]) * (V[i2][1] - V[i0][1]) - (V[i1][1] - V[i0][1]) * (V[i2][0] - V[i0][0]) < 0: i1, i2 = i2, i1
        tri('paint', *[V3(V[i], y + F2 - .02) for i in (i0, i1, i2)], ((0, 0),) * 3, '#5d6265')
for s, o in ((72.6, -.6), (77.5, -.6), (82.3, -.6), (74.5, -5.5)): p = px_at(sc(s), o); f = Fr(*p, 0); west.buffer(1).contains(Point(p)) and box3('hmet', f, -.45, .45, -.45, .45, y - .5, y + F2, None, 'nsew')
v_ = [v for v in ring(east)[0] if west.distance(Point((lambda c: (c[0] * S + OX, c[2] * S + OZ))(v.P(v.L / 2, 0, 0)))) < .4 and v.L > 3]
for v in v_: v.face('pglass', 0, min(v.L, 9), .03, y, y + 3.6); v.face('hst', 0, v.L, 0, y - .5, y + F2)
# 앞마당: 계단턱·벤치·볼라드·배전함·가로수 화분
for s in (70, 74): w.box('paint', sc(s), sc(s) + 2.2, 2.6, 3.3, y - .1, y + .45, '#33363a', 'frltk')
[w.box('paint', sc(s), sc(s) + 1.7, 1.6, 2.5, y - .1, y + 1.35, '#8f9189', 'frltk') for s in (80.5, 78.4)]
out('mall', 'HanaUboraMall', PD.centroid.coords[0]); print('mall')
