# 신당현대아파트 땅·옹벽·주차장·문·관리사무소·경로당·조경, 옆 대지(금호중·신당푸르지오·모노레일) — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex, shapely.ops
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire', 'snd', 'brail', 'urail')); OUTD = sys.argv[1]
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ten = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
_sign0 = sign
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
# ── 바닥과 벽 ── 벽 무늬: 36길 산쪽은 쪼갠 블록(담쟁이), 바위 화단은 자연석, 그 밖은 콘크리트
_B36 = WALL_L.buffer(1.2); _LOWB = R36B.line.buffer(11); _IV = R36B.line.buffer(17).intersection(BX(340, 460, 780, 1000)); _IV2 = BX(-60, 170, 1200, 1340); _SW = R_S.line.buffer(9).intersection(HL.buffer(2)); _DR = SDR.buffer(9); _36P = PR.buffer(1)
_REDP = unary_union([foot(k, 'base').buffer(1.0) for k in BB])
def wm(p):
    q = Point(p); px, py = PXY(p)
    if _DR.contains(q): return 'sblock'
    if _B36.contains(q) and not BX(200, 440, 540, 765).contains(q): return 'nstone' if _LOWB.contains(q) or (py > 965 and px < 215) else 'ivy' if _IV.contains(q) or _IV2.contains(q) else 'sblock'
    if _SW.contains(q): return 'nstone' if px < 625 else 'ivyc' if (px // 60) % 3 else 'cwall2'
    if SG_.buffer(1.5).contains(q) and py < 360: return 'ivyc' if px < 470 else 'cwall2'
    return 'gran' if _36P.contains(q) else 'cwall2'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('walk', 'lawn', 'court', 'stair', 'play', 'bld', 'land', 'pad', 'sch', 'station')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)").replace("- .3, min(ob[i], hb[i]) - .3", "- 1.8, min(ob[i], hb[i]) - 1.8")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')])
ground()
exec(_ten[_ten.index('class Wall:'):_ten.index('# ── 상가 밑동(118~121동 아래)')])
def lab(w, k, s0, s1, o, y0, y1): p, q = w.P(s0, o, 0), w.P(s1, o, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), y0, y1, 0)
def poly(m, P, y, up=True, col=None):                    # 평평한 다각형(raw 좌표)
    t = TX[m][1] if m in TX else (1, 1)
    for g in geoms(P, .2):
        V, T_ = earcut(g)
        for a, b, c in T_:
            if ((V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0) == up: b, c = c, b
            tri(m, *[V3(V[i], y) for i in (a, b, c)], [(X(V[i][0]) / t[0], Z(V[i][1]) / t[1]) for i in (a, b, c)], col)

def psign(k, p, q, y0, y1): _sign0(k, (X(p[0]), Z(p[1])), (X(q[0]), Z(q[1])), y0, y1, 0)
# ── 난간: 옆이 1.6 넘게 낮은 단의 가장자리(단지 안 = 파란 난간, 남서길·36길 쪽 = 은색, 숲 = 초록 철망) ──
SKIPR = unary_union([r[1].buffer(1.6) for r in REG if r[0] in ('stair', 'drive')] + [foot(k, 'base').buffer(2.0) for k in BB] + [SEN.buffer(3)])
def rims():
    for n, g, f, m in REG:
        if n in ('stair', 'bld', 'mono', 'berm', 'drive', 'play') or (n == 'hill' and g.area < 40): continue
        for ring in [g.exterior, *g.interiors]:
            P = np.array(along(ring, 4)); T_ = np.gradient(P, axis=0); l = np.hypot(*T_.T); l[l == 0] = 1; N = np.c_[T_[:, 1], -T_[:, 0]] / l[:, None]; ins = shapely.intersects_xy(g, *(P + N * .6).T); N = np.where(ins[:, None], -N, N); A = P - N * .5; h = f(*A.T); O_ = P + N * 1.3; o = gha(*O_.T); out = ~shapely.intersects_xy(SITE, *O_.T); o = np.where(out, outer(*O_.T) + .45, o); low = (h - o > 1.6) & ~shapely.intersects_xy(SKIPR, *P.T); i = 0
            while i < len(P) - 1:
                if low[i] and low[i + 1]:
                    j = i
                    while j < len(P) - 1 and low[j + 1]: j += 1
                    kd = 'wire' if n in ('hill', 'sch', 'ew') or PR.contains(g.representative_point()) else 'urail' if n in ('station',) else 'brail'
                    fence([tuple(p) for p in A[i:j + 1]], kd, 1.8 if kd == 'wire' else 1.05, '#3f7a58' if kd == 'wire' else None, h[i:j + 1], .07); i = j
                i += 1
_fence0 = fence; GAPS = [((-472.9, -819.4), 3.5)]          # 모노레일 신당현대아파트역 다리가 길과 만나는 자리는 난간을 비운다
def fence(P, m, h, col=None, H=None, post=.08, every=1):
    if not any(LineString(P).distance(Point(c)) < r for c, r in GAPS): return _fence0(P, m, h, col, H, post, every)
    H = ys(P) if H is None else H; L = LineString(P); at = [0.]
    for a, b in zip(P, P[1:]): at.append(at[-1] + dist(a, b))
    t = np.unique(np.r_[at, np.arange(0, L.length, .5), L.length]); run = []
    for v in [*t, None]:
        p = None if v is None else L.interpolate(v)
        if p is not None and all(p.distance(Point(c)) >= r for c, r in GAPS): run.append(((p.x, p.y), float(np.interp(v, at, H)))); continue
        if len(run) > 1: k = [q for i, q in enumerate(run) if i % 6 == 0 or i == len(run) - 1]; _fence0([q[0] for q in k], m, h, col, [q[1] for q in k], post, every)
        run = []
rims()
def side(r, off, s0, s1, st=3): L = shapely.ops.substring(r.line, s0, s1).parallel_offset(abs(off), 'left' if off > 0 else 'right'); return [tuple(p) for p in along(L, st)]
def edgew(r, blk, off, s0, s1, m, h, dy=.02, col=None):   # 길가를 따라 blk 쪽에 난간
    L = LineString(side(r, off, s0, s1)); e = 1 if blk.distance(L.interpolate(.5, normalized=True)) < 6 else -1; P = side(r, off * e, s0, s1); H = [float(v) + .45 + dy for v in r.h(np.array([p[0] for p in P]), np.array([p[1] for p in P]))]; fence(P, m, h, col, H); return P, H
sat = lambda r, x, y: r.line.project(Point(D(x, y)))
# 남서길 서쪽 난간(은색 U자)과 낮은 돌담, 서쪽길 난간
edgew(R_S, HL.union(DHZ), R_S.w / 2 + R_S.sw - .25, 2, sat(R_S, 628, 884), 'urail', 1.1); _q = RD['신당현대 서쪽길 남']; edgew(_q, HL.union(DHZ), _q.w / 2 + _q.sw - .2, sat(_q, 380, 672), _q.L - 1, 'urail', 1.1); edgew(R_W, SG_, R_W.w / 2 + R_W.sw - .2, 6, R_W.L - 8, 'brail', 1.05)
edgew(R36B, HL.union(DHZ), R36B.w / 2 + .5, 14, sat(R36B, 352, 712), 'bfence', 1.0)
_pu = sat(R36B, 372, 745); edgew(R36B, PR, R36B.w / 2 + .5, _pu, R36B.L * .86, 'bfence', 1.0)
# ── 동쪽길 바깥 옹벽(극동미라주 쪽): 부지 띠가 없는 자리에 벽만 세운다 ──
_L = R_S.line; n_ = int(_L.length / 3); V_ = []
for i in range(n_ + 1):
    s = _L.length * i / n_; p, q = [np.array(_L.interpolate(min(max(s + e, 0), _L.length)).coords[0]) for e in (-.5, .5)]; u = (q - p) / np.hypot(*(q - p)); c = (p + q) / 2; best = None
    for e in (1, -1):
        w_ = c + np.array((-u[1], u[0])) * e * (R_S.w / 2 + R_S.sw + .12)
        if KUK.distance(Point(w_)) < 3.4 and not SITE.buffer(-.3).contains(Point(w_)): best = w_
    if best is not None: k_ = shapely.get_coordinates(shapely.get_point(shapely.shortest_line(KUK.buffer(-1), Point(best)), 0))[0]; V_.append((i, best, float(R_S.h(*best)) - .3, float(np.ravel(kukf(*k_))[0]) + .2))
_u = 0
for (i, a, la, ta), (j, b_, lb, tb) in zip(V_, V_[1:]):
    if j != i + 1 or ta - la < .5: continue
    w = dist(a, b_) / S; t = TX['ivyc'][1]; m = 'ivyc' if (i // 9) % 3 == 1 else 'cwall2'; q = (a, b_, la, lb, ta, tb)
    for rev in (0, 1): A_, B_, l0, l1, t0, t1 = q if not rev else (b_, a, lb, la, tb, ta); quad(m, V3(A_, Y(l0)), V3(B_, Y(l1)), V3(B_, Y(t1)), V3(A_, Y(t0)), ((_u / t[0], -Y(l0) / t[1]), ((_u + w) / t[0], -Y(l1) / t[1]), ((_u + w) / t[0], -Y(t1) / t[1]), (_u / t[0], -Y(t0) / t[1])))
    _u += w; fence([tuple(a), tuple(b_)], 'wire', 1.5, None, [ta, tb])
print('동쪽 옹벽 마디', len(V_))
# ── 주차 칸과 차 ──
def rowp(a, b_, dp, side_=1, fill=.7, sl=0):              # a→b(px) 선에 칸 머리를 대고 dp(raw) 깊이로 늘어놓는다
    a, b_ = np.array(D(*a)), np.array(D(*b_)); u = (b_ - a) / dist(a, b_); v = np.array((-u[1], u[0])) * side_; n = int(dist(a, b_) / 3.8)
    for i in range(n + 1):
        p = a + u * 3.8 * i; q = p + v * dp; bar('paint', V3(p, YG(*p) + .03), V3(q, YG(*q) + .03), .09, '#f1f2ee')
        if i < n and R0.random() < fill: car(*(p + u * 1.9 + v * dp / 2), atan2(v[1], v[0]))
for a, b_, s_ in (((508, 470), (726, 457), 1), ((508, 532), (724, 518), -1), ((508, 532), (724, 518), 1), ((508, 598), (724, 584), -1)): rowp(a, b_, 7, s_, .55)
for x in (806, 868, 906): rowp((x, 300 if x > 830 else 344), (x + 6, 486), 7, -1, .5)
rowp((868, 300), (874, 486), 7, 1, .5); rowp((672, 284), (780, 276), 7, 1, .5)
for a, b_, s_ in (((1044, 300), (1230, 312), 1), ((1044, 345), (1230, 357), -1), ((1044, 345), (1230, 357), 1), ((1044, 398), (1230, 408), -1)): rowp(a, b_, 7, s_, .5)
for a, b_, s_ in (((794, 640), (945, 630), -1), ((794, 684), (945, 676), -1), ((794, 684), (945, 676), 1)): rowp(a, b_, 7, s_, .55)
for a, b_, s_ in (((1060, 570), (1200, 574), 1), ((1060, 622), (1200, 628), -1), ((1050, 666), (1170, 664), -1)): rowp(a, b_, 7, s_, .55)
_pl = KH[0][0].buffer(KH[0][1]).exterior
for a, b_ in (((776, 140), (940, 134)), ((950, 134), (1080, 154)), ((1090, 156), (1226, 178))): q = [_pl.interpolate(_pl.project(Point(D(*p)))) for p in (a, b_)]; rowp(PXY((q[0].x, q[0].y)), PXY((q[1].x, q[1].y)), 6.8, 1, .6)
rowp((798, 868), (985, 852), 6.6, -1, .5); rowp((352, 566), (358, 668), 6.8, -1, .7); rowp((348, 324), (400, 322), 7, 1, .8)
# ── 관리사무소(빨간 기와 단층), 경로당(빨간 기와 2층) ──
def hip(P, y0, y1, ov, col='#a8402f', dk='#8c3226'):
    g = Polygon(P).buffer(ov, join_style=2); c = np.array(g.centroid.coords[0]); q = [np.array(p) for p in list(g.exterior.coords)[:-1]]; r = np.array(g.minimum_rotated_rectangle.exterior.coords)[:3]; e = sorted([(np.hypot(*(r[i + 1] - r[i])), tuple(r[i + 1] - r[i])) for i in range(2)]); ax = np.array(e[1][1]) / e[1][0] * max(0, (e[1][0] - e[0][0]) / 2); R_ = [c - ax, c + ax]
    for a, b_ in zip(q, q[1:] + q[:1]):
        ra, rb = [min(R_, key=lambda t: np.hypot(*(t - p))) for p in (a, b_)]; k = col if abs(a[0] - b_[0]) > abs(a[1] - b_[1]) else dk; F_ = [V3(a, y0), V3(b_, y0), V3(rb, y1)] + ([V3(ra, y1)] if dist(ra, rb) > .1 else [])
        for T in ((0, 1, 2), (0, 2, 3))[:len(F_) - 2]: tri('paint', *[F_[i] for i in T], ((0, 0),) * 3, k); tri('paint', *[F_[i] for i in T[::-1]], ((0, 0),) * 3, k)
        quad('paint', V3(a, y0 - .25), V3(b_, y0 - .25), V3(b_, y0 + .02), V3(a, y0 + .02), None, '#e9e6de'); quad('paint', V3(b_, y0 - .25), V3(a, y0 - .25), V3(a, y0 + .02), V3(b_, y0 + .02), None, '#e9e6de')
    poly('paint', g, y0 - .25, False, '#d9d5cb')
def body(P, y0, y1, col, win=None):
    q = [tuple(p) for p in list(Polygon(P).exterior.coords)[:-1]]; ccw = Polygon(P).exterior.is_ccw; q = q if not ccw else q[::-1]; o = []
    for a, b_ in zip(q, q[1:] + q[:1]):
        w = Wall(a, b_)
        if Polygon(P).contains(Point((np.array(a) + b_) / 2 + np.array((w.n[0], w.n[1])) * .3)): w = Wall(b_, a)
        w.face('paint', 0, w.L, 0, y0, y1, None, col); o.append(w)
        if win and w.L > 2: [w.pic('shopw', w.L * .2, w.L * .8, .05, y0 + z + .9, y0 + z + 2.2, max(1, round(w.L / 5))) for z in win]
    return o
_o = list(OFC.exterior.coords)[:-1]; y_ = Y(YOF); W_ = body(_o, y_ - .6, y_ + 3.2, '#d9c9ae', (0,)); hip(_o, y_ + 3.2, y_ + 5.4, 1.0); w = max(W_, key=lambda w: w.n[0]); w.sg('office', w.L / 2 - 1.6, w.L / 2 + 1.6, .07, y_ + 2.4, y_ + 3.0)
_o = list(SEN.exterior.coords)[:-1]; y_ = Y(YSN); W_ = body(_o, y_ - .8, y_ + 6.0, '#b3a083', (0, 3.1)); _bal = SEN.buffer(1.7, join_style=2); poly('conc', _bal, y_ + 3.0); poly('conc', _bal, y_ + 2.3, False); hip(_o, y_ + 6.0, y_ + 8.0, 2.6)
_q = [tuple(p) for p in list(_bal.exterior.coords)]
for a, b_ in zip(_q, _q[1:]): [quad('paint', V3(p, y_ + 2.3), V3(q, y_ + 2.3), V3(q, y_ + 3.1), V3(p, y_ + 3.1), None, '#eceae4') for p, q in ((a, b_), (b_, a))]
fence(_q, 'urail', 1.0, None, [YSN + 3.1 * S] * len(_q)); w = min(W_, key=lambda w: w.n[0] - w.n[1]); w.sg('senior', w.L / 2 - 1.4, w.L / 2 + 1.4, .07, y_ + 2.6 - .4, y_ + 2.7)
# ── 서문: 경비실·차단기·세로 간판·깃대 ──
def booth(f, y, c0='#e9ebec', c1='#c8382f', w_=1.3, l_=1.7): box3('paint', f, -l_, l_, -w_, w_, y - .5, y + 2.6, c0, 'nsew'); box3('paint', f, -l_ - .15, l_ + .15, -w_ - .15, w_ + .15, y + 2.6, y + 3.3, c1, 'nsewtb'); [box3('shopw', f, -l_ + .25, l_ - .25, *sorted((e * w_, e * (w_ + .04))), y + 1.0, y + 2.3, None, 's' if e > 0 else 'n') for e in (1, -1)]
def barrier(f, y, a, L, e=1): box3('paint', f, a - .2, a + .2, -.2, .2, y - .1, y + 1.1, '#e2b52c', 'nsewt'); [box3('paint', f, a - .05, a + .05, *sorted((e * L * i / 6, e * L * (i + 1) / 6)), y + .92, y + 1.02, '#e9b93a' if i % 2 else '#f3f3ee', 'nsewtb') for i in range(6)]
RG = RD['신당현대 서문길']; _s = RG.L * .56; p, q = [np.array(RG.line.interpolate(_s + e).coords[0]) for e in (-.5, .5)]; c = (p + q) / 2; an = atan2(*(q - p)[::-1]); f = Fr(*c, an); y_ = Y(float(RG.h(*c))); booth(f, y_, w_=.9); barrier(f, y_, 2.6, 2.6, 1); barrier(f, y_, -2.6, 2.6, -1)
c = np.array(D(262, 592)); c = c if HL.contains(Point(c)) else np.array(HL.intersection(BX(240, 300, 570, 620)).representative_point().coords[0]); f = Fr(*c, .8); y_ = YG(*c); box3('paint', f, -.12, .12, -.75, .75, y_ - .3, y_ + 7.2, '#1f8f46', 'nsewt')
for e in (1, -1): a, b_ = f(.14 * e, .7 * e, 0), f(.14 * e, -.7 * e, 0); _sign0('gatev', (a[0], a[2]), (b_[0], b_[2]), y_ + .2, y_ + 7.1, 0)
for i in range(3): a = (c[0] + 5 + i * 2.2, c[1] + 1.5 + i * 1.6); HL.contains(Point(a)) and cyl('paint', X(a[0]), Z(a[1]), YG(*a) - .2, YG(*a) + 7.5, .05, n=6, col='#cfd3d6')
# ── 후문(난계로 쪽): 보행 육교 "신당현대"·경비실·차단기 ──
UR_L, UR_W, UR_H = KH[0]; urh = lambda p: float(np.interp(UR_L.project(Point(p)) / UR_L.length, np.linspace(0, 1, len(UR_H)), UR_H))
BA, BB_ = np.array(D(1433, 148)), np.array(D(1411, 222)); BY_ = 6.4; w = Wall(BA, BB_); yb = Y(BY_); w.box('conc', -.5, w.L + .5, -1.9, 1.9, yb - .75, yb, None, 'frltbk')
for o_ in (1.75, -1.75): w.box('conc', -.5, w.L + .5, o_ - .1, o_ + .1, yb, yb + .55, None, 'frltk'); a, b_ = [BA + (BB_ - BA) * e + np.array(w.n) * o_ * S for e in (0, 1)]; fence([tuple(a), tuple(b_)], 'bfence', 1.3, None, [BY_, BY_])
for s_ in (0, w.L):                                       # 교대: 땅까지 내린 콘크리트
    p = BA + (BB_ - BA) * s_ / w.L; g_ = Y(min(float(nat(*p)[0]), urh(p))) - 1.5; w.box('cwall2', s_ - .8, s_ + .8, -1.9, 1.9, g_, yb - .7, None, 'frlk')
w.sg('gate', w.L / 2 - 4, w.L / 2 + 4, 1.92, yb - .95, yb + .75); w2 = Wall(BB_, BA); w2.sg('gate', w2.L / 2 - 4, w2.L / 2 + 4, 1.92, yb - .95, yb + .75)
def flight(a, b_, wd, h0, h1, m='wood'):                  # 떠 있는 계단 a(아래)→b(위), raw
    a, b_ = np.array(a), np.array(b_); n = max(3, int(abs(h1 - h0) / .28)); u = (b_ - a) / dist(a, b_); v = np.array((-u[1], u[0])) * wd / 2
    for i in range(n):
        p, q = a + (b_ - a) * i / n, a + (b_ - a) * (i + 1) / n; h = Y(h0 + (h1 - h0) * (i + 1) / n); quad(m, V3(p - v, h), V3(p + v, h), V3(q + v, h), V3(q - v, h)); quad(m, V3(q - v, h), V3(q + v, h), V3(p + v, h), V3(p - v, h)); d = (h1 - h0) / n / S
        quad(m, V3(p + v, h - d), V3(p - v, h - d), V3(p - v, h), V3(p + v, h)); quad(m, V3(p - v, h - d), V3(p + v, h - d), V3(p + v, h), V3(p - v, h))
        for e in (1, -1): quad('conc', V3(p + v * e, h - d - .5), V3(q + v * e, h - .5), V3(q + v * e, h), V3(p + v * e, h)); quad('conc', V3(q + v * e, h - .5), V3(p + v * e, h - d - .5), V3(p + v * e, h), V3(q + v * e, h))
    for e in (1, -1): fence([tuple(a + v * e), tuple(b_ + v * e)], 'bfence', 1.0, None, [h0, h1])
_u = (BB_ - BA) / dist(BA, BB_); _r = np.array((_u[1], -_u[0])); _r = _r if _r[0] > 0 else -_r
a = BB_ + _u * 1.0 + _r * 3.0; flight(a + _r * 13, a, 3.4, float(nat(*(a + _r * 13))[0]) + .5, BY_); a = BA - _u * 1.0 + _r * 3.0; flight(a + _r * 13, a, 3.4, float(nat(*(a + _r * 13))[0]) + .5, BY_, 'conc')
for (px, py), k in (((1404, 184), 0),):
    c = np.array(UR_L.interpolate(UR_L.project(Point(D(px, py)))).coords[0]); f = Fr(*c, 0); y_ = Y(urh(c)); booth(f, y_, '#4a4d52', '#3a3c40', .8, 1.4); barrier(f, y_, 2.4, 2.8, 1); barrier(f, y_, -2.4, 2.8, -1)
c = D(1296, 226) if I_.contains(Point(D(1296, 226))) else D(1290, 232); f = Fr(*c, 0); y_ = YG(*c); box3('gran', f, -2.4, 2.4, -.3, .3, y_ - .4, y_ + 1.7, None, 'nsewt'); a, b_ = f(2.2, -.33, 0), f(-2.2, -.33, 0); _sign0('stone', (a[0], a[2]), (b_[0], b_[2]), y_ + .15, y_ + 1.55, 0)
# ── 놀이터·정자·벤치 ──
exec(_ten[_ten.index('def pavil('):_ten.index('pavil(1572')]); exec(_ten[_ten.index('def bench('):_ten.index('def snap(')])
slide(*D(575, 732), .3); swing(*D(622, 742), .1); slide(*D(605, 722), 1.2); pavil(990, 480); bench(980, 515, .2); bench(560, 712, 0); bench(640, 712, 0)
# ── 바위: 36길 산쪽 화단, 남서길 막돌 ──
def rocks(L, n, lo, hi, cols=('#8d8b86', '#7c7a75', '#9d9b95', '#6d6b67')):
    for i in range(n):
        p = L.interpolate(R0.random(), normalized=True); a, e = R0.uniform(-1, 1), R0.uniform(-1, 1); p = (p.x + a, p.y + e)
        if HL.buffer(-.4).contains(Point(p)): r = R0.uniform(lo, hi); blob(X(p[0]), YG(*p) + r * .25, Z(p[1]), r * 1.25, r * .8, r, R0.choice(cols), True)
_ob = lambda o: max((shapely.ops.substring(R36B.line, sat(R36B, 384, 768), sat(R36B, 60, 1282)).parallel_offset(o, s) for s in ('left', 'right')), key=lambda g: HL.intersection(g).length)
rocks(_ob(10.2), 120, .5, 1.1); _L2 = _ob(11.6); [bush(p.x, p.y, R0.uniform(.5, .85), R0.choice(['#4f7a38', '#5a8a3e', '#466f32'])) for p in (_L2.interpolate(t, normalized=True) for t in np.linspace(.01, .99, 80)) if HL.buffer(-.5).contains(p)]
# ── 나무 ──
av = unary_union([foot(k, 'base').buffer(4.2) for k in BB] + [r[1].buffer(1.6) for r in REG if r[0] in ('stair', 'path', 'play', 'front', 'walk', 'pw', 'drive', 'lot', 'station', 'mono', 'sch')] + [SEN.buffer(5), OFC.buffer(4)]); T = []
def plant(poly_, n, kinds, gap, s=(.8, 1.1), y=None):
    b = poly_.bounds; k = 0; poly_ = poly_.difference(av); shapely.prepare(poly_)
    if poly_.is_empty: return
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly_, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
K_ = ['round', 'round', 'pine', 'ginkgo', 'round']; I2 = I_.buffer(-2.4)
plant(I2, 120, K_, 9, (.75, 1.1)); plant(SG_.buffer(-2), 8, ['pine', 'round'], 8, (.7, .9)); plant(HL.intersection(BX(200, 352, 540, 676)).buffer(-2), 6, ['round'], 8, (.8, 1.0))
plant(WALL_L.buffer(-1.5).intersection(HL.buffer(-2)), 26, ['round'], 9, (.7, .95)); plant(HL.buffer(-3).intersection(BX(620, 1160, 880, 1060)), 75, ['round', 'pine', 'round', 'round'], 10, (.95, 1.35)); plant(HL.buffer(-3).intersection(BX(440, 1160, 1060, 1400)), 40, ['round', 'pine', 'round'], 12, (.95, 1.3)); plant(HL.buffer(-3).difference(WALL_L.buffer(2)).intersection(BX(150, 640, 760, 1330)), 60, ['round', 'round', 'pine'], 9, (.85, 1.2))
for g_ in EW: plant(g_.buffer(-1.4), 5, ['pine'], 9, (.7, .9))
for i in range(130):
    b0 = I_.bounds; p = (R0.uniform(*b0[::2]), R0.uniform(*b0[1::2]))
    if shapely.contains_xy(I2.difference(av), *p): [bush(p[0] + R0.uniform(-2, 2), p[1] + R0.uniform(-2, 2), R0.uniform(.5, .8)) for _ in range(3)]
for px, py in ((498, 520), (738, 520), (793, 420), (948, 400), (1026, 340), (1260, 380), (1030, 590), (1226, 520), (774, 690), (965, 650), (700, 780), (590, 700), (350, 640), (800, 905), (960, 895)): shapely.contains_xy(SITE, *D(px, py)) and lamp(*D(px, py))
save(os.path.join(OUTD, 'danji.glb'), 'Sdhd')

exec(open(os.path.join(HERE, 'school.py'), encoding='utf8').read())
