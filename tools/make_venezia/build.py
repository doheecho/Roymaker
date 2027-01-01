# 베네치아메가몰·황학동 롯데캐슬 베네치아 모델 — python3 build.py 출력폴더 → land·mall·towers·signs .glb
import sys
from kit import *; from kit import _r
OUT_ = os.path.abspath(sys.argv[1]); os.makedirs(OUT_, exist_ok=True)
YB, YF, YR = B0 / S, FL / S, B0 / S + HROOF; Y1 = YF + H1F; YD = DK / S + .29; HY = lambda f, p: h1(f, p) / S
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
EDG = unary_union([g.exterior for g in BLOCKS]); YM = YB + 4.9      # YM = 데크 밑 가운데층 바닥
def wallmat(p, name):
    if name == 'strip': return 'strg' if D(0, 1000)[1] < p[1] else 'conc'
    if name == 'bed': return 'ro'
    if name == 'deck': return 'back' if RECESS.distance(Point(p)) < .4 else 'rib'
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
            mt = wallmat(w.raw(w.L / 2), n); ya, yb_ = i0[0] / S, i1[0] / S; la, lb = min(ya, o0[0] / S - .25), min(yb_, o1[0] / S - .25)
            def band(mt, y0a, y0b, y1a, y1b): t = TX[mt][1]; quad(mt, w.P(0, 0, y0a), w.P(w.L, 0, y0b), w.P(w.L, 0, y1b), w.P(0, 0, y1a), ((s / t[0], 1 - (y0a - YB) / t[1]), ((s + w.L) / t[0], 1 - (y0b - YB) / t[1]), ((s + w.L) / t[0], 1 - (y1b - YB) / t[1]), (s / t[0], 1 - (y1a - YB) / t[1])))
            if mt == 'back' and min(ya, yb_) > YM + .5: band('back', la, lb, YM, YM); band('conc', YM, YM, ya, yb_)
            elif mt == 'rib' and min(ya - la, yb_ - lb) > .7: band('rib', la, lb, ya - .45, yb_ - .45); band('pls', ya - .45, yb_ - .45, ya, yb_)
            else: band(mt if mt != 'back' else 'rib', la, lb, ya, yb_)
            s += w.L
for g in BLOCKS:                                         # 부지 둘레를 땅 밑까지(보도와 틈이 보이지 않게)
    P = dens(ring(g))
    for a, b in zip(P, P[1:]): w = Wall(a, b); A, B = gh(*(np.array(a) - w.n * .15)) / S, gh(*(np.array(b) - w.n * .15)) / S; A, B = [min(v, HY(outer, np.array(q) + w.n * .6) + .2) for v, q in ((A, a), (B, b))]; quad('conc', w.P(0, 0, A - 1.4), w.P(w.L, 0, B - 1.4), w.P(w.L, 0, B), w.P(0, 0, A))
for n, g, f, m in REG:                                   # 화단 경계석: 두툼한 분홍 화강석 두겁
    if n == 'bed' and g.area > 20:
        P = dens(ring(g), 6)
        for a, b in zip(P, P[1:]): w = Wall(a, b); ya, yb_ = HY(f, w.raw(.05, -.2)), HY(f, w.raw(w.L - .05, -.2)); beam('pls', w.P(0, -.16, ya + .12), w.P(w.L, -.16, yb_ + .12), .42, .18)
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
line(side(8, LE - 6, -(LW - .5)), .13, '#e9b93a'); line(side(8, LE - 6, LW - .6), .13, '#e9b93a'); line(side(LE - 130, LE - 8, -1.6), .1, '#4a90d9')
GR_ = side(S0R, S1R, LW + .1).buffer(.42, cap_style=2).intersection(MAIN); flat('grate', GR_, lambda x, z: LH(x, z) / S + .03, cell=8)      # 배수 그레이팅
def arrow(s, rev=False):                                 # 바닥 화살표
    p = LOW.interpolate(s); q = LOW.interpolate(s + (1 if not rev else -1)); a = atan2(q.y - p.y, q.x - p.x); W = cw((p.x, p.y), a, 3.2); y = g_(p.x, p.y) + .04; o = 0; quad('paint', W.P(0, o + .1, y), W.P(2, o + .1, y), W.P(2, o - .1, y), W.P(0, o - .1, y), None, '#f3f3f1'); tri('paint', W.P(2, o + .45, y), W.P(3.2, o, y), W.P(2, o - .45, y), None, '#f3f3f1')
for s in np.arange(60, LE - 40, 62): arrow(float(s), True)
def floortext(t, p, a, h, col='#f3f3f1', f='G9'):        # 바닥 글씨: a = 글 읽는 방향(라디안)
    gs, W_ = glyphs(f, t); W = cw(p, a, W_ * h); y = g_(*p) + .045
    for g in gs:
        V, T_ = earcut(g); q = [W.P(v[0] * h, -v[1] * h * 1.9, y) for v in V]
        for i, j, k in T_:
            if (V[j][0] - V[i][0]) * (V[k][1] - V[i][1]) - (V[j][1] - V[i][1]) * (V[k][0] - V[i][0]) < 0: j, k = k, j
            tri('paint', q[i], q[j], q[k], None, col)
floortext('상가', D(2040, 984), -pi / 2, 1.1); floortext('이마트', D(2062, 984), -pi / 2, 1.0); floortext('주차장', D(1900, 984), -pi / 2, 1.0)
for s in np.arange(70, LE - 30, 11.0):                   # 주황 시선 유도봉(상가 쪽)
    p = side(0, LE, -(LW - .1)).interpolate(s)
    if PASS.buffer(3).distance(p) > 0 and abs(P_(p.x, p.y)[0] - 1248) > 30: q = (p.x, p.y); y = g_(*q); cyl('paint', q, y, y + .05, .13, .13, 8, '#33302e'); cyl('paint', q, y, y + .75, .045, .045, 8, '#ea5a2a'); [cyl('paint', q, y + v, y + v + .08, .052, .052, 8, '#f6f6f4', False) for v in (.34, .52)]
# ── 데크: 기둥·보·가운데층·윗바닥·난간 ──
DY = lambda x, z: h1(DH, (x, z)) / S
def pcol(p, ang, a, b, y0, y1, bands=None):              # 분홍 화강석 기둥: 밝은 띠와 모따기 줄
    post('pg', p, ang, a, b, y0, y1); bands = bands if bands is not None else [v for v in np.arange(y0 + 1.35, y1 - .5, 1.5)][:3]
    for v in bands: post('pl', p, ang, a + .03, b + .03, v, v + .36)
SLAB = RECESS.union(lowpart(S0R, S1R, FACE).difference(lowpart(S0R, S1R, LW)).intersection(SOUTH)).buffer(.05).buffer(-.05).difference(R_U.buf(.3)); flat('gran', SLAB, lambda x, z: DH(x, z) / S, cell=8); flat('conc', SLAB, lambda x, z: DH(x, z) / S - .75, down=True, cell=12)
XR = lambda p: P_(*p)[0]
GX_ = [(px - hw, px + hw) for px, hw in GATE_S]; ingate = lambda p, m=0: any(a - m < XR(p) < b + m for a, b in GX_)
_hi = [s for s in np.arange(S0R, S1R, 2) if DY(*side(0, LE, LW + .9).interpolate(s).coords[0]) > YM + 2.6]; M0, M1 = _hi[0], _hi[-1]      # 가운데층이 있는 구간
MEZ = SLAB.intersection(lowpart(M0, M1, 40)); flat('conc', MEZ, YM, cell=12); flat('conc', MEZ, YM - .35, down=True, cell=12)
def edgeline(a, b, off): P = pts(side(a, b, off), 4.0); return P if XR(P[0]) > XR(P[-1]) else P[::-1]      # 아랫길(북쪽)에서 보아 왼 → 오른
FP = edgeline(S0R, S1R, LW + .05); s = 0
for a, b in zip(FP, FP[1:]):                             # 윗바닥 앞면: 거친 줄무늬 콘크리트 판 + 분홍 두겁 + 은색 줄난간
    w = Wall(a, b); ya, yb_ = DY(*a), DY(*b); g0 = ingate(w.raw(w.L / 2)); t = TX['rib'][1]
    def bq(m, h0, h1_, o=0): t = TX[m][1]; quad(m, w.P(0, o, ya + h0), w.P(w.L, o, yb_ + h0), w.P(w.L, o, yb_ + h1_), w.P(0, o, ya + h1_), ((s / t[0], (h1_ - h0) / t[1]), ((s + w.L) / t[0], (h1_ - h0) / t[1]), ((s + w.L) / t[0], 0), (s / t[0], 0)))
    bq('pgd', -1.0, -.62); bq('rib', -.62, -.1 if g0 else .45)
    if not g0: beam('pls', w.P(0, -.14, ya + .62), w.P(w.L, -.14, yb_ + .62), .42, .2); quad('conc', w.P(w.L, -.3, yb_ - .05), w.P(0, -.3, ya - .05), w.P(0, -.3, ya + .5), w.P(w.L, -.3, yb_ + .5), ((0, .1), (.5, .1), (.5, 0), (0, 0))); rail([w.raw(0, -.14), w.raw(w.L, -.14)], lambda x, z: DY(x, z) + .62, 1.0, 6, 1.8)
    s += w.L
FM = edgeline(M0, M1, LW + .05); s = 0; _acs = []
for a, b in zip(FM, FM[1:]):                             # 가운데층 앞면: 분홍 보 + 흰 거친 블록 + 줄난간, 뒤에 실외기
    w = Wall(a, b); w.box('pg', 0, w.L, -.45, 0, YM - .85, YM + .05, None, 'ftbk'); w.face('blk', 0, w.L, YM + .05, YM + .55, .03, s, None, None, YM + .05); w.box('pls', 0, w.L, -.3, .09, YM + .55, YM + .7, None, 'ftbk'); rail([w.raw(0, -.1), w.raw(w.L, -.1)], lambda x, z: YM + .7, 1.0, 6, 1.9); int(s / 3.2) != int((s + w.L) / 3.2) and _acs.append(w); s += w.L
def acunit(w, c, y, o0=-1.0, h=.95, wd=1.0): w.box('paint', c - wd / 2, c + wd / 2, o0, o0 + .42, y + .08, y + .08 + h, '#dcdcd6', 'krltb'); uvq(w, 'fan', c - wd / 2, c + wd / 2, y + .08, y + .08 + h, o0 + .42, (0, 0, 1, 1)); [w.box('paint', c + v - .04, c + v + .04, o0 + .05, o0 + .37, y, y + .08, '#55575a', 'frl') for v in (-.35, .35)]
for i, w in enumerate(_acs): i % 3 == 2 or [acunit(w, w.L / 2, YM + v) for v in ((0, 1.05) if i % 2 else (0,))]
COLS = []
CS = np.arange(S0R + 3, S1R, 15.5)
for s in CS:
    for o in (LW + .9, FACE + RDP - 2.2):
        q = side(0, LE, o); p = q.interpolate(s / LE, normalized=True); c = (p.x, p.y)
        if not SLAB.buffer(.5).contains(p): continue
        w = Wall(*[(v.x, v.y) for v in (LOW.interpolate(max(0, s - 1)), LOW.interpolate(s + 1))]); a_ = atan2(w.u[1], w.u[0]); y0 = HY(LH, c) - .2; pcol(c, a_, 1.05, 1.05, y0, DY(*c) - .72, [v for v in (YB + .9, YB + 2.0, YB + 3.1, YB + 6.3, YB + 7.6) if v < DY(*c) - 1.3]); COLS.append(c)
def bayrails(): pass
for a, b in ((34, S0R - 1), (S1R + 1, LE - 34)):         # 데크 밑이 막힌 구간의 옹벽 위 분홍 두겁과 은색 난간
    L = side(a, b, FACE + .4); P = [p for p in pts(L, 4)]
    for p, q in zip(P, P[1:]):
        if DY(*p) - HY(LH, p) > .7: beam('pls', V3(p, DY(*p) + .2), V3(q, DY(*q) + .2), .5, .25); rail([p, q], lambda x, z: DY(x, z) + .2, 1.1, 6, 1.8)
# ── 아랫길 위를 건너는 보 ── 두 단(사진에서 잰 높이 4.05~4.9, 9~10)
def podhit(p, n):                                        # p에서 n 쪽으로 상가 벽까지의 거리(raw)
    l = LineString([p, np.array(p) + np.array(n) * 30]); q = l.intersection(POD.buffer(-.2)); return None if q.is_empty else Point(p).distance(q)
def bbeam(a, b, y, w=.85, h=.95): beam('pg', V3(a, y), V3(b, y), w, h); beam('pl', V3(a, y - h * .42), V3(b, y - h * .42), w + .03, h * .2)
for s in CS:
    p = side(0, LE, LW + .9).interpolate(s / LE, normalized=True); t = LOW.interpolate(s + 1), LOW.interpolate(s - 1); u = np.array((t[0].x - t[1].x, t[0].y - t[1].y)); u /= np.hypot(*u); n = np.array((u[1], -u[0])); n = n if NORTH.contains(Point(np.array((p.x, p.y)) + n * 8)) else -n; d = podhit((p.x, p.y), n)
    if d is None: continue
    e = np.array((p.x, p.y)) + n * (d + .5); y = DY(p.x, p.y); M0 <= s <= M1 and bbeam((p.x, p.y), e, YM, .8, .85); ingate((p.x, p.y), 8) or bbeam((p.x, p.y), e, y - .05, .85, 1.0)
# ── 요금소·차단기·안내판 ──
def gatebox(c, a, col='#e9a423'): w = cw(c, a, .42); w.box('paint', 0, .42, -.18, .18, YB, YB + 1.15, col); w.box('paint', .06, .36, .18, .2, YB + .7, YB + 1.0, '#26282a', 'f')
def bar(c, d, L=5.4, y=.95):
    for i in range(9): a, b = [np.array(c) + np.array(d) * S * L * v / 9 for v in (i, i + 1)]; beam('paint', V3(a, YB + y), V3(b, YB + y), .07, .09, '#f4f4f2' if i % 2 else '#e1402f')
q = D(1640, 1008); w = cw(q, 0, 3.2); w.box('conc', -.4, 3.6, -1.3, 1.3, YB, YB + .16); w.box('paint', 0, 3.2, -1, 1, YB + .16, YB + 2.75, '#1f1c1b'); w.box('paint', -.15, 3.35, -1.15, 1.15, YB + 2.75, YB + 2.95, '#2a2625')
for v in (w, Wall(w.raw(3.2, -2 + 1), w.raw(0, -2 + 1)) if False else Wall(w.raw(3.2, 0), w.raw(0, 0))): R_ = Run([v]); glass(R_, 'gd', .25, 2.95, YB + 1.1, YB + 2.1, 3, (), .02, 1.0, '#8a8d8f', .05); sign('booth', v, 1.6, YB + 2.2, 1.03, None, None, .02)
for px in (1606, 1686): gatebox(D(px, 1000), -pi / 2); bar(D(px, 1000), (0, -1), 5.2)
PART[0] = '주차장'
def panelon(px, ks, H=4.0, row=0):                       # 동쪽(난계로)에서 들어오며 보이는 기둥 앞 안내판(기둥에서 가장 가까운 것)
    c = min(COLS, key=lambda c: abs(XR(c) - px) + (c[1] - D(0, 1000)[1]) * .5 * (1 - row)); w = cw(c, -pi / 2, 1.5); y = YB + H
    for k in ks: y -= SG[k]['h'] + .05; sign(k, w, .75, y, .62, None, None, .08)
panelon(1790, ('p2m', 'pmall', 'p4'), 4.0); panelon(1700, ('em_b2', 'parkb'), 4.3); panelon(1620, ('turn',), 3.4); panelon(1560, ('warn',), 3.6); panelon(1480, ('deliv',), 3.5)
PART[0] = '주차장'; w = Wall(D(1745, 1014), D(1745, 1003)); w.box('paint', -1.6, w.L + 1.6, -.1, 0, YB + 3.05, YB + 3.8, '#4d2b38'); sign('pin', w, w.L / 2, YB + 3.12, .03, 4.8, .6, .01); [beam('haz', w.P(s, -.05, YB + 3.0), w.P(s + 1, -.05, YB + 3.0), .08, .16) for s in np.arange(-1.6, w.L + .8, 1)]
for i, px in enumerate((1500, 1410, 1180, 940)):          # 대피소·강제철거 안내문
    c = min(COLS, key=lambda c: abs(XR(c) - px)); w = cw(c, pi, 1.0); sign(('tow', 'shelter', 'tow', 'shelter')[i], w, .5, YB + 1.8, .56, None, None, .02)
# ── 윗길 둘레: 방음벽·난간·울타리 ──
def along(r_, a, b, off):                                # 길 r_의 마디 a~b(px) 구간을 off만큼 옮긴 선(+ = 남쪽)
    s0, s1 = [r_.line.project(Point(D(*q))) for q in (a, b)]; L = substring(r_.line, s0, s1); A, B = [L.parallel_offset(abs(off), e) for e in ('left', 'right')]; return (A if (A.interpolate(.5, normalized=True).y > L.interpolate(.5, normalized=True).y) == (off > 0) else B)
STY = lambda x, z: gh(x, z) / S
def onstrip(L): return [p for p in pts(L, 4) if any(g.buffer(-.25).contains(Point(p)) for g in BLOCKS[1:])]
def runs(P, gap=7):
    o = [[]]
    for p in P:
        if o[-1] and dist(o[-1][-1], p) > gap: o.append([])
        o[-1].append(p)
    return [r_ for r_ in o if len(r_) > 1]
up = lambda p, v: (p[0], p[1] + v, p[2])
_big = max(BLOCKS[1:], key=lambda g: g.area)
for R_ in runs(onstrip(along(R_U, (745, 1044), (1480, 1140), 7.1))):      # 방음벽: 붉은 돌 밑단, 진회색 H형강 기둥, 가로살 셋, 투명판
    for i, (p, q) in enumerate(zip(R_, R_[1:])):
        A, B = V3(p, STY(*p)), V3(q, STY(*q)); beam('pg', up(A, .7), up(B, .7), .38, .95); beam('pls', up(A, .78), up(B, .78), .46, .1); uv = ((0, 1), (1, 1), (1, 0), (0, 0)); quad('clr', up(A, .8), up(B, .8), up(B, 3.5), up(A, 3.5), uv); quad('clr', up(B, .8), up(A, .8), up(A, 3.5), up(B, 3.5), uv); [beam('paint', up(A, v), up(B, v), .06, .08, '#4a4e52') for v in (.9, 1.75, 2.65, 3.55)]
        if i % 2 == 0: a_ = atan2(q[1] - p[1], q[0] - p[0]); post('paint', p, a_, .16, .05, STY(*p) + .7, STY(*p) + 3.7, '#44484c'); [post('paint', tuple(np.array(p) + np.array((sin(a_), -cos(a_))) * v * S), a_, .2, .03, STY(*p) + .7, STY(*p) + 3.7, '#44484c') for v in (-.07, .07)]
    hedge([tuple(np.array(p) + (0, 1.9)) for p in R_ if _big.buffer(-1.3).contains(Point(np.array(p) + (0, 1.9)))], 1.0, 1.15, STY)
for R_ in runs(onstrip(along(R_21, (330, 1196), (1428, 1318), -5.3))):      # 21길 쪽: 분홍 두겁 담 위 주철 덩굴 울타리
    for p, q in zip(R_, R_[1:]): beam('strg', V3(p, STY(*p) + .7), V3(q, STY(*q) + .7), .32, 1.1); beam('pls', V3(p, STY(*p) + .82), V3(q, STY(*q) + .82), .46, .13)
    fence(R_, 'iron', 1.75, lambda x, z: STY(x, z) + .82); [cyl('paint', p, STY(*p) + .8, STY(*p) + 2.65, .06, .06, 6, '#1f2022') or cyl('paint', p, STY(*p) + 2.65, STY(*p) + 2.85, .1, .01, 6, '#c9a64a') for p in R_[::2]]
L = along(R_U, (310, 1116), (2100, 1066), -6.3); _P = [p for p in pts(L, 4) if MAIN.buffer(-.2).contains(Point(p))]      # 윗길 북쪽: 붉은 경계석 + 은색 줄난간(문루 앞은 튼다)
for R_ in runs(_P, 5):
    for p, q in zip(R_, R_[1:]):
        m_ = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if ingate(m_, 3): continue
        beam('red', V3(p, STY(*p) + .32), V3(q, STY(*q) + .32), .34, .45); rail([p, q], lambda x, z: STY(x, z) + .32, .95, 5, 2.0)
PART[0] = '아파트'                                       # 난계로 쪽 LOTTE CASTLE 담, 안내석, 표지
w = Wall(D(2098, 1103), D(1985, 1106)); w = w if w.n[1] > 0 else Wall(w.q, w.p); lo = STY(*w.raw(w.L * .8, .6)); w.box('ro', 0, w.L, -.5, 0, lo - 1.5, lo + .5); w.box('pg', 0, w.L, -.48, -.02, lo + .5, lo + 3.6); w.box('pls', -.08, w.L + .08, -.56, .08, lo + 3.6, lo + 3.85); w.box('pl', 0, w.L, -.49, .0, lo + 2.9, lo + 3.1, None, 'f')
_c = w.L / 2; text3(w, 'LOTTE', 'CZ', _c - 2.9, lo + 1.35, 1.25, .1, '#4a2f22', '#33201a'); text3(w, 'CASTLE', 'CZ', _c + 3.2, lo + 1.35, 1.25, .1, '#4a2f22', '#33201a'); sign('m_shield', w, _c, lo + 1.1, .12)
for sg_ in (-1, 1): P = [(sg_ * (5.9 + 1.5 * t), .18 * sin(t * 7)) for t in np.linspace(0, 1, 14)]; [beam('paint', w.P(_c + a[0], .06, lo + 1.85 + a[1]), w.P(_c + b[0], .06, lo + 1.85 + b[1]), .05, .07, '#c2a24e') for a, b in zip(P, P[1:])]
hb = lambda y: [D(x, y) for x in np.linspace(2016, 2096, 10)]; hedge(hb(1026), 1.5, .9, STY); hedge(hb(1038), 1.5, .9, STY)
w = Wall(D(2104, 1046), D(2104, 1018)); y = STY(*D(2103, 1030)); y += .75; w.box('pg', 0, w.L, -.4, 0, y - 2.2, y + .8); w.box('pls', -.05, w.L + .05, -.45, .06, y + .8, y + .95); sign('guide', w, w.L / 2, y - .62, .06)
c = D(2112, 1098); y = STY(*c); w = cw(c, -pi / 2, .95); w.box('paint', 0, .95, -.2, .2, y, y + 3.7, '#242325'); sign('apt', w, .475, y + .28, .22, None, None, .01); sign('m_eagle', w, .475, y + 3.05, .24, .7, .5)
c = D(2122, 1004); y = STY(*c); w = cw(c, -pi / 2, .95); w.box('paint', 0, .95, -.12, .12, y, y + 2.7, '#e9ebec'); sign('psign', w, .475, y + .22, .14, None, None, .01)
c = D(2126, 946); y = STY(*c); w = cw(c, -pi / 2, 1.0); w.box('paint', 0, 1.0, -.15, .15, y, y + 2.25, '#1b1b1c'); sign('stonesign', w, .5, y + .18, .17, None, None, .01)
for px, py in ((2112, 950), (2112, 935), (2112, 920), (2112, 900)): c = D(px, py); y = g_(*c); cyl('paint', c, y, y + .8, .09, .09, 10, '#1f2022'); cyl('paint', c, y + .6, y + .7, .095, .095, 10, '#f2c52e', False)
# ── 103동 남쪽 환기동: 올리브빛 금속판 + 회색 가로살 그릴, 밑은 나무 사선격자 ──
for poly, h in ((G_((1122, 1108), (1182, 1104), (1254, 1121), (1250, 1140), (1228, 1138), (1134, 1116)), 3.0), (G_((1262, 1120), (1332, 1112), (1432, 1104), (1434, 1130), (1396, 1164), (1300, 1168), (1262, 1152)), 3.6)):
    y = DK / S + .4
    for w in walls(poly):
        R_ = Run([w]); y1, y2 = y + h * .42, y + h; w.face('lat', 0, w.L, y, y1, 0, 0, None, None, y); w.box('paint', 0, w.L, -.02, .1, y1 - .08, y1 + .08, '#8f9a92', 'ftb')
        for i, (a, b) in enumerate(spans(0, w.L, 2.2)):
            if i % 3 == 1: louver(R_, a + .1, b - .1, y1 + .2, y2 - .2, .02, .15, .1)
            w.face('paint', a, b, y1, y2, 0, 0, '#aba347'); w.box('paint', a - .03, a + .03, 0, .05, y1, y2, '#8b8438', 'frl')
        w.box('paint', -.05, w.L + .05, -.2, .16, y2, y2 + .16, '#8f9a92', 'ftb')
    flat('paint', poly, y + h + .1, '#7d8c84', cell=8); q_ = poly.minimum_rotated_rectangle; E_ = list(q_.exterior.coords); a, b, c_ = [np.array(v) for v in E_[:3]]
    for t in np.linspace(.03, .97, int(dist(a, b) / 2.2) if dist(a, b) > dist(b, c_) else int(dist(b, c_) / 2.2)):
        p0, p1 = (a + (b - a) * t, a + (b - a) * t + (c_ - b)) if dist(a, b) > dist(b, c_) else (b + (c_ - b) * t, b + (c_ - b) * t + (a - b)); l = LineString([p0, p1]).intersection(poly); l.is_empty or l.geom_type != 'LineString' or beam('paint', V3(l.coords[0], y + h + .35), V3(l.coords[-1], y + h + .35), .22, .24, '#dfe6dd')
# ── 북쪽 광장: 조형물·환기탑·나무 ──
c0 = D(1118, 462); yc = g_(*c0); cyl('gran', c0, yc - .1, yc + .18, 3.3, None, 36); cyl('gran', c0, yc + .18, yc + .42, 2.4, None, 36)
for i in range(3):                                       # 안은 노랑, 밖은 은색인 세로 껍질 셋이 위에서 안으로 굽어 만난다
    a = 2 * pi * i / 3 + .5; q0 = np.array((X(c0[0]), yc + .42, Z(c0[1]))); rd = np.array((cos(a), 0, sin(a))); v = np.array((-sin(a), 0, cos(a))); K_ = [(r, h, wd) for r, h, wd in zip(1.15 + .3 * np.sin(np.linspace(0, pi, 13)) - .95 * np.linspace(0, 1, 13) ** 3, np.linspace(0, 4.8, 13), .16 + .5 * np.sin(np.linspace(.22, pi * .97, 13)) ** .8)]
    rows = [[q0 + rd * (r - .5 * wd * abs(t) ** 1.7) + v * wd * t + np.array((0, h, 0)) for t in np.linspace(-1, 1, 7)] for r, h, wd in K_]
    for A, B in zip(rows, rows[1:]):
        for j in range(6): p = [tuple(q) for q in (A[j], A[j + 1], B[j + 1], B[j])]; quad('paint', p[1], p[0], p[3], p[2], None, '#e9a51d'); o = rd * .07; p = [tuple(np.array(q) + o) for q in p]; quad('paint', p[0], p[1], p[2], p[3], None, '#c3c7c9')
        for j, s_ in ((0, 1), (6, -1)): a_, b_ = A[j], B[j]; e = [tuple(a_), tuple(a_ + rd * .07), tuple(b_ + rd * .07), tuple(b_)]; quad('paint', *(e if s_ > 0 else [e[1], e[0], e[3], e[2]]), None, '#d9dcde')
for i, a in enumerate((.2, 1.9, 4.2)):                    # 은빛 꽃봉오리 새
    c = (c0[0] + 4.1 * cos(a), c0[1] + 4.1 * sin(a)); y = yc + .18; cyl('paint', c, y, y + .5, .24, .5, 12, '#b9bcc0', False); cyl('paint', c, y + .5, y + 1.05, .5, .16, 12, '#c9ccd0', False); [beam('paint', (X(c[0]) + .1 * cos(t), y + .95, Z(c[1]) + .1 * sin(t)), (X(c[0]) + .42 * cos(t), y + 1.55, Z(c[1]) + .42 * sin(t)), .13, .05, '#d5d8db') for t in (a, a + 2.1, a + 4.2)]
def vent(px, py, kind=0):                                # 환기탑: 분홍돌 받침 위 주황 테 잎사귀 모양 루버 / 구름 아치 넷
    c = D(px, py); y = g_(*c); L_ = 9.0 if kind else 11.0; w = cw(c, 0, L_); w.box('pg', 0, L_, -1.2, 1.2, y - .3, y + 1.9); w.box('pls', -.08, L_ + .08, -1.28, 1.28, y + 1.9, y + 2.1); R_ = [w, Wall(w.raw(L_, 0), w.raw(0, 0))]
    if kind: sh = [(1.1, 1.25, 1.9), (3.3, 1.45, 2.8), (5.6, 1.45, 2.4), (7.8, 1.2, 1.7)]
    else: sh = [(2.0, 1.5, 3.0), (5.2, 2.0, 4.9), (8.2, 1.4, 2.6)]
    for cx, r_, hh in sh:
        pr_ = lambda t: (cx - r_ * cos(t) * (1 if kind else .72 + .28 * sin(t)), y + 2.1 + hh * sin(t) ** (.8 if kind else .9)); T_ = np.linspace(0, pi, 15)
        for v in (w, Wall(w.q, w.p)):
            f_ = (lambda s: s) if v is w else (lambda s: L_ - s); n_ = int(hh / .16); [(lambda q: q and v.box('paint', min(f_(q[0]), f_(q[1])), max(f_(q[0]), f_(q[1])), .2, .34, y + 2.1 + i * .16, y + 2.1 + i * .16 + .06, '#a9adae', 'ftb'))((lambda y_: (lambda X_: (min(X_), max(X_)) if len(X_) > 1 else None)([pr_(t)[0] for t in np.linspace(0, pi, 41) if pr_(t)[1] >= y_ - .09]))(y + 2.1 + i * .16)) for i in range(n_)]
            for a, b in zip(T_, T_[1:]): (s0, y0), (s1, y1) = pr_(a), pr_(b); tri('paint', *([v.P(f_(cx), .18, y + 2.1)] + ([v.P(f_(s1), .18, y1), v.P(f_(s0), .18, y0)] if v is w else [v.P(f_(s0), .18, y0), v.P(f_(s1), .18, y1)])), None, '#54585a')
        for a, b in zip(T_, T_[1:]): (s0, y0), (s1, y1) = pr_(a), pr_(b); beam('paint', w.P(s0, 0, y0 + .1), w.P(s1, 0, y1 + .1), .9, .2, '#d9743a')
vent(1300, 446); vent(1500, 438, 1); vent(1800, 486, 1)
PART[0] = '북쪽 정문'; sign('hydrant', cw(D(1300, 446), pi, 11), 5.5, g_(*D(1300, 446)) + 1.1, 1.23); c = D(1262, 452); cyl('paint', c, g_(*c), g_(*c) + .75, .14, .14, 10, '#c9302c')
def bench(px, py, a=0, L_=3): c = D(px, py); y = g_(*c); post('grand', c, a, L_, .55, y - .1, y + .45)
for a in ((1180, 500), (1230, 498), (1400, 492), (1480, 492), (980, 535), (900, 565)): bench(*a)
for i, g in enumerate(BEDS):
    a = g.minimum_rotated_rectangle; E_ = list(a.exterior.coords); L = max(((E_[0], E_[1]), (E_[1], E_[2])), key=lambda e: dist(*e)); m = np.array(a.centroid.coords[0]); u = (np.array(L[1]) - L[0]); n = max(1, int(np.hypot(*u) // 20))
    for k in range(n): p = tuple(m + u * ((k + .5) / n - .5) * .86); g.contains(Point(p)) and tree(p, g_(*p), _r.uniform(7, 8.5), 'p' if i % 3 != 2 else 'm')
    for k in range(3 * n): p = tuple(m + u * ((k + .5) / 3 / n - .5) * .92 + (0, _r.uniform(-1, 1))); g.buffer(-1.2).contains(Point(p)) and blob(X(p[0]), g_(*p) - .15, Z(p[1]), _r.uniform(.6, .95), _r.uniform(.8, 1.15), ['#5f8a42', '#7c9a3f', '#4f7a3a'][k % 3])
for py in (665, 720, 775, 830): p = D(2136, py); tree(p, g_(*p), 5.5, 'p')
hedge([D(2136, y) for y in np.linspace(648, 824, 14)], 1.6, .9, lambda x, z: g_(x, z))
for k, (x_, y_) in enumerate(((1630, 430), (1660, 448), (1612, 452))): tree(D(x_, y_), g_(*D(x_, y_)), 7 - k * .8, 'p')
for px, py, kd in ((1395, 1092, 'r'), (1452, 1100, 'r'), (1380, 1190, 'o'), (1330, 1195, 'r'), (360, 1040, 'o'), (430, 1050, 'o'), (500, 1085, 'p')): p = D(px, py); tree(p, g_(*p), 6.5, kd)
for g in BLOCKS[1:]:
    if g.centroid.y > D(0, 1000)[1]:
        for z in geoms(g.buffer(-1.9), 6):
            b = z.bounds
            for i, x_ in enumerate(np.arange(b[0] + 3, b[2], 14.5)): l = LineString([(x_, b[1]), (x_, b[3])]).intersection(z); l.is_empty or l.geom_type != 'LineString' or (lambda p: tree(p, g_(*p), _r.uniform(5, 6.5), 'pr'[g is not _big and i % 2]))(tuple(l.interpolate(.5, normalized=True).coords[0]))
for px in (1582, 1598, 1614, 1656, 1672, 1688): p = D(px, 967); cyl('paint', p, YB + .3, YB + .8, .34, .52, 14, '#4a4746'); blob(X(p[0]), YB + .7, Z(p[1]), .5, 1.0, '#4f7a3a')      # 통로 앞 둥근 화분
for px, py in ((1085, 500), (1150, 492), (1000, 520), (1240, 505), (700, 628), (660, 648), (1560, 510), (1700, 535), (1900, 592), (2110, 600)): p = D(px, py); y = g_(*p); post('red' if px % 20 else 'gran', p, 0, .9, .9, y, y + .55); blob(X(p[0]), y + .45, Z(p[1]), .55, 1.3, '#4f7a3a')
def lamp(p, h=7.5, col='#8f9599'):                         # 회색 기둥, 길 쪽으로 굽은 팔
    y = g_(*p); cyl('paint', p, y, y + .5, .16, .14, 10, col); cyl('paint', p, y + .5, y + h, .09, .06, 10, col, False); q = (p[0], p[1] - 2.6); A = V3(p, y + h); [beam('paint', tuple(np.array(A) + (0, .5 * sin(t), -1.7 * t / 1.5)), tuple(np.array(A) + (0, .5 * sin(t + .3), -1.7 * (t + .3) / 1.5)), .07, .08, col) for t in np.arange(0, 1.5, .3)]; post('paint', q, 0, .3, .8, y + h + .42, y + h + .55, '#3a3e42')
for q in ((640, 585), (880, 505), (1240, 470), (1420, 455), (1760, 490), (1930, 545)): lamp(D(*q))
def conelamp(p, y=None): y = g_(*p) if y is None else y; cyl('paint', p, y, y + 4.6, .08, .06, 8, '#9da3a7', False); cyl('paint', p, y + 4.55, y + 4.95, .14, .6, 16, '#e9e7df', True, True)
for q in ((2120, 620), (2120, 760), (2120, 900), (560, 1078), (440, 1120)): conelamp(D(*q))
done('land', 'VeneziaLand')
exec(open(os.path.join(HERE, 'mall.py'), encoding='utf8').read()); done('mall', 'VeneziaMall', R1(D(1118, 640)))
exec(open(os.path.join(HERE, 'towers.py'), encoding='utf8').read())
SLOT = {}; M = {}
for k, L in SQ.items():
    n, x, y, w, h = CELL[k]; u0, v0, u1, v1 = x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024
    for a, b, c, bw, bh, nx, nz in L: tx, tz = nz * bw / 2, -nx * bw / 2; quad(f'shopsign{n}', (a - tx, b, c - tz), (a + tx, b, c + tz), (a + tx, b + bh, c + tz), (a - tx, b + bh, c - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    q = L[0]; SLOT[k] = dict(name=' '.join(SG[k]['name'].split()), shop=SG[k]['grp'], cell=list(CELL[k]), w=q[3], h=q[4], at=[[round(v, 2) for v in (a, b + bh / 2, c, nx, nz)] for a, b, c, bw, bh, nx, nz in L])
save(f'{OUT_}/signs.glb', 'VeneziaSigns', G, {f'shopsign{i}': (p, 2) for i, p in enumerate(PAGES)}); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(SG) - set(SQ))
