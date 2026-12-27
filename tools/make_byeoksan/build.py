# 금호동 벽산아파트 땅(옹벽·주차장·화단·울타리·나무)과 벽산하이피아 상가 만들기 — python3 build.py 출력폴더 [mall]
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import kit, btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.add('picket'); OUT = sys.argv[1]; ONLY = sys.argv[2:]
_sign0 = sign; SQ = []; SQF = os.path.join(HERE, 'signs_at.json')      # 가게 간판은 모아 두었다가 간판 GLB 하나로 낸다
def sign(k, p0, p1, y0, y1, off=.05):
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1])])
def keep_signs(frame, o=(0, 0, 0)):
    D = json.load(open(SQF)) if os.path.exists(SQF) else {}; D[frame] = [[q[0]] + [round(v, 3) for v in (q[1] + o[0], q[2] + o[1], q[3] + o[2], *q[4:])] for q in SQ]; SQ.clear(); json.dump(D, open(SQF, 'w'), ensure_ascii=False)
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
def ground():
    # 옹벽 무늬: 301동 밑·상가 뒷길·난계로 쪽은 엇갈린 블록, 나머지는 무늬 콘크리트
    vb = unary_union([RD['상가 뒷길'].line.buffer(26), RD['독서당로55길'].line.buffer(30), Polygon([(60, 180), (180, 180), (220, 420), (120, 420)])])
    for n, g, f, m in REG:
        t = TX[m][1]; flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')
        for q_ in ([g] if flat else cells(g, 5)):
            V, T = earcut(q_); h = f(V[:, 0], V[:, 1])
            for a, b, c in T:
                if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
                Q = [(X(V[i][0]), Y(h[i]), Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
        for ring in [g.exterior, *g.interiors]:
            l = LineString(ring.coords); P = []; C = list(ring.coords)
            for a, b in zip(C, C[1:]): k = max(1, ceil(dist(a, b) / 3)); P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
            P = np.array(P + [C[-1]]); A, B = P[:-1], P[1:]; L = np.hypot(*(B - A).T); ok = L > .03; A, B, L = A[ok], B[ok], L[ok]; N = np.c_[(B - A)[:, 1], -(B - A)[:, 0]] / L[:, None]; mid = (A + B) / 2
            N = np.where(shapely.intersects_xy(g.buffer(.01), *(mid + N * .08).T)[:, None], -N, N); e = .16; a2 = A + N * e + (mid - A) * .05; b2 = B + N * e + (mid - B) * .05
            out = ~shapely.contains_xy(SITE, *(mid + N * .3).T); ha, hb = f(*A.T), f(*B.T); oa, ob = gha(*a2.T), gha(*b2.T); ea, eb = outer(*A.T) + .45, outer(*B.T) + .45; oa = np.where(out, outer(*a2.T) + .45, oa); ob = np.where(out, outer(*b2.T) + .45, ob); run = 0
            for i in range(len(A)):
                w = L[i] / S; run += w; p, r, n_ = A[i], B[i], N[i]; swap = n_[0] * (r[1] - p[1]) - n_[1] * (r[0] - p[0]) > 0
                def wall(mt, l0, l1, u0, u1, flip=False):
                    if (swap != flip): q = [(r, l1, u1), (p, l0, u0)]
                    else: q = [(p, l0, u0), (r, l1, u1)]
                    if flip and mt == 'pstone':              # 산 쪽 벽은 1.5 앞에 세우고 윗면을 덮는다(땅이 벽 앞으로 비치지 않게)
                        q0 = q; q = [((v[0] - n_[0] * 1.5, v[1] - n_[1] * 1.5), l, u + .25) for v, l, u in q]; quad('curb', V3(q[0][0], Y(q[0][2])), V3(q[1][0], Y(q[1][2])), V3(q0[1][0], Y(q[1][2])), V3(q0[0][0], Y(q[0][2])))
                    (a, al, au), (b, bl, bu) = q; t = TX[mt][1]; s0 = run / t[0]; s1 = (run + w) / t[0]
                    quad(mt, V3(a, Y(al)), V3(b, Y(bl)), V3(b, Y(bu)), V3(a, Y(au)), ((s0, -Y(al) / t[1]), (s1, -Y(bl) / t[1]), (s1, -Y(bu) / t[1]), (s0, -Y(au) / t[1])))
                if out[i]:
                    if max(ea[i] - ha[i], eb[i] - hb[i]) > .06: wall('pstone' if ea[i] - ha[i] > 1.2 else 'curb', ha[i] - .4, hb[i] - .4, max(ea[i], ha[i]) + .02, max(eb[i], hb[i]) + .02, True)    # 바깥이 더 높다(산 쪽·위쪽 길): 안쪽을 보는 벽
                    lo = (oa[i] - 1.1, ob[i] - 1.1)
                else: lo = (min(oa[i], ha[i]) - .3, min(ob[i], hb[i]) - .3)
                d = max(ha[i] - oa[i], hb[i] - ob[i])
                if d < .04: continue
                wall('curb' if d < 1.1 else 'vblock' if vb.contains(Point(p)) else 'pstone', lo[0], lo[1], ha[i], hb[i])
def apron():                                            # 블록 둘레 보도 밑을 포장으로 받친다(모퉁이처럼 보도가 덮지 못한 맨땅이 보이지 않게)
    car_ = unary_union([r.line.buffer(r.w / 2 + 1.1) for r in ROADS] + [l.buffer(12.5 + 1.1) for l in _NG_ALL]); band = SITE.buffer(9).intersection(unary_union([ALLB, KL])).difference(unary_union([SITE.buffer(-.2), car_, HILL])).buffer(-.2).buffer(.2); t = TX['conc'][1]
    for g in geoms(band):
        for q_ in cells(g.simplify(.15), 4):
            V, T = earcut(q_); h = outer(V[:, 0], V[:, 1]) + .3
            for a, b, c in T:
                if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
                Q = [(X(V[i][0]), Y(h[i]), Z(V[i][1])) for i in (a, b, c)]; tri('conc', *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
_NG_ALL = [LineString(bez(r['a'], r['b'], r.get('curve'), 24)) for r in MAP if r['width'] == 25] + [LineString(bez(r['a'], r['b'], r.get('curve'), 24)).buffer(r['width'] / 2 - 12.5) for r in MAP if r['width'] > 25]
def along(line, st): n = max(1, round(line.length / st)); return [(lambda p: (p.x, p.y))(line.interpolate(i / n, normalized=True)) for i in range(n + 1)]
def fence(P, m, h, col, H=None, post=.08, every=1):
    H = ys(P) if H is None else H; u = 0; t = TX[m][1]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        w = dist(a, b) / S; ya, yb = Y(H[i]), Y(H[i + 1]); quad(m, V3(a, ya), V3(b, yb), V3(b, yb + h), V3(a, ya + h), ((u / t[0], 1), ((u + w) / t[0], 1), ((u + w) / t[0], 0), (u / t[0], 0))); u += w
        if col and i % every == 0: bar('paint', V3(a, ya), V3(a, ya + h + .08), post, col)
def rims():                                             # 옹벽 위 울타리: 밖이 1.3 넘게 낮은 둘레
    for g in geoms(SITE):
        IN = LineString(g.buffer(-.5, join_style=2).exterior.coords) if g.buffer(-.5).geom_type == 'Polygon' else LineString(geoms(g.buffer(-.5))[0].exterior.coords); P = np.array(along(IN, 5.7)); h = ys(P)
        q = [LineString(g.exterior.coords).interpolate(LineString(g.exterior.coords).project(Point(p))) for p in P]; o = np.array([(2 * c.x - p[0], 2 * c.y - p[1]) for c, p in zip(q, P)]); eo = ys(P + (o - P) * 2.2); low = (h - eo > 1.3) & ~shapely.intersects_xy(PADG['mall'].buffer(4).union(EL.line.buffer(6.6, cap_style=2)), *P.T); i = 0      # 남문 고가가 지나가는 자리는 비운다
        while i < len(P) - 1:
            if low[i] and low[i + 1]:
                j = i
                while j < len(P) - 1 and low[j + 1]: j += 1
                fence([tuple(p) for p in P[i:j + 1]], 'picket', 1.2, None, h[i:j + 1]); i = j
            i += 1
def stalls():                                           # 주차 칸: ROWS의 줄을 따라, 칸은 줄에서 한쪽으로 5m
    lots = unary_union([r[1] for r in REG if r[0] == 'lot']).buffer(1.2); drv = unary_union([r[1] for r in REG if r[0] == 'drive']).buffer(-.6); pl = prepared.prep(lots); pd = prepared.prep(drv.union(ALLF.buffer(.6)))
    for m, a, b, sd in ROWS:
        a, b = np.array(KK(m, *a)), np.array(KK(m, *b)); L = np.hypot(*(b - a)); u = (b - a) / L; v = np.array((u[1], -u[0])) * sd; w, l = 2.45 * S, 5 * S
        if gha(*(a + b) / 2)[0] is None: continue
        for i in range(int(L // w)):
            q = [a + u * i * w, a + u * (i + 1) * w, a + u * (i + 1) * w + v * l, a + u * i * w + v * l]; P4 = Polygon(q)
            if not pl.contains(P4) or pd.intersects(P4): continue
            h = ys(q); 
            if np.ptp(h) > .3: continue
            y = Y(h.max()) + .035; Q = [V3(t, y) for t in q]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0: Q, uv = Q[::-1], uv[::-1]
            quad('park', *Q, uv)
            if R0.random() < .34: c = P4.centroid; car(c.x, c.y, atan2(v[1], v[0]) + (pi if R0.random() < .5 else 0))
def strip(m, line, w, y0, step=3, off=0, H=None, col=None):      # 땅을 따라가는 띠(산책로·벽 윗면)
    P = np.array(along(line, step)); T_ = np.gradient(P, axis=0); T_ /= np.hypot(*T_.T)[:, None]; N = np.c_[-T_[:, 1], T_[:, 0]]; A, B = P + N * (off - w / 2), P + N * (off + w / 2); hf = H or (lambda x, z: outer(x, z)); ha, hb = hf(*A.T), hf(*B.T); u = 0; t = TX[m][1] if m in TX else (1, 1)
    for i in range(len(P) - 1):
        d = dist(P[i], P[i + 1]) / S; quad(m, V3(B[i], Y(hb[i]) + y0), V3(B[i + 1], Y(hb[i + 1]) + y0), V3(A[i + 1], Y(ha[i + 1]) + y0), V3(A[i], Y(ha[i]) + y0), ((w / S / t[0], u / t[1]), (w / S / t[0], (u + d) / t[1]), (0, (u + d) / t[1]), (0, u / t[1])), col); u += d
def flyover():                                          # 남문 고가: 무늬 콘크리트 옹벽 두 덩이와 둥근 기둥(노랑·검정 띠). 상판과 난간은 게임의 다리 도로
    NL = RD['55길 고가 밑 차로'].line; ss = np.arange(0, EL.L, .5); near = [s_ for s_ in ss if NL.distance(EL.line.interpolate(s_)) < 3.5 + 1.6 + 6.6 and s_ < EL.L * .6]; s0, s1 = 5.0, max(near) + 1.5; dk = lambda s_: float(EL.f(s_)); at = lambda s_, o: (lambda p, q: (p.x - (q.y - p.y) / .2 * o, p.y + (q.x - p.x) / .2 * o))(EL.line.interpolate(min(s_, EL.L - .2)), EL.line.interpolate(min(s_, EL.L - .2) + .2))
    print('고가 뚫린 구간', s0, round(s1, 1), '/', round(EL.L, 1))
    for a, b in ((-3, s0), (s1, EL.L - .3)):
        n = max(1, round((b - a) / 4)); q = [a + (b - a) * i / n for i in range(n + 1)]; u = 0; t = TX['pstone'][1]
        for o in (-6.3, 6.3):
            u = 0
            for k in range(n):
                p, r = at(max(q[k], 0), o), at(max(q[k + 1], .2), o); g0, g1 = [float(outer(*v)[0]) - 1 for v in (p, r)]; t0, t1 = dk(max(q[k], 0)) - .3, dk(max(q[k + 1], 0)) - .3; w = dist(p, r) / S
                if max(t0 - g0, t1 - g1) < 1.05: continue
                E = [(p, g0, t0, u), (r, g1, t1, u + w)]; u += w; E = E[::-1] if o < 0 else E; (a_, al, au, ua), (b_, bl, bu, ub) = E; quad('pstone', V3(a_, Y(al)), V3(b_, Y(bl)), V3(b_, Y(bu)), V3(a_, Y(au)), ((ua / t[0], -Y(al) / t[1]), (ub / t[0], -Y(bl) / t[1]), (ub / t[0], -Y(bu) / t[1]), (ua / t[0], -Y(au) / t[1])))
        for e, sg in ((b, 1), (a, -1)):
            if (sg > 0) == (a < 0): p, r = at(max(e, 0), -6.3), at(max(e, 0), 6.3); g = min(float(outer(*p)[0]), float(outer(*r)[0])) - 1.5; T1 = dk(max(e, 0)) - .3; E = [p, r] if sg < 0 else [r, p]; w = 12.6 / S; quad('pstone', V3(E[0], Y(g)), V3(E[1], Y(g)), V3(E[1], Y(T1)), V3(E[0], Y(T1)), ((0, -Y(g) / t[1]), (w / t[0], -Y(g) / t[1]), (w / t[0], -Y(T1) / t[1]), (0, -Y(T1) / t[1])))
    SL = RD['55길 남쪽 차로'].line; done = []
    for s_ in np.arange(s0 + 4, s1 - 3, 2):
        for o in (-4.2, 4.2):
            p = at(s_, o)
            if NL.distance(Point(p)) < 3.5 + 1.7 or SL.distance(Point(p)) < 5.6 or any(dist(p, q) < 6.6 for q in done): continue
            if dk(s_) - 2.5 - float(gha(*p)[0]) < 5 or BLK['b1'].buffer(1.2).contains(Point(p)): continue      # 땅이 높은 정문 쪽에는 기둥을 세우지 않는다(상판 위로 나온다)
            done.append(p); y = Y(float(outer(*p)[0])); x, z = X(p[0]), Z(p[1]); cyl('conc', x, z, y - .6, Y(dk(s_) - 2.5), .62, n=14, cap=False)
            for k in range(5): cyl('paint', x, z, y + .1 + k * .24, y + .34 + k * .24, .65, n=14, col='#e8c21f' if k % 2 else '#1c1b19', cap=False)
    print('기둥', len(done))
    for s_ in np.arange(EL.L - 42, EL.L - 2, 8.5): p = at(s_, 0); y = Y(dk(s_)); cyl('conc', X(p[0]), Z(p[1]), y, y + .42, .34, .5, n=12); blob(X(p[0]), y + .5, Z(p[1]), .4, .22, .4, '#7a8a4a', True)
    L = SL.parallel_offset(5.6, 'left' if SL.parallel_offset(5.6, 'left').distance(EL.line) > SL.parallel_offset(5.6, 'right').distance(EL.line) else 'right'); _o = unary_union([RD[n].buf(.4) for n in ('독서당로55길 끝', '독서당로55길3')]); P = [p for p in along(L, 4) if not _o.contains(Point(p))]; fence(P, 'rail', .85, '#a9adad', H=outer(*np.array(P).T) + .3)
if not ONLY or 'danji' in ONLY:
    ground(); apron(); rims()
    stalls(); flyover()
    # 테니스장(점토)·농구장: 실제 기울기대로
    def court(cap, q, n, col='#f2f2ee', net=True, hgt=2.6):
        q = [np.array(KK(cap, *p)) for p in q]; y = Y(gh(*(sum(q) / 4))) + .03; f_ = lambda u, v: tuple((q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v)
        for k in range(n):
            a, b = (k + .14) / n, (k + .86) / n
            for p, r in (((a, .12), (a, .88)), ((b, .12), (b, .88)), ((a, .12), (b, .12)), ((a, .88), (b, .88)), ((a, .32), (b, .32)), ((a, .68), (b, .68)), (((a + b) / 2, .32), ((a + b) / 2, .68))): bar('paint', V3(f_(*p), y), V3(f_(*r), y), .08, col)
            if net: fence([f_(a, .5), f_(b, .5)], 'rail', .95, '#555')
        fence(along(LineString([*q, q[0]]), 6), 'rail', hgt, '#5d7f6a')
    court('A', [(544, 791), (627, 821), (589, 899), (504, 867)], 2); court('A', [(356, 630), (464, 675), (438, 734), (330, 684)], 2, net=False)
    slide(*KK('A', 245, 628), .4); swing(*KK('A', 226, 616), .4); slide(*KK('A', 556, 702), .2); slide(*KK('B', 712, 288), 0); slide(*KK('B', 888, 292), 1); slide(*KK('B', 816, 845), .3); swing(*KK('B', 812, 812), .8); slide(*KK('C', 632, 46), .6); slide(*KK('A', 458, 816), .9); slide(*KK('B', 520, 232), .4)
    c = KK('A', 471, 716); f = Fr(*c, radians(-22)); y = Y(7.6); box3('wall', f, -7.5, 7.5, -6.5, 6.5, y - .5, y + 4.2, '#d9d4c8'); box3('wall', f, -7.9, 7.9, -6.9, 6.9, y + 4.2, y + 4.6, '#8b8f90', 'nsewtb')       # 체육시설 건물
    # 난계로 모퉁이 옹벽의 단지 이름판과 바위
    def onwall(px, py, k, w, h, y0): 
        g = min(geoms(SITE), key=lambda g: g.exterior.distance(Point(px, py))); L = LineString(g.exterior.coords); d = L.project(Point(px, py)); a, b = L.interpolate(d - w * S / 2), L.interpolate(d + w * S / 2); m = ((a.x + b.x) / 2, (a.y + b.y) / 2); n = (-(b.y - a.y), b.x - a.x); l = hypot(*n); s = 1 if not g.contains(Point(m[0] + n[0] / l * 2, m[1] + n[1] / l * 2)) else -1
        p, q = (a, b) if s > 0 else (b, a); y = Y(float(outer(m[0] + s * n[0] / l * 2, m[1] + s * n[1] / l * 2)[0])) + y0; sign(k, (X(p.x), Z(p.y)), (X(q.x), Z(q.y)), y, y + h, .22); return m, (s * n[0] / l, s * n[1] / l), y - y0
    onwall(176, 389, 'bsapt', 9, 2.8, 2.6); m, n, y = onwall(170, 382, 'rock', .01, .01, 0); r = (m[0] + n[0] * 2.6, m[1] + n[1] * 2.6); blob(X(r[0]), y + 1.1, Z(r[1]), 1.9, 1.3, .8, '#c9c6bd')
    # 나무: 옹벽 위 비탈은 빽빽하게, 동 앞은 드문드문
    av = unary_union([ALLF.buffer(5), unary_union([r[1] for r in REG if r[0] in ('lot', 'drive', 'play', 'tennis', 'pave', 'isle', 'under')]).buffer(2.6)]); T = []
    def plant(poly, n, kinds, gap, s=(.8, 1.1)):
        b = poly.bounds; k = 0; poly = poly.difference(av); shapely.prepare(poly)
        for _ in range(n * 40):
            if k >= n: break
            p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
            if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
            T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
    I = SITE.buffer(-2.6)
    plant(BLK['bk'].buffer(-2.6), 60, ['round', 'round', 'maple', 'pine'], 9, (.8, 1.1)); plant(BLK['bw1'].buffer(-2.6), 14, ['pine', 'round'], 10, (.6, .9)); _east = box(462, 0, 999, 999).union(box(380, 0, 999, 640)); plant(BLK['bm'].buffer(-2.2).difference(_east), 40, ['round', 'maple'], 9, (.7, .9))
    for b, n in (('b5', 58), ('b3', 44), ('b2', 30), ('b22', 34), ('b1', 120)): plant((BLK[b] if b != 'b1' else BLK[b].intersection(_east)).buffer(-2.8), n, ['round', 'round', 'ginkgo', 'pine', 'maple'], 12, (.7, 1.05))
    for k in ('b5', 'b3', 'b2', 'b22', 'b1'):
        for p in along(LineString(max(geoms(BLK[k].buffer(-4)), key=lambda g: g.area).exterior.coords), 46):
            if not av.contains(Point(p)): lamp(*p)
    # ── 꼬마에디슨어린이집·관리사무소(분홍 타일 2층) ──
    e = PADG['edison']; c = KK('B', 558, 732); f = Fr(*c); y = Y(-22.4); box3('pink', f, -6.5, 6.5, -5.5, 6.5, y - 1, y + 6.4); box3('wall', f, -7.3, 7.3, -6.3, 7.3, y + 6.4, y + 6.8, faces='nsewtb'); box3('pink', f, -4.5, 6.0, 6.5, 24, y - 1, y + 3.4); box3('wall', f, -5.1, 6.6, 6.5, 24.6, y + 3.4, y + 3.75, '#6c7f7a', 'nsewtb')
    P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2])
    for a, z in ((-5.2, 1), (2.8, 1), (-5.2, 4), (3, 4.2)): quad('twin1', *[f(a + u, -5.55, y + z + v) for u, v in ((1.4, 0), (0, 0), (0, 1.5), (1.4, 1.5))], ((0, 1), (1, 1), (1, 0), (0, 0)))
    for b in (8, 12, 16, 20): quad('twin1', *[f(6.05, b + u, y + 1 + v) for u, v in ((1.6, 0), (0, 0), (0, 1.5), (1.6, 1.5))], ((0, 1), (1, 1), (1, 0), (0, 0)))
    sign('edison', P(1.6, -5.5), P(-3.6, -5.5), y + 3.6, y + 5.5); sign('golfc', P(6.5, 5.6), P(6.5, -.6), y + 4.7, y + 6.3); sign('remo', P(6.5, 5.6), P(6.5, -.6), y + 2.95, y + 4.65); sign('office', P(6.5, 5), P(6.5, .5), y + 2.2, y + 2.8)
    # ── 하나아파트(필로티 1층 + 6층) ──
    c = KK('B', 562, 852); f = Fr(*c, radians(-4)); y = Y(-32.4); a0, a1, b0, b1 = -7.5, 7, -14, 14; box3('maroon', f, a0, a1, b0, b1, y - 1, y + 3.4); box3('aptw', f, a0 + .3, a1, b0, b1, y + 3.4, y + 3.4 + 2.8 * 6, faces='sew'); box3('wall', f, a0 + .3, a1, b0, b1, y + 3.4, y + 20.2, '#fff', 'n'); box3('wall', f, a0 - .3, a1 + .4, b0 - .4, b1 + .4, y + 20.2, y + 20.7, '#fff', 'nsewtb')
    P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2])
    for b in (-11, 5): box3('paint', f, a0 - .06, a0, b, b + 6, y, y + 2.6, '#1b1a1a', 'w')
    sign('hanaapt', P(a0, -4), P(a0, 4), y + 2.2, y + 3.1)
    # ── 경동유치원 ──
    c = (596.5, 892); f = Fr(*c); y = Y(-14.4); box3('wall', f, -9, 9, -7, 7, y - 1, y + 7, '#fff'); box3('paint', f, -9.5, 9.5, -7.5, 7.5, y + 7, y + 7.4, '#7f8f96', 'nsewtb'); cy = f(-8, 6.5, 0); cyl('paint', cy[0], cy[2], y - 1, y + 9.4, 3.6, n=8, col='#dcc45e'); cyl('paint', cy[0], cy[2], y + 3, y + 8.4, 3.66, n=8, col='#4a5c66', cap=False); cyl('paint', cy[0], cy[2], y + 9.4, y + 10, 4, n=8, col='#a88a4a'); q = f(9.5, 5, 0); cyl('paint', q[0], q[2], y - 1, y + 5.4, 3, n=10, col='#6f98a6')
    P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2])
    for a in (-3, .5, 4):
        for z in (1, 4.2): quad('twin1', *[f(a + u, 7.04, y + z + v) for u, v in ((0, 0), (2.2, 0), (2.2, 1.7), (0, 1.7))], ((0, 1), (1, 1), (1, 0), (0, 0))); quad('twin1', *[f(a + u, -7.04, y + z + v) for u, v in ((2.2, 0), (0, 0), (0, 1.7), (2.2, 1.7))], ((0, 1), (1, 1), (1, 0), (0, 0)))
    sign('kg', P(7, -7), P(-1, -7), y + 6, y + 7.6)
    save(os.path.join(OUT, 'danji.glb'), 'ByeoksanGround'); G.clear(); keep_signs('관리사무소·하나아파트')
if not ONLY or 'park' in ONLY: exec(open(os.path.join(HERE, 'park.py'), encoding='utf8').read()); G.clear()
if not ONLY or 'mall' in ONLY: exec(open(os.path.join(HERE, 'mall.py'), encoding='utf8').read())
G.clear()
if not ONLY or 'shops' in ONLY: exec(open(os.path.join(HERE, 'west_shops.py'), encoding='utf8').read())

# ── 가게 간판 모음(place_벽산상가간판.glb) ──
D = json.load(open(SQF)); c0 = json.load(open(os.path.join(HERE, 'mall.json')))['o']; cx_, cz_ = X(c0[0]), Z(c0[1]); SLOT = {}; G.clear()
for fr in sorted(D, key=lambda f_: ['벽산하이피아', '금호힐', '금호로새마을금고', '금호연풍교회', '트리니엘', '관리사무소·하나아파트'].index(f_)):
    for k, x, y, z, w, h, nx, nz in D[fr]:
        x, z = x - cx_, z - cz_; tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
        SLOT.setdefault(k, dict(name=btex.sname(k), shop=fr, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUT, 'signs.glb'), 'ByeoksanShopSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT))
