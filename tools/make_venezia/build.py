# 베네치아메가몰·황학동 롯데캐슬 베네치아 모델 — python3 build.py 출력폴더 → land·mall·towers·signs .glb
import sys
from kit import *; from kit import _r
OUT_ = os.path.abspath(sys.argv[1]); os.makedirs(OUT_, exist_ok=True)
YB, YF, YR, YT = B0 / S, FL / S, B0 / S + HROOF, B0 / S + HTOW; Y1 = YF + H1F; HY = lambda f, p: h1(f, p) / S
g_ = lambda x, z: gh(x, z) / S
near = lambda p, px, py, r: dist(p, D(px, py)) < r * K
CEN = {}
def done(n, root, c=(OX, OZ)):                           # c = 장소 좌표(raw). 편집기 배경(ctx)은 옮기지 않은 것을 쓴다
    os.makedirs(OUT_ + '/ctx', exist_ok=True); save(f'{OUT_}/ctx/{n}.glb', root); dx, dz = X(c[0]), Z(c[1]); CEN[n] = R1(c)
    for m in G: G[m][0][:] = [(p[0] - dx, p[1], p[2] - dz) for p in G[m][0]]
    save(f'{OUT_}/{n}.glb', root); G.clear()
def dens(P, d=5.0):                                      # 긴 변을 나눈다
    o = []
    for a, b in zip(P, P[1:]): n = max(1, ceil(dist(a, b) / d)); o += [tuple(np.array(a) + (np.array(b) - a) * i / n) for i in range(n)]
    return o + [P[-1]]
# ══ 땅 ══
EDG = unary_union([g.exterior for g in BLOCKS])
def wallmat(p, name):
    if name == 'strip': return 'strp' if D(0, 1000)[1] < p[1] else 'conc'
    if name == 'bed': return 'pg'
    if name in ('deck',): return 'back' if RECESS.distance(Point(p)) < .4 else 'rib'
    return 'pg' if name in ('plaza', 'bld', 'pass') else 'conc'
for n, g, f, m in REG:
    if n != 'bld': flat(m, g, lambda x, z, f=f: f(x, z) / S, cell=6 if n not in ('pass', 'tile') else 24)
    if n == 'bld': continue
    for ri, rg in enumerate([g.exterior, *g.interiors]):
        P = [tuple(q) for q in rg.coords]; P = P if Polygon(P).exterior.is_ccw != (ri == 0) else P[::-1]; P = dens(P); s = 0      # 안쪽이 오른손: 바깥을 보는 벽
        for a, b in zip(P, P[1:]):
            if dist(a, b) < .05: continue
            w = Wall(a, b); i0, o0, i1, o1 = [], [], [], []
            for q, I, O in ((a, i0, o0), (b, i1, o1)):
                e = np.array(q) + (np.array(w.raw(w.L / 2)) - q) * .02; I.append(float(f(np.array([e[0] - w.n[0] * .06]), np.array([e[1] - w.n[1] * .06]))[0])); O.append(gh(e[0] + w.n[0] * (.6 if EDG.distance(Point(e)) < .3 else .12), e[1] + w.n[1] * (.6 if EDG.distance(Point(e)) < .3 else .12)))
            if max(i0[0] - o0[0], i1[0] - o1[0]) < .03: s += w.L; continue
            mt = wallmat(w.raw(w.L / 2), n); t = TX[mt][1]; ya, yb_ = i0[0] / S, i1[0] / S; la, lb = min(ya, o0[0] / S - .25), min(yb_, o1[0] / S - .25); quad(mt, w.P(0, 0, la), w.P(w.L, 0, lb), w.P(w.L, 0, yb_), w.P(0, 0, ya), ((s / t[0], (ya - la) / t[1]), ((s + w.L) / t[0], (yb_ - lb) / t[1]), ((s + w.L) / t[0], 0), (s / t[0], 0))); s += w.L
# 부지 둘레를 땅 밑까지(보도와 틈이 보이지 않게)
for g in BLOCKS:
    P = dens(ring(g))
    for a, b in zip(P, P[1:]): w = Wall(a, b); A, B = gh(*(np.array(a) - w.n * .15)) / S, gh(*(np.array(b) - w.n * .15)) / S; A, B = [min(v, HY(outer, np.array(q) + w.n * .6) + .2) for v, q in ((A, a), (B, b))]; quad('conc', w.P(0, 0, A - 1.4), w.P(w.L, 0, B - 1.4), w.P(w.L, 0, B), w.P(0, 0, A))
# 화단 경계석
for n, g, f, m in REG:
    if n == 'bed' and g.area > 20:
        P = dens(ring(g), 6)
        for a, b in zip(P, P[1:]): w = Wall(a, b); ya, yb_ = HY(f, w.raw(.05, -.2)), HY(f, w.raw(w.L - .05, -.2)); beam('paint', w.P(0, -.12, ya + .1), w.P(w.L, -.12, yb_ + .1), .3, .12, '#cf9f8d')
_ok = MAIN.buffer(-.3)
def line(l, w, col, y=None, o=.035, dash=None):          # 바닥 선
    P = pts(l, 3.0); s = 0
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if y is None and not _ok.contains(Point(a)) or y is None and not _ok.contains(Point(b)): continue
        if dash and i % dash[0] >= dash[1]: continue
        W = Wall(a, b); q = y or g_; quad('paint', W.P(0, w / 2, q(*a) + o), W.P(W.L, w / 2, q(*b) + o), W.P(W.L, -w / 2, q(*b) + o), W.P(0, -w / 2, q(*a) + o), None, col)
LL = lambda a, b, off: substring(LOW, a, b).parallel_offset(abs(off), 'right' if off > 0 else 'left')
_sg = 1 if SOUTH.contains(LOW.parallel_offset(3, 'right').interpolate(.5, normalized=True)) else -1; side = lambda a, b, off: LL(a, b, off * _sg)      # off > 0 = 데크 쪽
LE = LOW.length
line(side(8, LE - 6, -(LW - .5)), .13, '#e9b93a'); line(side(8, LE - 6, LW - .6), .13, '#e9b93a'); line(substring(LOW, 20, LE - 20), .12, '#f0f0ee', dash=(3, 1))
def arrow(s, rev=False):                                 # 바닥 화살표
    p = LOW.interpolate(s); q = LOW.interpolate(s + (1 if not rev else -1)); a = atan2(q.y - p.y, q.x - p.x); W = cw((p.x, p.y), a, 3.2); y = g_(p.x, p.y) + .04; o = 1.0; quad('paint', W.P(0, o + .1, y), W.P(2, o + .1, y), W.P(2, o - .1, y), W.P(0, o - .1, y), None, '#f3f3f1'); tri('paint', W.P(2, o + .45, y), W.P(3.2, o, y), W.P(2, o - .45, y), None, '#f3f3f1')
for s in np.arange(60, LE - 40, 62): arrow(float(s), True)
for s in np.arange(70, LE - 30, 11.0):                   # 주황 시선 유도봉(상가 쪽)
    p = side(0, LE, -(LW - .1)).interpolate(s if _sg > 0 else s)
    if PASS.buffer(3).distance(p) > 0 and abs(P_(p.x, p.y)[0] - 1248) > 30: q = (p.x, p.y); y = g_(*q); cyl('paint', q, y, y + .75, .05, .05, 6, '#ea5a2a'); cyl('paint', q, y + .32, y + .44, .055, .055, 6, '#f6f6f4')
# ── 데크: 앞보·기둥·윗바닥·난간 ──
DY = lambda x, z: h1(DH, (x, z)) / S
SLAB = RECESS.union(lowpart(S0R, S1R, FACE).difference(lowpart(S0R, S1R, LW)).intersection(SOUTH)).buffer(.05).buffer(-.05).difference(R_U.buf(.3)); flat('gran', SLAB, lambda x, z: DH(x, z) / S, cell=8); flat('conc', SLAB, lambda x, z: DH(x, z) / S - .75, down=True, cell=12)
XR = lambda p: P_(*p)[0]
GX_ = [(px - hw, px + hw) for px, hw in GATE_S]; ingate = lambda p, m=0: any(a - m < XR(p) < b + m for a, b in GX_)
fl = side(S0R, S1R, LW + .05); FP = pts(fl, 4.0); FP = FP if XR(FP[0]) > XR(FP[-1]) else FP[::-1]      # 아랫길(북쪽)에서 보아 왼 → 오른
for a, b in zip(FP, FP[1:]):
    w = Wall(a, b); ya, yb_ = DY(*a), DY(*b); mid = w.raw(w.L / 2); g0 = ingate(mid)
    for m, h0, h1_ in (('pgd', -1.0, -.1 if g0 else 0), *((() if g0 else (('blk', 0, .5),)))): t = TX[m][1]; s = LOW.project(Point(a)) / S; quad(m, w.P(0, 0, ya + h0), w.P(w.L, 0, yb_ + h0), w.P(w.L, 0, yb_ + h1_), w.P(0, 0, ya + h1_), ((s / t[0], (h1_ - h0) / t[1]), ((s + w.L) / t[0], (h1_ - h0) / t[1]), ((s + w.L) / t[0], 0), (s / t[0], 0)))
    if not g0: w2 = Wall(w.raw(0, -.25), w.raw(w.L, -.25)); beam('pgd', w.P(0, -.12, ya + .58), w.P(w.L, -.12, yb_ + .58), .32, .1); quad('pg', w.P(w.L, -.25, yb_ - .05), w.P(0, -.25, ya - .05), w.P(0, -.25, ya + .5), w.P(w.L, -.25, yb_ + .5), ((0, .1), (.5, .1), (.5, 0), (0, 0))); fence([w.raw(0, -.12), w.raw(w.L, -.12)], 'rail', .8, lambda x, z, ya=ya: DY(x, z) + .56)
COLS = []
for s in np.arange(S0R + 3, S1R, 12.4):
    for o in (LW + .9, FACE + RDP - 1.6):
        q = side(0, LE, o); p = q.interpolate(s / LE, normalized=True); c = (p.x, p.y)
        if not SLAB.buffer(.5).contains(p): continue
        w = Wall(*[(v.x, v.y) for v in (LOW.interpolate(max(0, s - 1)), LOW.interpolate(s + 1))]); post('pgc', c, atan2(w.u[1], w.u[0]), .95, .95, HY(LH, c) - .2, DY(*c) - .72); COLS.append(c)
# 데크 밑이 막힌 구간(동·서쪽 끝)의 옹벽 위 난간, 윗길로 오르는 벽
for a, b in ((34, S0R - 1), (S1R + 1, LE - 34)):
    L = side(a, b, FACE + .5); P = [p for p in pts(L, 4)]
    for p, q in zip(P, P[1:]):
        if DY(*p) - HY(LH, p) > .7: W = Wall(p, q); beam('pg', V3(p, DY(*p) + .42), V3(q, DY(*q) + .42), .35, .6); fence([p, q], 'rail', .85, lambda x, z: DY(x, z) + .4)
# ── 아랫길 위를 건너는 보 ──
def podhit(p, n):                                        # p에서 n 쪽으로 상가 벽까지의 거리(raw)
    l = LineString([p, np.array(p) + np.array(n) * 30]); q = l.intersection(POD.buffer(-.2)); return None if q.is_empty else Point(p).distance(q)
TS = unary_union([t['S'] for t in TW.values()])
for s in np.arange(S0R + 3, S1R, 12.4):
    p = side(0, LE, LW + .9).interpolate(s / LE, normalized=True); t = LOW.interpolate(s + 1), LOW.interpolate(s - 1); u = np.array((t[0].x - t[1].x, t[0].y - t[1].y)); u /= np.hypot(*u); n = np.array((u[1], -u[0])); n = n if NORTH.contains(Point(np.array((p.x, p.y)) + n * 8)) else -n; d = podhit((p.x, p.y), n)
    if d is None or ingate((p.x, p.y), 8): continue
    y = DY(p.x, p.y); beam('pgd', V3((p.x, p.y), y + .1), V3(np.array((p.x, p.y)) + n * (d + .5), y + .1), .8, 1.1)
    if TS.buffer(10).contains(p): [beam('pgd', V3((p.x, p.y), y + e), V3(np.array((p.x, p.y)) + n * (d + .5), y + e), .8, 1.1) for e in (5.6, 11)]
# 요금소·차단기·안내판
q = D(1640, 1013); w = cw(q, 0, 3); y = YB; w.box('paint', 0, 3, -1, 1, y, y + 2.7, '#35302e'); w.box('shop', .2, 2.8, 1, 1.02, y + .9, y + 2.2, None, 'f'); w.back('shop', .2, 2.8, y + .9, y + 2.2, -1.02)
for px in (1600, 1690): c = D(px, 1003); cyl('paint', c, YB, YB + 1.1, .18, .18, 8, '#e9a423'); beam('paint', V3(c, YB + 1.0), V3((c[0] - 5, c[1] - 3.4), YB + 1.0), .1, .12, '#f0c63a')
PART[0] = '주차장'
def colsign(px, *ks):                                    # 동쪽(난계로)에서 들어오며 보이는 기둥 앞 안내판
    c = min(COLS, key=lambda c: abs(XR(c) - px) + (c[1] - D(0, 1000)[1]) * .5); w = cw(c, -pi / 2, 1.5); w = Wall(w.raw(0, .5), w.raw(1.5, .5)); y = YB + 3.3
    for k in ks: y -= btex.SG[k][4] + .06; sign(k, w, .75, y, .08)
colsign(1795, 'pmall', 'p2m'); colsign(1700, 'inb')
w = cw(D(1740, 1005), -pi / 2, 6); w = Wall(D(1742, 1018), D(1742, 1003)); w.box('paint', -1, w.L + 1, -.08, 0, YB + 3.05, YB + 3.85, '#4a2c36'); sign('pin', w, w.L / 2, YB + 3.1, .06, 4.2, .62)
# ── 윗길 남쪽 화단: 방음벽·난간·울타리 ──
def along(r_, a, b, off):                                # 길 r_의 마디 a~b(px) 구간을 off만큼 옮긴 선(+ = 남쪽)
    s0, s1 = [r_.line.project(Point(D(*q))) for q in (a, b)]; L = substring(r_.line, s0, s1); A, B = [L.parallel_offset(abs(off), e) for e in ('left', 'right')]; return (A if (A.interpolate(.5, normalized=True).y > L.interpolate(.5, normalized=True).y) == (off > 0) else B)
STY = lambda x, z: gh(x, z) / S
def onstrip(L, h=.9): return [p for p in pts(L, 4) if any(g.buffer(-.25).contains(Point(p)) for g in BLOCKS[1:])]
def runs(P, gap=7):
    o = [[]]
    for p in P:
        if o[-1] and dist(o[-1][-1], p) > gap: o.append([])
        o[-1].append(p)
    return [r_ for r_ in o if len(r_) > 1]
for R_ in runs(onstrip(along(R_U, (745, 1044), (1480, 1140), 7.1))):
    for p, q in zip(R_, R_[1:]): beam('pg', V3(p, STY(*p) + .75), V3(q, STY(*q) + .75), .35, .95)
    fence(R_, 'nwall', 2.6, lambda x, z: STY(x, z) + .74)
    hedge([tuple(np.array(p) + (0, 1.7)) for p in R_ if all(g.buffer(-.9).contains(Point(np.array(p) + (0, 1.7))) for g in [max(BLOCKS[1:], key=lambda g: g.area)])], .9, 1.1, STY)
for R_ in runs(onstrip(along(R_21, (330, 1196), (1428, 1318), -5.3))): [beam('pg', V3(p, STY(*p) + .5), V3(q, STY(*q) + .5), .3, .7) for p, q in zip(R_, R_[1:])]; fence(R_, 'iron', 1.6, lambda x, z: STY(x, z) + .48)
PART[0] = '아파트'                                       # 난계로 쪽 LOTTE CASTLE 담과 사철나무 화단
w = Wall(D(1985, 1106), D(2098, 1103)); w = Wall(w.q, w.p); y = STY(*w.raw(w.L / 2)); lo = STY(*w.raw(1.0))
w.box('pg', 0, 9.5, -.5, 0, lo - .6, lo + 3.0); w.box('pgd', -.05, 9.55, -.55, .05, lo + 3.0, lo + 3.15); w.box('pg', 9.5, w.L, -.5, 0, lo - .6, lo + 4.2); w.box('pgd', 9.45, w.L + .05, -.55, .05, lo + 4.2, lo + 4.35); sign('lotte', w, 4.75, lo + 1.5, .06)
w = Wall(D(2100, 1110), D(2100, 1098)); w.box('pg', -.1, w.L + .1, -.5, 0, lo - 1, lo + 3.0)
hb = lambda y: [D(x, y) for x in np.linspace(2016, 2096, 10)]; hedge(hb(1026), 1.5, .9, STY); hedge(hb(1038), 1.5, .9, STY)
w = Wall(D(2104, 1046), D(2104, 1018)); y = STY(*D(2103, 1030)); w.box('pg', 0, w.L, -.3, 0, y - .8, y + .7); w.box('paint', .2, w.L - .2, 0, .08, y - .75, y + .62, '#e4e1da'); sign('guide', w, w.L / 2, y - .36, .12, None, .95)
c = D(2112, 1098); y = STY(*c); w = cw(c, -pi / 2, .9); w.box('paint', 0, .9, -.25, .25, y, y + 3.6, '#2c2a29'); sign('apt', w, .45, y + .35, .28)
# ── 103동 남쪽 환기동: 연두 금속판 + 가로살 ──
for poly, h in ((G_((1122, 1108), (1182, 1104), (1254, 1121), (1250, 1140), (1228, 1138), (1134, 1116)), 2.2), (G_((1262, 1120), (1332, 1112), (1432, 1104), (1434, 1130), (1396, 1164), (1300, 1168), (1262, 1152)), 2.8)):
    y = DK / S + .3
    for w in walls(poly): w.face('paint', 0, w.L, y, y + h * .55, 0, 0, '#a9c04a'); w.face('louv', 0, w.L, y + h * .55, y + h)
    flat('paint', poly, y + h, '#6f9a80')
    for t in np.linspace(.08, .92, 12): a, b = [np.array(poly.exterior.interpolate(v, normalized=True).coords[0]) for v in (t / 2, 1 - t / 2)]; beam('paint', V3(a, y + h + .14), V3(b, y + h + .14), .25, .12, '#dfe6dd')
# ── 북쪽 광장: 조형물·환기탑·나무 ──
c0 = D(1118, 462); yc = g_(*c0); cyl('pg', c0, yc - .1, yc + .45, 2.1, None, 20)
for i in range(3):                                       # 노란 꽃잎 조형물
    a = 2 * pi * i / 3 + .4; q0 = np.array((X(c0[0]), yc + .45, Z(c0[1]))); P = [(q0 + np.array((cos(a) * r, h, sin(a) * r)), w_) for r, h, w_ in ((.15, 0, .35), (.5, 1.3, .7), (1.1, 2.5, .72), (1.9, 3.5, .45), (2.5, 4.2, .06))]; v = np.array((-sin(a), 0, cos(a)))
    for (p, wa), (q, wb) in zip(P, P[1:]): A, B, C, E_ = tuple(p - v * wa), tuple(p + v * wa), tuple(q + v * wb), tuple(q - v * wb); quad('paint', A, B, C, E_, None, '#f0b92c'); quad('paint', B, A, E_, C, None, '#e0a51f')
for i in range(6): a = 2 * pi * i / 6; c = (c0[0] + 11.2 * cos(a), c0[1] + 11.2 * sin(a)); y = g_(*c); i % 3 and post('paint', c, a, 1.5, .5, y - .1, y + .5, '#d8d2c8')
def vent(px, py, kind=0):                                # 환기탑: 분홍돌 받침 + 주황 테 루버
    c = D(px, py); y = g_(*c); post('pg', c, 0, 3.2, 1.8, y - .2, y + 1.0); w = cw(c, 0, 2.8); w.box('louv', 0, 2.8, -.7, .7, y + 1.0, y + 3.2); [w.box('paint', a, a + .22, -.8, .8, y + 1, y + 3.5, '#e07a35' if not kind else '#dfe3e4') for a in (-.1, 2.68)]; w.box('paint', -.1, 2.9, -.8, .8, y + 3.2, y + 3.5, '#e07a35' if not kind else '#dfe3e4')
vent(1265, 448); vent(1420, 440); vent(1790, 480, 1); vent(700, 560, 1)
for i, g in enumerate(BEDS):
    a = g.minimum_rotated_rectangle; E_ = list(a.exterior.coords); L = max(((E_[0], E_[1]), (E_[1], E_[2])), key=lambda e: dist(*e)); m = np.array(a.centroid.coords[0]); u = (np.array(L[1]) - L[0]); n = max(1, int(np.hypot(*u) // 11))
    for k in range(n): p = tuple(m + u * ((k + .5) / n - .5) * .86); g.contains(Point(p)) and tree(p, g_(*p), _r.uniform(4.6, 6.2), 'p' if i % 2 else 'o')
    for k in range(n): p = tuple(m + u * ((k + .95) / n - .5) * .86); g.buffer(-1).contains(Point(p)) and blob(X(p[0]), g_(*p) - .1, Z(p[1]), .8, .8, '#5f8a42', 6)
for py in (665, 715, 765, 812): p = D(2136, py); tree(p, g_(*p), 5)
for k, (x_, y_) in enumerate(((1630, 430), (1648, 444), (1636, 452))): tree(D(x_, y_), g_(*D(x_, y_)), 3.4 - k * .3, 'p')
for px, py in ((1400, 1095), (1440, 1096), (1392, 1180), (1360, 1195), (360, 1040), (420, 1050), (470, 1080)): p = D(px, py); tree(p, g_(*p), 5)
for g in BLOCKS[1:]:
    if g.centroid.y > D(0, 1000)[1]:
        q = g.buffer(-1.9)
        for z in geoms(q, 6):
            b = z.bounds
            for x_ in np.arange(b[0] + 3, b[2], 15): l = LineString([(x_, b[1]), (x_, b[3])]).intersection(z); l.is_empty or l.geom_type != 'LineString' or (lambda p: tree(p, g_(*p), _r.uniform(3.6, 5), 'o'))(tuple(l.interpolate(.5, normalized=True).coords[0]))
for px in range(1578, 1690, 15): p = D(px, 965); near(p, 1578, 965, 4) or (cyl('paint', p, YB + .1, YB + .6, .32, .5, 10, '#4a4746'), tree(p, YB + .55, 1.3, 'c'))      # 통로 앞 둥근 화분
def lamp(p): y = g_(*p); cyl('paint', p, y, y + 4.6, .08, .06, 6, '#9da3a7', False); cyl('paint', p, y + 4.55, y + 4.75, .25, .95, 12, '#e9e2cf', True, True)
for q in ((640, 585), (880, 505), (1240, 470), (1500, 462), (1760, 490), (1930, 545), (2116, 620), (2120, 760), (2120, 900)): lamp(D(*q))
done('land', 'VeneziaLand')
exec(open(os.path.join(HERE, 'mall.py'), encoding='utf8').read()); done('mall', 'VeneziaMall', R1(D(1118, 640)))
exec(open(os.path.join(HERE, 'towers.py'), encoding='utf8').read()); done('towers', 'VeneziaTowers', R1(D(1560, 800)))
SLOT = {}; M = {}
for k, L in SQ.items():
    n, x, y, w, h = CELL[k]; u0, v0, u1, v1 = x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024
    for a, b, c, bw, bh, nx, nz in L: tx, tz = nz * bw / 2, -nx * bw / 2; quad(f'shopsign{n}', (a - tx, b, c - tz), (a + tx, b, c + tz), (a + tx, b + bh, c + tz), (a - tx, b + bh, c - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    if k not in btex.FIXED: q = L[0]; SLOT[k] = dict(name=' '.join(btex.SG[k][0].split()), shop=btex.SG[k][5], cell=list(CELL[k]), w=q[3], h=q[4], at=[[round(v, 2) for v in (a, b + bh / 2, c, nx, nz)] for a, b, c, bw, bh, nx, nz in L])
save(f'{OUT_}/signs.glb', 'VeneziaSigns', G, {f'shopsign{i}': (p, 2) for i, p in enumerate(PAGES)}); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SG) - set(SQ))
