# 땅·옹벽·계단·공원 시설·조경 GLB — python3 build.py 출력폴더   (건물은 fit.mjs가 기존 GLB를 늘여 만든다)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex, ground as GR; globals().update({k: v for k, v in vars(GR).items() if k.startswith('_') and not k.startswith('__')})
TX.update(btex.textures()); MASK.update(('urail', 'krail', 'wfence')); OUTD = sys.argv[1]; R0.seed(11)
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
# ── 바닥과 벽 ──
_rockS = R_G.buf(7.5).union(NKL.buffer(22.5 + 6)).intersection(PG((62, 250), (140, 230), (140, 400), (0, 330), (0, 285), (30, 285)))
def wm(p, n):                                           # 벽 무늬
    if n in ('stair', 'planter', 'wall', 'deck'): return 'gran'
    if n in ('garage', 'yardU') and p[0] > -9: return 'wallc'
    return 'nstone' if p[0] < -126 or n == 'rock' else 'wallc'
def ground():
    FLAT = ('yardU', 'yardY', 'ramp', 'bld', 'garage', 'sand', 'play', 'lawn', 'deck', 'stair', 'planter', 'tunnel', 'deck117')
    for n, g, f, m in REG:
        if n in ('deck117', 'bld'): continue             # 건물·데크 밑은 GLB가 덮는다
        t = TX[m][1]
        for q_ in ([g] if n in FLAT else cells(g, 4)):
            V, T = earcut(q_); h = f(V[:, 0], V[:, 1])
            for a, b, c in T:
                if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
                Q = [(X(V[i][0]), Y(h[i]), Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
        for ring in [g.exterior, *g.interiors]:
            C = list(ring.coords); P = []
            for a, b in zip(C, C[1:]): k = max(1, ceil(dist(a, b) / 3)); P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
            P = np.array(P + [C[-1]]); A, B = P[:-1], P[1:]; L = np.hypot(*(B - A).T); ok = L > .03; A, B, L = A[ok], B[ok], L[ok]; N = np.c_[(B - A)[:, 1], -(B - A)[:, 0]] / L[:, None]; md = (A + B) / 2
            N = np.where(shapely.intersects_xy(g.buffer(.01), *(md + N * .08).T)[:, None], -N, N); a2 = A + N * .16 + (md - A) * .05; b2 = B + N * .16 + (md - B) * .05; out = ~shapely.contains_xy(SITE, *(md + N * .3).T); ph = shapely.contains_xy(PH.buffer(.6), *(md + N * .5).T)
            ha, hb = f(*A.T), f(*B.T); oa, ob = gha(*a2.T), gha(*b2.T); oa = np.where(out, outer(*a2.T) + .45, oa); ob = np.where(out, outer(*b2.T) + .45, ob); run = 0
            for i in range(len(A)):
                run += L[i] / S
                if ph[i]: continue                       # 파크힐스 옹벽은 파크힐스 GLB에 있다
                p, r, n_ = A[i], B[i], N[i]; d = max(ha[i] - oa[i], hb[i] - ob[i])
                if out[i] and max(oa[i] - ha[i], ob[i] - hb[i]) > .1: p_, r_, l0, l1, u0, u1, fl = p, r, ha[i] - .3, hb[i] - .3, max(oa[i], ha[i]) + .02, max(ob[i], hb[i]) + .02, -1; d = max(oa[i] - ha[i], ob[i] - hb[i])
                elif d >= .05: p_, r_, l0, l1, u0, u1, fl = p, r, min(oa[i], ha[i]) - (1.2 if out[i] else .3), min(ob[i], hb[i]) - (1.2 if out[i] else .3), ha[i], hb[i], 1
                else: continue
                sw = (n_[0] * (r_[1] - p_[1]) - n_[1] * (r_[0] - p_[0]) > 0) == (fl > 0); q = [(r_, l1, u1), (p_, l0, u0)] if sw else [(p_, l0, u0), (r_, l1, u1)]; mt = 'curb' if d < .7 and n not in ('stair', 'planter') else wm(p, n); t = TX[mt][1]; (a, al, au), (b, bl, bu) = q; s0, s1 = run / t[0], (run + L[i] / S) / t[0]
                quad(mt, V3(a, Y(al)), V3(b, Y(bl)), V3(b, Y(bu)), V3(a, Y(au)), ((s0, -Y(al) / t[1]), (s1, -Y(bl) / t[1]), (s1, -Y(bu) / t[1]), (s0, -Y(au) / t[1])))
ground()
def along(line, st): n = max(1, round(line.length / st)); return [(lambda p: (p.x, p.y))(line.interpolate(i / n, normalized=True)) for i in range(n + 1)]
def fence(P, m, h, col=None, H=None, post=.08):
    H = ys(P) if H is None else H; u = 0; t = TX[m][1]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        w = dist(a, b) / S; ya, yb = Y(H[i]), Y(H[i + 1]); quad(m, V3(a, ya), V3(b, yb), V3(b, yb + h), V3(a, ya + h), ((u / t[0], 1), ((u + w) / t[0], 1), ((u + w) / t[0], 0), (u / t[0], 0))); u += w
        if col: bar('paint', V3(a, ya), V3(a, ya + h + .08), post, col)
def poly(m, P, y, up=True, col=None):
    t = TX[m][1] if m in TX else (1, 1)
    for g in geoms(P, .1):
        V, T_ = earcut(g)
        for a, b, c in T_:
            if ((V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0) == up: b, c = c, b
            tri(m, *[V3(V[i], y) for i in (a, b, c)], [(X(V[i][0]) / t[0], Z(V[i][1]) / t[1]) for i in (a, b, c)], col)
def wallq(m, a, b, y0, y1, col=None, uv=None):           # a→b 벽 양면(raw 좌표, 모델 높이)
    t = TX[m][1] if m in TX else (1, 1); w = dist(a, b) / S; u = uv or ((0, -y0 / t[1]), (w / t[0], -y0 / t[1]), (w / t[0], -y1 / t[1]), (0, -y1 / t[1])); quad(m, V3(a, y0), V3(b, y0), V3(b, y1), V3(a, y1), u, col); quad(m, V3(b, y0), V3(a, y0), V3(a, y1), V3(b, y1), (u[1], u[0], u[3], u[2]), col)
# ── 학교: 주차장 위 덮개, 본관 지하층 벽(정문 마당 쪽), 난간 ──
poly('paver', GAR.intersection(UP).buffer(.05), Y(YF) + .005)
_wA, _wB, _wC = _nw[0], _lk[2], _sw[0]; bw = [np.array(_sw[0]), np.array(_lk[2]) , np.array(_lk[0]), np.array(_nw[0])]
for a, b in zip(bw, bw[1:]):
    wallq('brownb', a, b, Y(YW) - .3, Y(YF) + .05)      # 본관 서쪽 밑단
_ed = LineString([(-83, 211.5), sc((-92, 243))[0], tuple(_wl[0] + _wn2 * .5)]); fence(along(_ed, 4), 'krail', 1.2, '#3c3d40', [YF] * len(along(_ed, 4)))
_nl = LineString([(-123, 125.4), (-62, 128.4)])
for a, b in (((-61, 130), tuple(np.array(_nw[0]) + (0, -1))),): wallq('wallc', a, b, Y(YW) - .3, Y(YF)); fence([a, b], 'krail', 1.2, None, [YF, YF])
# ── 공원: 놀이대, 정자 격자지붕, 나무 데크, 앉음벽 ──
_t = PK(-203, 166); slide(*_t, .1, '#e08a2f', '#7a5a3c', '#e9c23a'); swing(*PK(-203, 179), .1)
_c = PK(-159, 187); f_ = Fr(*_c); y_ = Y(YR)
for a in (-5.4, -1.8, 1.8, 5.4):
    for b in (-3.8, 3.8): p = f_(a, b, 0); cyl('paint', p[0], p[2], y_, y_ + 3, .13, n=6, col='#8b9093', cap=False)
for b in (-3.8, 3.8): box3('paint', f_, -5.8, 5.8, b - .12, b + .12, y_ + 2.95, y_ + 3.2, '#a3a8ab', 'nsewtb')
for i in range(20): a = -5.7 + i * .6; box3('paint', f_, a - .08, a + .08, -4.3, 4.3, y_ + 3.2, y_ + 3.36, '#c3c7c9', 'nsewtb')
for a in (-3.4, 3.4): box3('wood', f_, a - 1.4, a + 1.4, -.35, .35, y_ + .02, y_ + .48, None, 'nsewt')
def bench(p, a=0): f = Fr(*p, a); y = YG(*p); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .25, y + .55, y + .9, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .25, y, y + .85, '#2b2c2d', 'nsew') for s in (-.75, .75)]
for p, a in (((-228, 152.5), 0), ((-233, 158), pi), ((-239, 178), -.9), ((-188, 175), pi / 2), ((-188, 182), pi / 2), ((-160, 172), pi), ((-245, 163.5), 0)): bench(PK(*p), a)
def pavil(p):
    f = Fr(*p); y = YG(*p); [cyl('paint', *f(a, b, 0)[::2], y - .2, y + 2.6, .11, n=6, col='#5a4436', cap=False) for a in (-1.8, 1.8) for b in (-1.8, 1.8)]; T_ = f(0, 0, y + 3.7); Q = [f(a, b, y + 2.55) for a, b in ((-2.6, 2.6), (2.6, 2.6), (2.6, -2.6), (-2.6, -2.6))]
    for i in range(4): tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, '#6a4c3b'); tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, '#54392c')
    box3('wood', f, -1.3, 1.3, -.4, .4, y + .35, y + .45, None, 'nsewtb')
pavil(PK(-229, 155))
for s in (-1, 1): p, q = SA + (s * 2.6, -.4), SB + (s * 2.6, -.4); fence([tuple(p), tuple(q)], 'urail', .95, '#a9abac', [hA + .1, hB])
# ── 울타리: 학교 서쪽(공원 경계)·정문 옆, 운동장 동쪽은 GLB에 있음 ──
_wf = LineString([(-131.3, 139), (-131.3, 224)]); fence(along(_wf, 4), 'wfence', 1.6, None); fence(along(LineString([(-173, 0), (-134, 0)]).intersection(box(-300, -1, 0, 1)), 4), 'wfence', 1.5, None, None) if 0 else None
_wf2 = [p for p in along(substring(R_G.line, R_G.line.project(Point(-168, 236)), R_G.line.project(Point(-136, 246))).parallel_offset(HF + 3.4, 'right'), 3) if PARK.contains(Point(p))]; len(_wf2) > 1 and fence(_wf2, 'wfence', 1.5, None)
fence(along(LineString([(10, 134), (10, 134.01)]), 1), 'krail', .1) if 0 else None
_er = LineString([(6.2, 133), (5.8, 158), (4.2, 188)]); fence(along(_er, 4), 'krail', 1.3, '#3c3d40', [max(YF, float(fPl(*p)[0])) if p[1] < 175 else YF for p in along(_er, 4)])
# ── 자연석 ──
def rocks(L, n, lo, hi, on, cols=('#a9a49b', '#98938b', '#b7b1a6', '#8b867e', '#c2bcb0'), j=.7):
    for i in range(n):
        p = L.interpolate((i + R0.random()) / n, normalized=True); p = (p.x + R0.uniform(-j, j), p.y + R0.uniform(-j, j))
        if on.contains(Point(p)): r = R0.uniform(lo, hi); blob(X(p[0]), YG(*p) + r * .28, Z(p[1]), r * 1.15, r * .95, r, R0.choice(cols), True)
_blob = blob
def blob(x, y, z, rx, ry, rz, col, low=False):           # 바위는 잎 무늬 없이
    if not low: return _blob(x, y, z, rx, ry, rz, col)
    V, T = ico(); V = V[:12]; n = 6; q = [(x + rx * cos(i * 2 * pi / n + R0.uniform(-.25, .25)) * R0.uniform(.85, 1.1), z + rz * sin(i * 2 * pi / n) * R0.uniform(.85, 1.1)) for i in range(n)]; k = R0.uniform(.55, .8); tp = [(x + (a - x) * k, y + ry * R0.uniform(.55, 1), z + (b - z) * k) for a, b in q]; bt = [(a, y - ry * .9, b) for a, b in q]
    for i in range(n): j = (i + 1) % n; tri('paint', bt[j], bt[i], tp[i], ((0, 0),) * 3, col); tri('paint', bt[j], tp[i], tp[j], ((0, 0),) * 3, col); tri('paint', tp[j], tp[i], (x, y + ry, z), ((0, 0),) * 3, col)
_edge = lambda a, b, o: substring(R_G.line, R_G.line.project(Point(ctr(uat(a)))), R_G.line.project(Point(ctr(uat(b))))).parallel_offset(HF + o, 'right'); _avd = unary_union([r[1].buffer(1) for r in REG if r[0] in ('stair', 'path', 'planter', 'wall', 'drive', 'front', 'tunnel')])
_pk = PARK.buffer(-.7).difference(_avd); rocks(_edge(-236, -136, 1.7), 75, .45, .85, _pk); _rk = B_E.difference(unary_union([DK.buffer(.5), _avd]))
_g2 = [_edge(16, 98, o) for o in (2.2, 4.0, 5.8)]; [rocks(L, 62, .6, 1.15, _rk) for L in _g2]
_n0 = NKL.project(Point(ctr(4)) if 0 else Point(100, 262)); _n1 = NKL.project(Point(134, 350)); _nl2 = [substring(NKL, _n0, _n1).parallel_offset(22.5 + o, s) for o in (2.0, 4.2) for s in ('left', 'right')]; [rocks(L, 46, .55, 1.0, _rk) for L in _nl2]
# ── 나무(시야를 가리지 않게 적당히) ──
av = unary_union([r[1].buffer(2.2) for r in REG if r[0] in ('stair', 'path', 'play', 'wall', 'yardU', 'yardY', 'ramp', 'drive', 'bld', 'deck', 'lawn', 'sand', 'garage', 'plaza', 'apron', 'planter')] + [DK.buffer(3), SHP.buffer(4), CHU.buffer(4)]); T = []
def plant(P, n, kinds, gap, s=(.8, 1.1)):
    b = P.bounds; k = 0; P = P.difference(av); shapely.prepare(P)
    if P.is_empty: return
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(P, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
pk_ = PARK.buffer(-3.2); plant(pk_.intersection(box(-300, 165, -185, 260)), 14, ['round', 'pine', 'round'], 11, (.75, 1.05)); plant(pk_.intersection(box(-300, 120, -185, 165)), 8, ['round', 'pine'], 12, (.7, .95)); plant(pk_.intersection(box(-175, 195, -125, 260)), 7, ['round', 'pine', 'round'], 9, (.7, .95)); plant(pk_.intersection(box(-175, 120, -125, 175)), 4, ['round', 'pine'], 12, (.65, .9))
for p, k, s in ((SA + (-6, -6), 'pine', .8), (SA + (6, -6), 'pine', .8)): tree(*p, k, s)
_sl = Polygon([(-98, 222), (-91, 206), (-83.5, 200), (-84, 212), (-90, 240), (-101, 236)]).buffer(-1.4); plant(_sl, 7, ['round', 'pine', 'ginkgo'], 6, (.75, 1.0))
for p in ((-118, 206), (-40, 170), (-24, 176), (-31, 187)): tree(*p, 'round', .75); T.append(p)
plant(B_E.intersection(box(100, 0, 130, 0.1)), 0, ['round'], 9) if 0 else None
plant(B_E.intersection(PG((78, 250), (120, 250), (120, 330), (90, 330))).buffer(-3), 6, ['round', 'pine'], 9, (.65, .85)); plant(B_E.intersection(PG((42, 247), (76, 243), (76, 252), (48, 252))).buffer(-1), 3, ['round'], 6, (.6, .8)); plant(B_E.intersection(PG((4, 212), (30, 236), (12, 250), (5, 250))).buffer(-1.4), 4, ['round', 'pine'], 6, (.6, .8))
_bs = unary_union([_pk.intersection(R_G.buf(5)), _sl, LineString(WALL_).buffer(4).intersection(B_E.union(B_W)).difference(UP).difference(_avd.difference(R_G.buf(8)))]).buffer(-.5); shapely.prepare(_bs); _q = _bs.bounds; _nb = 0
for _ in range(3000):
    p = (R0.uniform(*_q[::2]), R0.uniform(*_q[1::2]))
    if _nb < 110 and shapely.contains_xy(_bs, *p) and not GAPR.buffer(1).contains(Point(p)): bush(*p, R0.uniform(.45, .8)); _nb += 1
for x, z in ((-190, 170), (-236, 170), (-160, 199), (-110, 215), (-60, 200)): lamp(*(PK(x, z) if x < -126 else (x, z)))
# 119 뒤·상가 옆 주차 차
for p, a in (((36.5, 98), 0), ((35.5, 121), 0), ((42.5, 175), 1.35)): car(*p, a)
save(os.path.join(OUTD, 'block.glb'), 'Namdan')
