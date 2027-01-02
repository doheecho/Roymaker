# 서강대 땅: 길·보도·마당·운동장·숲 바닥·계단·시설물·나무. python3 land.py 출력폴더
from kit3 import *; import layout as Y
from layout import *
from shapely import STRtree
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sogang'
# ── 바닥을 땅 격자의 세모로 잘라 얹는다: 구역 사이가 벌어지지 않는다 ──
_i, _j = np.meshgrid(np.arange(NX - 1), np.arange(NZ - 1)); _i, _j = _i.ravel(), _j.ravel(); _x, _z = X0 + G0 * _i, Z0 + G0 * _j
_TR = np.concatenate([np.stack([np.c_[_x, _z], np.c_[_x + G0, _z], np.c_[_x + G0, _z + G0]], 1), np.stack([np.c_[_x, _z], np.c_[_x + G0, _z + G0], np.c_[_x, _z + G0]], 1)]); _TP = shapely.polygons(_TR); _TT = STRtree(_TP)
def drape(m, g, dy=0., col='#ffffff', uvf=None):
    t = tsz(m); g = shapely.make_valid(g); P = []
    for q in geoms(g, .01):
        shapely.prepare(q); k = _TT.query(q, predicate='intersects'); ins = shapely.contains(q, _TP[k]); P.append(_TR[k[ins]].reshape(-1, 2))
        for h in shapely.intersection(_TP[k[~ins]], q):
            for s in geoms(h, 1e-4):
                V = np.array(s.exterior.coords)[:-1]
                if len(V) < 3: continue
                I = earcut.triangulate_float64(V, np.array([len(V)], np.uint32)) if len(s.interiors) == 0 else None
                P.append(V[I] if I is not None else np.array([list(c.exterior.coords)[:3] for c in shapely.constrained_delaunay_triangles(s).geoms])[:, :, :2].reshape(-1, 2))
    if not P: return
    P = np.vstack(P).reshape(-1, 3, 2); s = (P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 1, 1] - P[:, 0, 1]) * (P[:, 2, 0] - P[:, 0, 0]); P = P[np.abs(s) > 1e-5]; s = s[np.abs(s) > 1e-5]; P[s > 0] = P[s > 0][:, ::-1]; V = np.round(P.reshape(-1, 2), 3); V, I = np.unique(V, axis=0, return_inverse=True)
    h = TF(V[:, 0], V[:, 1]); e = .8; N = np.c_[-(TF(V[:, 0] + e, V[:, 1]) - TF(V[:, 0] - e, V[:, 1])) / (2 * e), np.ones(len(V)), -(TF(V[:, 0], V[:, 1] + e) - TF(V[:, 0], V[:, 1] - e)) / (2 * e)]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    put(m, np.c_[V[:, 0], h + dy, V[:, 1]], N, (np.array([uvf(*p) for p in V]) if uvf else V / t), np.tile(hx(col), (len(V), 1)), I.ravel())
def curb(g, dy, col='#cfcac0', against=None):                # 올린 구역 가장자리 경계석(against와 맞닿는 쪽만)
    for q in geoms(g):
        for R in [q.exterior, *q.interiors]:
            l = R.intersection(against.buffer(.15)) if against is not None else R
            for s in ([l] if l.geom_type == 'LineString' else list(getattr(l, 'geoms', []))):
                if s.geom_type != 'LineString' or s.length < .4: continue
                P = np.array(s.segmentize(3).coords); h = TF(P[:, 0], P[:, 1])
                for (a, ha), (b, hb) in zip(zip(P, h), zip(P[1:], h[1:])): both('paint', (a[0], ha - .2, a[1]), (b[0], hb - .2, b[1]), (b[0], hb + dy, b[1]), (a[0], ha + dy, a[1]), col)
rb = lambda n, e=0: rd[n].buffer(rw[n] / 2 + e, join_style=1, cap_style=2)
def sidew(n, s, w=2.4, a=0, b=1e9):                          # 길 한쪽(s = +1 오른쪽, -1 왼쪽) 보도
    l = shapely.ops.substring(rd[n], a, min(b, rd[n].length)); return l.buffer(s * (rw[n] / 2 + w), single_sided=True, join_style=1)
bl = unary_union([g for k, g in B.items() if k not in ('성당', '곤자가플라자', '경비초소')] + [CH1, CH2]); BL = bl.buffer(-.15)
ROAD = unary_union([rb(n) for n in rd if n != 'R관앞']).union(YARD_W).union(Polygon([ll(-700, 320), ll(-560, 200), ll(-600, 60), ll(-700, 100)]))
ROAD = ROAD.buffer(1.5).buffer(-1.5).intersection(SITE); LB = rb('도서관길').difference(ROAD.difference(rb('도서관길')))   # 도서관 길은 벽돌 포장
GP = unary_union([Ar['원형광장'], GATEST.buffer(.3)]); TEN, YS, FLD, CRT = Ar['테니스'], Ar['청년광장'], Ar['대운동장'], Ar['농구']
STAND = Ar['관람석']; ELL = Ar['타원'].buffer(3.4)
SW = [sidew('정문남길', -1 if 0 else 1, 2.6), sidew('정문북길', 1, 2.4), sidew('후문길', -1, 2.6, 60), sidew('본관앞', -1, 2.2), sidew('기숙사길', 1, 1.8), sidew('메리홀뒤', -1, 1.8, 60), sidew('하비에르앞', 1, 2.)]
E_ = [B[k].buffer(6.5, join_style=2) for k in ('아담샬', '리치별', '포스코', '정하상', '떼이야르', '리치과학', '기숙사A')]
used = unary_union([ROAD, BL]); Z = {}
def zone(k, g): global used; g = g.intersection(SITE).difference(used).buffer(-.01, join_style=2).buffer(.013, join_style=2); Z[k] = g; used = used.union(g); return g
Z['road'] = ROAD.difference(LB).difference(BL); used = unary_union([ROAD, BL])
zone('stair', STAIR.union(GATEST)); zone('tennis', TEN); zone('turf', YS); zone('crt', CRT); zone('fld', FLD); zone('gp', Ar['원형광장']); zone('stand', STAND); zone('church', CPLZ.union(TERR)); zone('dp', DPLZ); zone('ell', ELL.difference(Ar['타원'])); used = used.union(Ar['타원'])
zone('walk', unary_union(SW)); zone('ysr', YS.buffer(3.2, join_style=2)); zone('plaza', unary_union([PLAZA, Ar['세모광장'].buffer(2)])); zone('pvg', unary_union(E_).union(B['남덕우'].buffer(2.2)).union(B['본관'].buffer(2)).union(B['우정원'].buffer(2)).union(B['메리홀'].buffer(1.5)).union(B['곤자가'].buffer(3)).union(B['하비에르'].buffer(1.5)).union(B['도서관3'].buffer(1.5)).union(B['최양업'].buffer(3)).union(B['가브리엘'].buffer(1.2)).union(B['바오로'].buffer(3)).union(B['마태오'].buffer(1.6)).union(B['체육관'].buffer(2)).union(B['김대건'].buffer(1.5)).union(rb('R관앞')))
zone('gateyard', Polygon([ll(*p) for p in ((-2330, 1420), (-2150, 1290), (-2010, 1330), (-2000, 1490), (-2100, 1560), (-2250, 1560))]).difference(rb('정문길')))
ins = unary_union([l.buffer(1.) for l in FP]); inw = zone('path', ins.difference(WOOD)); zone('dirt', ins.intersection(WOOD)); zone('lawn', SITE.difference(WOOD.union(Polygon([ll(-1990, 2960), ll(-1100, 2990), ll(-1100, 2700), ll(-1500, 2330), ll(-1950, 2250)])))); zone('wood', SITE)
mats(); tx('roof_gr', leafy('#6f8b4a', ['#7b9953', '#62803f', '#86a45c', '#8f8a5a']), (5, 5))
im = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [(d.line((k, 0, k + 128, 128), fill='#3f8f7aff', width=5), d.line((k + 128, 0, k, 128), fill='#3f8f7aff', width=5)) for k in range(-128, 129, 32)]; tx('mesh', im, (.8, .8), alpha='MASK', two=True)
# ── 땅 네 조각(서·동·북서·북동) ──
def ground(part):
    c = lambda k: Z[k].intersection(part)
    drape('asph', c('road')); drape('pv_b', LB.intersection(SITE).difference(BL).intersection(part)); drape('pv_r', c('walk'), .1); curb(c('walk'), .1, '#cbc6bb'); drape('pv_g', c('pvg')); drape('pv_p', c('plaza')); drape('pv_g', c('gateyard')); drape('pv_g', c('path')); drape('dirt', c('dirt')); drape('lawn', c('lawn')); drape('forest', c('wood')); drape('pv_g', c('gp')); drape('track', c('ysr')); drape('pv_b', c('dp')); drape('pv_b', c('ell')); drape('brick_r', c('church').intersection(TERR.buffer(.01)), 0, '#d9a890'); drape('pv_g', c('church').difference(TERR))
def strip(l, w, y=.035, col='#f2f2ee', dash=None):           # 바닥에 그은 줄
    L = l.length; segs = [l] if not dash else [shapely.ops.substring(l, s, min(L, s + dash[0])) for s in np.arange(0, L, sum(dash))]
    for s in segs: drape('paint', s.buffer(w / 2, cap_style=2).intersection(SITE), y, col)
def zebra(n, s, w=3.2): l = rd[n]; p, q = [np.array(l.interpolate(v).coords[0]) for v in (s - .5, s + .5)]; t = q - p; t /= np.hypot(*t); c = (p + q) / 2; N = np.array((-t[1], t[0])); [drape('paint', Polygon([tuple(c + N * (k + a) + t * b) for a, b in ((-.25, -w / 2), (.25, -w / 2), (.25, w / 2), (-.25, w / 2))]).intersection(SITE), .035, '#f2f2ee') for k in np.arange(-rw[n] / 2 + .7, rw[n] / 2 - .3, 1.)]
def hump(n, s): l = rd[n]; [strip(shapely.ops.substring(l, s + k * .9, s + k * .9 + .9).buffer(rw[n] / 2 - .4, cap_style=2).centroid and shapely.ops.substring(l, s + k * .9, s + k * .9 + .9), rw[n] - .8, .05, c) for k, c in enumerate(('#e0b43c', '#f2f2ee', '#e0b43c'))]
def marks():
    for n in ('정문남길', '정문북길', '후문길', '기숙사길', '본관앞'):
        l = rd[n]; [strip(l.parallel_offset(rw[n] / 2 - .35, s).intersection(SITE.buffer(-1)) if l.parallel_offset(rw[n] / 2 - .35, s).geom_type == 'LineString' else l, .11) for s in ('left', 'right') if l.parallel_offset(rw[n] / 2 - .35, s).geom_type == 'LineString']; n in ('정문남길', '후문길') and strip(l, .11, .035, '#e0b43c' if n == '후문길' else '#f2f2ee', (3, 3))
    for n, s in (('정문남길', 120), ('정문남길', 160), ('후문길', 95), ('후문길', 230), ('후문길', 330), ('본관앞', 60), ('정문길', 36)): zebra(n, s)
    for n, s in (('정문남길', 40), ('정문남길', 142), ('후문길', 130), ('후문길', 290), ('정문북길', 60), ('정문북길', 120)): hump(n, s)
    for a, b, c, d, n in ((-95, -84, -81, -79, 5),): pass
    for o, k in ((obox(-83, -82, 9, 5, -.15), 0), (obox(*ll(2840, 1790), 13, 5.2, .45), 1), (obox(*ll(3080, 1800), 9, 5, .45), 1)): drape('bluep', o.intersection(SITE).difference(BL), .05)                                           # 장애인 주차 칸
def goal(x, z, ang, w=7.3, h=2.4, c='#f4f4f2'):
    f = Fr(x, z, ang, PADY['대운동장']); [bar(f(s * w / 2, 0, 0), f(s * w / 2, 0, h), .12, c) for s in (-1, 1)]; bar(f(-w / 2, 0, h), f(w / 2, 0, h), .12, c); [bar(f(s * w / 2, 0, h), f(s * w / 2, 2, 0), .06, c) for s in (-1, 1)]; bar(f(-w / 2, 2, 0), f(w / 2, 2, 0), .06, c); both('mesh', f(-w / 2, 2, 0), f(w / 2, 2, 0), f(w / 2, .2, h), f(-w / 2, .2, h), '#e8ece9')
def lines(o, a, b, ang, y, L, col='#f2f2ee', w=.12):         # 경기장 선: 로컬 선분·원 목록
    f = lambda p: (o[0] + p[0] * cos(ang) - p[1] * sin(ang), o[1] + p[0] * sin(ang) + p[1] * cos(ang))
    for q in L: g = LineString([f(p) for p in q]).buffer(w / 2, cap_style=3); flat('paint', g, y, col)
rc = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)]; cr = lambda r, x=0, z=0, a=0, b=2 * pi, n=30: [(x + r * cos(t), z + r * sin(t)) for t in np.linspace(a, b, n)]
def fence(P, h, gate=()):                                    # 초록 철망
    l = LineString(P)
    for a, b in gate: l = l.difference(Point(a, b).buffer(3.4))
    for s in ([l] if l.geom_type == 'LineString' else l.geoms):
        Q = resample(list(s.coords), 3.2) if s.length < 8 else [s.interpolate(v).coords[0] for v in np.linspace(0, s.length, max(2, round(s.length / 3.2)) + 1)]
        for p in Q: y = tf(*p); bar(A(p[0], y - .3, p[1]), A(p[0], y + h, p[1]), .09, '#2f7f6c', n=4)
        for a, b in zip(Q, Q[1:]): ya, yb = tf(*a), tf(*b); L = dist(a, b); both('mesh', (a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], yb + h, b[1]), (a[0], ya + h, a[1]), uv=((0, h / .8), (L / .8, h / .8), (L / .8, 0), (0, 0))) if 0 else quad('mesh', (a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], yb + h, b[1]), (a[0], ya + h, a[1]), '#ffffff', ((0, h / .8), (L / .8, h / .8), (L / .8, 0), (0, 0))); bar(A(a[0], ya + h, a[1]), A(b[0], yb + h, b[1]), .06, '#2f7f6c', n=3)
def lamp(x, z, h=4.6, k=0):
    y = tf(x, z); cyl(x, z, y - .2, y + .7, .14, .1, 6, '#6f7476'); cyl(x, z, y + .7, y + h, .07, .06, 6, '#6f7476', cap=False); cyl(x, z, y + h - .5, y + h - .1, .1, .17, 8, '#f6efd8', 'lamp'); cyl(x, z, y + h - .1, y + h + .15, .48, .1, 10, '#7a7f80')
def mast(x, z, h=15):
    y = tf(x, z); cyl(x, z, y - .3, y + h, .2, .11, 6, '#b9bec0'); f = Fr(x, z, -.25, y + h); box('paint', f, -1.6, 1.6, -.15, .15, 0, .1, '#8f9597', 'nsewtb'); [box('lamp', f, a - .3, a + .3, -.35, .1, -.45 * k - .4, -.45 * k - .05, '#f1f3ef', 'nsewtb') for a in (-1.2, -.4, .4, 1.2) for k in (0, 1)]
def bench(x, z, ang): f = Fr(x, z, ang, tf(x, z)); box('wood', f, -.9, .9, -.22, .22, .4, .47); [box('conc', f, s - .12, s + .12, -.2, .2, -.1, .4) for s in (-.65, .65)]
def pot(x, z, r=.75): y = tf(x, z); cyl(x, z, y, y + .42, r * .6, r, 10, '#4e3a30', cap=False); cyl(x, z, y + .3, y + .34, r * .9, r * .9, 10, '#5b4a38'); bar(A(x, y + .3, z), A(x + .2, y + 1., z + .1), .12, '#6b5a49'); blob(x + .2, y + 1.25, z + .1, .75, .45, .7, '#4f7a3c')
def seal(g, y, m='conc', col='#d6d2c8'):                     # 평평한 구역 가장자리와 비탈 사이 틈: 낮은 옹벽
    for q in geoms(g):
        P = list(q.exterior.segmentize(3).coords); h = TF(*np.array(P).T)
        for a, b, ha, hb in zip(P, P[1:], h, h[1:]): (abs(ha - y) > .015 or abs(hb - y) > .015) and both(m, (a[0], min(ha, y) - .25, a[1]), (b[0], min(hb, y) - .25, b[1]), (b[0], max(hb, y), b[1]), (a[0], max(ha, y), a[1]), col)
def sport():
    y = PADY['대운동장']; [seal(Z[k], y) for k in ('fld', 'crt', 'stand')]; seal(Z['tennis'], PADY['테니스']); seal(Z['turf'], PADY['청년광장'] + .05)
    y = PADY['대운동장']; S0_ = Ar['축구']; q = np.array(S0_.exterior.coords)[:4]; c = q.mean(0); g = Z['fld'].buffer(-3.2); a = atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]); Lx, Lz = dist(q[0], q[1]) / 2, dist(q[1], q[2]) / 2; n = 14                  # 인조잔디 줄무늬
    f = lambda u, v: (c[0] + u * cos(a) - v * sin(a), c[1] + u * sin(a) + v * cos(a))
    st_ = unary_union([Polygon([f(-Lx + 2 * Lx * i / n, -Lz), f(-Lx + 2 * Lx * (i + 1) / n, -Lz), f(-Lx + 2 * Lx * (i + 1) / n, Lz), f(-Lx + 2 * Lx * i / n, Lz)]) for i in range(0, n, 2)]).intersection(g); bx_ = ll(1005, 1050); cy_ = unary_union([Point(bx_).buffer(3.6), Point(ll(1085, 975)).buffer(2.4)]).intersection(g); flat('track', Z['fld'].difference(g), y); flat('turf', st_.difference(cy_), y); flat('turf2', g.difference(st_).difference(cy_), y); flat('clay', cy_, y)
    lines(c, 0, 0, a, y + .05, [rc(-Lx + 1, -Lz + 1, Lx - 1, Lz - 1), [(0, -Lz + 1), (0, Lz - 1)], cr(8), rc(-Lx + 1, -14, -Lx + 13, 14), rc(Lx - 13, -14, Lx - 1, 14), rc(-Lx + 1, -6.5, -Lx + 5, 6.5), rc(Lx - 5, -6.5, Lx - 1, 6.5)]); goal(*f(-Lx + .6, 0), a + pi / 2); goal(*f(Lx - .6, 0), a - pi / 2)
    k = np.array(CRT.exterior.coords)[:4]; flat('ct_s', CRT, y + .02); cc = k.mean(0); a2 = atan2(k[1][1] - k[0][1], k[1][0] - k[0][0]); l1, l2 = dist(k[0], k[1]) / 2, dist(k[1], k[2]) / 2; F2 = lambda u, v: (cc[0] + u * cos(a2) - v * sin(a2), cc[1] + u * sin(a2) + v * cos(a2))
    [flat('track', Polygon([F2(u0, v0), F2(u1, v0), F2(u1, v1), F2(u0, v1)]), y + .04, '#e0806c') for u0, u1, v0, v1 in ((-l1 + 2, -l1 + 7.8, -2.5, 2.5), (l1 - 7.8, l1 - 2, -2.5, 2.5), (-3, 3, -1.4, 1.4), (-1.4, 1.4, -l2 + 1, l2 - 1))]; lines(cc, 0, 0, a2, y + .06, [rc(-l1 + 1.6, -l2 + 1, l1 - 1.6, l2 - 1), [(0, -l2 + 1), (0, l2 - 1)], cr(1.8), rc(-l1 + 1.6, -2.5, -l1 + 7.8, 2.5), rc(l1 - 7.8, -2.5, l1 - 1.6, 2.5), cr(6.2, -l1 + 3, 0, -pi / 2, pi / 2), cr(6.2, l1 - 3, 0, pi / 2, 3 * pi / 2)], w=.08)
    for s in (-1, 1):                                        # 농구대
        p = F2(s * (l1 - .6), 0); d = np.array(F2(s * (l1 - 2.2), 0)) - p; bar(A(p[0], y, p[1]), A(p[0], y + 3.2, p[1]), .2, '#3f6f9a'); e = p + d; bar(A(p[0], y + 3.2, p[1]), A(e[0], y + 3.35, e[1]), .12, '#3f6f9a'); w = W_(e + np.array((d[1], -d[0])) / np.hypot(*d) * .9 * -1, e + np.array((d[1], -d[0])) / np.hypot(*d) * .9); wbox('paint', w, 0, w.L, y + 2.9, y + 3.95, -.04, .04, '#f6f7f7', 'fudlr'); wq('paint', W_(w.b, w.a), 0, w.L, y + 2.9, y + 3.95, .05, '#f6f7f7'); r = e + d / np.hypot(*d) * .45; cyl(r[0], r[1], y + 3.03, y + 3.07, .24, .24, 10, '#e0622c', cap=False)
    yt = PADY['테니스']; k = np.array(TEN.exterior.coords)[:-1]; a3 = atan2(*(np.array(ll(-1465, 1040)) - np.array(ll(-1853, 956)))[::-1]); o = np.array(ll(-1853, 956)); ux, uz = np.array((cos(a3), sin(a3))), np.array((-sin(a3), cos(a3))); CTS = []
    G3 = lambda u, v: tuple(o + ux * u + uz * v); W3 = dist(ll(-1853, 956), ll(-1307, 1071)); cl = Polygon([G3(8, 42.5), G3(W3 - 1, 42.5), G3(W3 - 1, 78), G3(21, 78)]).intersection(TEN.buffer(-1)); flat('clay', cl, yt); CTS.append(cl)
    for i in range(3):                                       # 테니스장 세 면 + 아래 흙 코트 둘
        cx = W3 * (i + .5) / 3 + 1; q = Polygon([G3(cx - 5.5, 5), G3(cx + 5.5, 5), G3(cx + 5.5, 28.8), G3(cx - 5.5, 28.8)]); CTS.append(q); flat('ct_b', q.intersection(TEN), yt); P0 = G3(cx, 16.9); lines(P0, 0, 0, a3, yt + .05, [rc(-5.48, -11.9, 5.48, 11.9), rc(-4.1, -11.9, 4.1, 11.9), rc(-4.1, -6.4, 4.1, 6.4), [(0, -6.4), (0, 6.4)]], w=.07); e0, e1 = G3(cx - 6, 16.9), G3(cx + 6, 16.9); [bar(A(p[0], yt, p[1]), A(p[0], yt + 1.07, p[1]), .08, '#33383a') for p in (e0, e1)]; both('mesh', (e0[0], yt + .05, e0[1]), (e1[0], yt + .05, e1[1]), (e1[0], yt + 1., e1[1]), (e0[0], yt + 1., e0[1]), '#dfe5e2'); bar(A(e0[0], yt + 1.02, e0[1]), A(e1[0], yt + 1.02, e1[1]), .06, '#f4f4f2')
    for i in range(2):
        cx = 21 + (W3 - 22) * (i + .5) / 2; P0 = G3(cx, 60); lines(P0, 0, 0, a3, yt + .05, [rc(-5.48, -11.9, 5.48, 11.9), rc(-4.1, -6.4, 4.1, 6.4), [(0, -6.4), (0, 6.4)]], w=.07); e0, e1 = G3(cx - 6, 60), G3(cx + 6, 60); both('mesh', (e0[0], yt + .05, e0[1]), (e1[0], yt + .05, e1[1]), (e1[0], yt + 1., e1[1]), (e0[0], yt + 1., e0[1]), '#dfe5e2')
    flat('ct_g', Z['tennis'].difference(unary_union(CTS)), yt); fence(list(TEN.buffer(.4, join_style=2).exterior.coords), 3.2, [ll(-1400, 1060), ll(-1090, 420)]); [mast(*p) for p in (ll(-1420, 900), ll(-1660, 700), ll(-1180, 480))]
    ys = PADY['청년광장']; flat('turf', Z['turf'], ys + .05); c4 = YS.centroid
    fl = FIELD.union(COURTB).buffer(.6); gt = [ll(1700, 480), ll(620, 690), ll(1000, 210), ll(1880, 940), ll(2070, 560)]; fl = LineString(list(fl.exterior.coords)).difference(STAND.buffer(4)); fl = shapely.line_merge(fl) if fl.geom_type != 'LineString' else fl; [fence(list(q.coords), 3.4, gt) for q in ([fl] if fl.geom_type == 'LineString' else fl.geoms) if q.length > 4]
    l = LineString(pts("559,743 881,1070 966,1112 1043,1134 1115,1145 1197,1141 1667,1025")); n = 9; base = Z['stand']      # 관람석
    for i in range(n):
        q = base.intersection(l.buffer((i + 1) * 1.35).difference(l.buffer(i * 1.35))) if i < n - 1 else base.difference(l.buffer(i * 1.35)); yy = y + .45 * (i + 1); flat('conc', q, yy)
        for h in geoms(q):
            for R in (h.exterior,):
                P = list(R.coords)
                for a_, b_ in zip(P, P[1:]): dist(a_, b_) > .05 and both('conc', (a_[0], yy - .46 if l.distance(Point((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)) < i * 1.35 + .1 else y - 1, a_[1]), (b_[0], yy - .46 if l.distance(Point((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)) < i * 1.35 + .1 else y - 1, b_[1]), (b_[0], yy, b_[1]), (a_[0], yy, a_[1]), '#d6d2c8')
def things():
    c = np.array(Ar['원형광장'].centroid.coords[0]) * 0 + np.array(ll(-1414, 1452)); y = PADY['원형광장'] + .03                     # 알바트로스탑: 세 면이 안으로 접힌 뾰족탑
    for r, h in ((3.6, .18), (3., .36), (2.4, .54)): cyl(c[0], c[1], y - .1, y + h, r, r, 24, '#d3ccbf', 'conc')
    T = A(c[0], y + 12., c[1]); b = [A(c[0] + 1.75 * cos(t), y + .54, c[1] + 1.75 * sin(t)) for t in np.arange(3) * 2 * pi / 3 + .9]; m = [A(c[0] - .42 * cos(t), y + .54, c[1] - .42 * sin(t)) for t in np.arange(3) * 2 * pi / 3 + .9]
    for i in range(3): p, q, k = b[i], b[(i + 1) % 3], m[(i + 2) % 3]; [(tri('stone_w', u, v, T, '#f6f4ef'), tri('stone_w', v, u, T, '#f6f4ef')) for u, v in ((p, k), (k, q))]
    for s in (STAIR, GATEST): pass
    steps(Z['stair'].intersection(STAIR), STA, STB, YDY, CHY, 'conc_g', rise=.17); q = Y._RAMP[1]; steps(Z['stair'].intersection(GATEST), q[1], q[2], q[3], q[4], 'conc_g')
    d = np.array(STB) - np.array(STA); L = np.hypot(*d); t = d / L; nrm = np.array((-t[1], t[0]))                                     # 계단 난간
    for o in (-7.5, 0, 6.5): P = [np.array(STA) + t * s + nrm * o for s in np.linspace(1, L - 1, 7)]; P = [p for p in P if STAIR.contains(Point(p))]; len(P) > 1 and rail([(p[0], YDY + (CHY - YDY) * ((p - np.array(STA)) @ t) / L, p[1]) for p in P], 1., '#3e8fa8', 2.4, 2)
    [pot(*ll(a, b_)) for a, b_ in ((-1900, 1500), (-1890, 1540), (-1880, 1580), (-1905, 1460), (-1920, 1420))]; [pot(*(np.array(rd['본관앞'].interpolate(s).coords[0]) + np.array((-1.3, -5.2)))) for s in (30, 42, 54)]; [pot(*ll(4020 + i * 7, 850 - i * 14)) for i in range(0, 2)]
    for n, st, s in (('정문남길', 26, -1), ('정문북길', 30, 1), ('후문길', 28, 1), ('도서관길', 30, -1), ('본관앞', 24, 1), ('기숙사길', 30, -1), ('메리홀뒤', 34, 1)):
        l = rd[n]
        for v in np.arange(9, l.length - 6, st): p, q = np.array(l.interpolate(v).coords[0]), np.array(l.interpolate(v + .5).coords[0]); u = (q - p) / .5; r = p + np.array((-u[1], u[0])) * s * (rw[n] / 2 + .8); SITE.contains(Point(r)) and not bl.buffer(1).contains(Point(r)) and not ROAD.contains(Point(r)) and lamp(*r)
    sm = Ar['세모광장']; cs = np.array(sm.centroid.coords[0]); a = -.26; [lamp(cs[0] + u * cos(a) - v * sin(a), cs[1] + u * sin(a) + v * cos(a), 4.) for u in (-18, 20) for v in (-12, 6, 22)]
    for i, (u, v) in enumerate([(u, v) for v in (-8, 2, 12, 20) for u in (-6, 4)]):                                                   # 광장의 지붕 달린 쉼터와 벤치
        x, z = cs[0] + u * cos(a) - v * sin(a), cs[1] + u * sin(a) + v * cos(a); y = tf(x, z)
        if i < 6: f = Fr(x, z, a, y); [bar(f(s, e, 0), f(s, e, 2.5), .1, '#dfe3e4') for s in (-2.4, 2.4) for e in (-.9, .9)]; box('clear', f, -2.8, 2.8, -1.3, 1.3, 2.5, 2.56, '#cfe3e6', 'tb'); [box('paint', f, -2.8, 2.8, e - .06, e + .06, 2.42, 2.52, '#dfe3e4', 'nsewtb') for e in (-1.3, 0, 1.3)]; bench(x, z, a)
        else: bench(x, z, a)
    for p, an in ((ll(-1200, 1420), 1.2), (ll(-1255, 1560), 2.2), (ll(-1420, 1300), .1), (ll(-1060, 1420), 1.3), (ll(-300, 1290), 1.2), (ll(700, 1560), -.2), (ll(1130, 1330), .2), (ll(900, 1410), 0)): bench(*p, an)
    bx_ = ll(820, 1690); y = tf(*bx_); f = Fr(*bx_, 0, y); box('conc', f, -.7, .7, -.7, .7, -.3, 1.6, '#e2ddd2'); cyl(*bx_, y + 1.6, y + 3.1, .42, .22, 8, '#f0eee8'); blob(bx_[0], y + 3.35, bx_[1], .24, .3, .24, '#f0eee8', 'paint')   # 도서관 언덕 성상(간략)
    def board(p, an, w, h, col, txt=None, y0=.9, th=.5, bc='#3c4246', sub=None):                                                      # 안내판
        f = Fr(*p, an, tf(*p)); [bar(f(s * w / 2, 0, -.2), f(s * w / 2, 0, y0 + h), .09, bc) for s in (-1, 1)]; box('paint', f, -w / 2, w / 2, -.05, .05, y0, y0 + h, col, 'nsewtb')
        if txt: [text3(txt, lambda q, v, g=s: (f(g * q, g * .06, y0 + h / 2 - th * .38 + v), f(g, 0, 0) * 0 + A(-sin(an) * g, 0, cos(an) * g)), th, .02, '#ffffff', '#dddddd', 'paint', KR, .02, .76) for s in (1, -1)]
    board(ll(-520, 1812), -1.25, 1.9, .55, '#2f62ae', '정문방향', .9, .3); board(ll(-2010, 1300), -.9, 3.2, 1.9, '#33536b', None, .8); board(ll(4040, 690), .9, 3., 1.8, '#33536b', None, .8); board(ll(2240, 505), -.26, 5., 1.5, '#2b2f31', None, .8)
    for p, n_, an in ((ll(-360, 1800), 5, -1.), (ll(2240, 1385), 7, .5), (ll(3250, 1800), 5, .5), (ll(560, 1380), 8, .7), (ll(2440, 480), 7, -.26)):           # 자전거
        for i in range(n_):
            f = Fr(p[0] + i * .75 * cos(an), p[1] + i * .75 * sin(an), an + 1.57, tf(p[0] + i * .75 * cos(an), p[1] + i * .75 * sin(an))); cc = rq.choice(['#3c6fb0', '#c94a3a', '#3f9b62', '#e0b43c', '#44484b'])
            for s in (-.52, .52): P = [f(s + .33 * cos(t), 0, .34 + .33 * sin(t)) for t in np.linspace(0, 2 * pi, 9)]; [bar(a_, b_, .05, '#2b2d2f', n=3) for a_, b_ in zip(P, P[1:])]
            [bar(f(*a_), f(*b_), .05, cc, n=3) for a_, b_ in (((-.52, 0, .34), (-.15, 0, .8)), ((-.15, 0, .8), (.4, 0, .78)), ((.4, 0, .78), (-.05, 0, .32)), ((-.05, 0, .32), (-.15, 0, .95)), ((.52, 0, .34), (.38, 0, 1.)), ((.38, -.25, 1.), (.38, .25, 1.)), ((-.05, 0, .32), (-.52, 0, .34)))]
    for n, s0, s1, s in (('도서관길', 150, 190, -1),): [cyl(*(p := np.array(rd[n].interpolate(v).coords[0]) + np.array((0, -2.9))), tf(*p) - .1, tf(*p) + .85, .07, .07, 6, '#e0c33c') for v in np.arange(s0, s1, 4)]
    fr = SITE.exterior                                       # 울타리: 서강대길·백범로 쪽(문·계단은 비운다)
    op = [Point(ll(*p)).buffer(r) for p, r in (((-2300, 1560), 24), ((-2160, 1290), 16), ((-957, -446), 9), ((-1160, -450), 14), ((-1462, 8), 14), ((1092, -357), 7), ((1833, -210), 7), ((2738, -30), 12), ((4100, 800), 26), ((330, -440), 20), ((3640, 180), 14), ((2000, -120), 6))]
    for L_ in (LineString(BB).buffer(22), LineString(SGD).buffer(14), LineString(DH).buffer(13)):
        g = fr.intersection(L_).difference(unary_union(op))
        for s in ([g] if g.geom_type == 'LineString' else g.geoms):
            if s.length < 4: continue
            P = [s.interpolate(v).coords[0] for v in np.linspace(0, s.length, max(2, round(s.length / 2.5)) + 1)]
            for a_, b_ in zip(P, P[1:]):
                ya, yb = tf(*a_), tf(*b_); e = np.array((b_[0] - a_[0], b_[1] - a_[1])); e /= np.hypot(*e); N_ = np.array((e[1], -e[0])); c_2 = np.array(a_) + N_ * .8; N_ = N_ if SITE.contains(Point(c_2)) else -N_; i1, i2 = np.array(a_) + N_ * .35, np.array(b_) + N_ * .35
                both('stone_g', (a_[0], ya - .6, a_[1]), (b_[0], yb - .6, b_[1]), (b_[0], yb + .7, b_[1]), (a_[0], ya + .7, a_[1]), '#d9d4c8'); both('conc', (i1[0], ya - .2, i1[1]), (i2[0], yb - .2, i2[1]), (i2[0], yb + .7, i2[1]), (i1[0], ya + .7, i1[1])); both('conc', (a_[0], ya + .7, a_[1]), (b_[0], yb + .7, b_[1]), (i2[0], yb + .7, i2[1]), (i1[0], ya + .7, i1[1]))
                m1, m2 = (np.array(a_) + i1) / 2, (np.array(b_) + i2) / 2; bar(A(m1[0], ya + .6, m1[1]), A(m1[0], ya + 1.75, m1[1]), .08, '#2f7f6c'); [bar(A(m1[0], ya + h, m1[1]), A(m2[0], yb + h, m2[1]), .06, '#2f7f6c') for h in (1.05, 1.4, 1.72)]
def plants():                                                # 나무: 약 9m 간격, 길·건물·입구는 비운다
    r = random.Random(11); no = unary_union([bl.buffer(3.6), ROAD.buffer(1.5), LB.buffer(1), Z['walk'].buffer(.3), TEN.buffer(2), FIELD.buffer(1.6), COURTB.buffer(1.5), YS.buffer(3.8), Ar['원형광장'].buffer(1.2), STAIR.buffer(1.5), GATEST.buffer(3), CPLZ.buffer(1), TERR, STAND.buffer(.5), DPLZ.buffer(7), Ar['타원'].buffer(4.5), Z['gateyard'], ins.buffer(.8), Point(BELL).buffer(5), B['경비초소'].buffer(9), rb('R관앞'), SITE.exterior.buffer(1.6), *[Point(ll(*p)).buffer(q) for p, q in (((30, 1260), 13), ((1690, 130), 9), ((-120, 820), 9), ((-2160, 1400), 16), ((-1900, 1510), 12), ((-960, 2620), 8), ((-1000, 830), 8), ((3330, 800), 9), ((2960, 500), 9))]]); shapely.prepare(no); ok = SITE.difference(no); shapely.prepare(ok)
    cell = {}; T = []; W = WOOD.buffer(-1); shapely.prepare(W); pz = Ar['세모광장'].buffer(3); shapely.prepare(pz)
    for _ in range(60000):
        x, z = r.uniform(bx[0], bx[2]), r.uniform(bx[1], bx[3]); p = Point(x, z)
        if not ok.contains(p): continue
        w = W.contains(p); g = 10.2 if w else 8.8; i, j = int(x // 10.2), int(z // 10.2)
        if any(hypot(x - a, z - b) < g for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in cell.get((i + u, j + v), ())): continue
        cell.setdefault((i, j), []).append((x, z)); T.append((x, z, w, pz.contains(p)))
    gz_ = LineString(BB); k2 = {0: [], 1: []}
    for x, z, w, pl_ in T:
        q = r.random()
        if w: k, s = ('round', 1.25) if q < .74 else (('pine', 1.15) if q < .95 else ('maple', 1.15))
        elif pl_: k, s = ('maple', .8) if q < .25 else ('round', .8)
        elif gz_.distance(Point(x, z)) < 28: k, s = ('ginkgo', 1.) if q < .45 else (('meta', 1.) if q < .8 else ('pine', 1.))
        else: k, s = ('round', 1.) if q < .46 else (('pine', .95) if q < .72 else (('maple', .9) if q < .8 else ('ginkgo', .95) if q < .94 else ('meta', .95)))
        k2[int(x > 30)].append((x, z, k, s))
    print('나무', len(T), {k: sum(1 for v in k2.values() for t in v if t[2] == k) for k in ('round', 'maple', 'ginkgo', 'pine', 'meta')}); return k2, ok
def shrubs(part):                                            # 낮은 관목: 길가와 건물 앞
    r = random.Random(3); lw = Z['lawn'].intersection(part); ln = unary_union([ROAD.buffer(1.6).exterior if ROAD.buffer(1.6).geom_type == 'Polygon' else ROAD.buffer(1.6).boundary, bl.buffer(1.9).boundary]); v = 0
    for s in (ln.geoms if hasattr(ln, 'geoms') else [ln]):
        while v < s.length:
            p = s.interpolate(v); v += r.uniform(1.6, 3.4) if r.random() < .8 else 9
            if lw.contains(p) and not ins.buffer(1).contains(p): bush(p.x, p.y, r.uniform(.55, .95), None, tf(p.x, p.y))
        v = 0
if __name__ == '__main__':
    os.makedirs(out, exist_ok=True); J = {}; XM = 30; PT = dict(서쪽=sbox(-400, -95, XM, 300), 동쪽=sbox(XM, -75, 400, 300)); PT['북서쪽'] = sbox(-400, -500, XM, -95); PT['북동쪽'] = sbox(XM, -500, 400, -75)
    def emit(n, title): P = np.concatenate([p for s in M_.values() for p in s[0]]); c = [round(float((P[:, k].min() + P[:, k].max()) / 2), 2) for k in (0, 2)]; J[n] = dict(title=title, c=c, y=[round(float(P[:, 1].min()), 2), round(float(P[:, 1].max()), 2)]); J[n]['tri'] = fin(f'{out}/{n}.glb', n, (c[0], 0, c[1]))
    for n, p in PT.items(): ground(p.intersection(SITE)); n in ('서쪽', '동쪽') and shrubs(p); emit(f'땅_{n}', f'서강대 땅 {n}')
    marks(); sport(); emit('운동장', '서강대 운동장과 길 표시'); things(); emit('시설', '서강대 시설물')
    T, _ = plants()
    for i, v in T.items(): [tree5(x, z, k, s, tf(x, z)) for x, z, k, s in v]; emit(f'나무_{"서동"[i]}', f'서강대 나무 {i + 1}')
    json.dump(J, open(os.path.join(HERE, 'land.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
