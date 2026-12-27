# 대현산장미원·독서당공원 — 산책로·장미 화단·막구조 지붕·장미 아치·정자·화장실·나무. 자리는 카카오맵 스카이뷰에서 읽은 raw
_gh = kit.gh; kit.gh = lambda x, y: float(outer(x, y)[0]); g_ = lambda x, z: Y(kit.gh(x, z)); LS = LineString
def smooth(P): 
    P = [np.array(p, float) for p in P]
    if len(P) < 3: return LS(P)
    m = [P[0]] + [(P[i] + P[i + 1]) / 2 for i in range(1, len(P) - 2)] + [P[-1]]; return LS(np.vstack([bez(m[i], m[i + 1], P[i + 1], 8)[(i > 0):] for i in range(len(m) - 1)]))
def ring(c, rx, rz, a0=0, a1=360, n=24): return LS([(c[0] + rx * cos(radians(a0 + (a1 - a0) * i / n)), c[1] + rz * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)])
def rq(m, a, b, c, d, uv): quad(m, d, c, b, a, tuple(uv)[::-1])
def hedge(line, off, w, h, tex, step=2.6):               # 장미 화단 띠: 앞뒤·윗면
    P = np.array(along(line, step)); T_ = np.gradient(P, axis=0); T_ /= np.hypot(*T_.T)[:, None]; N = np.c_[-T_[:, 1], T_[:, 0]]; A, B = P + N * (off - w / 2), P + N * (off + w / 2); ha, hb = outer(*A.T), outer(*B.T); u = 0; t = TX[tex][1][0]
    for i in range(len(P) - 1):
        d = dist(P[i], P[i + 1]) / S; a, b, c, e = A[i], A[i + 1], B[i + 1], B[i]; ya, yb, yc, ye = Y(ha[i]), Y(ha[i + 1]), Y(hb[i + 1]), Y(hb[i]); W_ = w / S
        rq(tex, V3(a, ya + h), V3(b, yb + h), V3(c, yc + h), V3(e, ye + h), ((u / t, 0), ((u + d) / t, 0), ((u + d) / t, W_ / t), (u / t, W_ / t)))
        rq(tex, V3(b, yb - .1), V3(a, ya - .1), V3(a, ya + h), V3(b, yb + h), (((u + d) / t, h / t), (u / t, h / t), (u / t, 0), ((u + d) / t, 0))); rq(tex, V3(e, ye - .1), V3(c, yc - .1), V3(c, yc + h), V3(e, ye + h), ((u / t, h / t), ((u + d) / t, h / t), ((u + d) / t, 0), (u / t, 0)))
        if i in (0, len(P) - 2): j = 0 if i == 0 else i + 1; q = [(A[j], Y(ha[j])), (B[j], Y(hb[j]))]; q = q if i == 0 else q[::-1]; rq(tex, V3(q[0][0], q[0][1] - .1), V3(q[1][0], q[1][1] - .1), V3(q[1][0], q[1][1] + h), V3(q[0][0], q[0][1] + h), ((0, h / t), (W_ / t, h / t), (W_ / t, 0), (0, 0)))
        u += d
def bench(x, z, a):
    f = Fr(x, z, a); y = g_(x, z)
    for u in (-.75, .75): box3('paint', f, u - .06, u + .06, -.2, .25, y - .1, y + .42, '#4a4d4f')
    box3('paint', f, -.95, .95, -.25, .25, y + .42, y + .5, '#8a5a36'); box3('paint', f, -.95, .95, .24, .3, y + .6, y + .95, '#8a5a36')
def arch_(x, z, a, c1='#e77f9c'):                       # 장미 아치
    y = g_(x, z)
    for i in range(13): t = pi * i / 12; r = 1.7; q = (x + cos(a) * cos(t) * r * S, z - sin(a) * cos(t) * r * S); blob(X(q[0]), y + (1.3 + sin(t) * 1.6), Z(q[1]), .42, .46, .42, c1 if i % 3 else '#5f8a3c', True)
    for s_ in (-1, 1): q = (x + s_ * cos(a) * 1.7 * S, z - s_ * sin(a) * 1.7 * S); [blob(X(q[0]), y + v, Z(q[1]), .36, .4, .36, '#5f8a3c', True) for v in (.35, .85)]
    for s_ in (-1, 1): q = (x + s_ * cos(a) * 1.7 * S, z - s_ * sin(a) * 1.7 * S); cyl('paint', X(q[0]), Z(q[1]), y - .2, y + 1.5, .07, n=5, col='#ddd8cc', cap=False)
def post(x, z, k, ang, w=2.4, h=.65, col='#5a3d26'):    # 나무 안내판
    f = Fr(x, z, ang); y = g_(x, z); [box3('paint', f, u - .07, u + .07, -.07, .07, y - .2, y + 1.7, col) for u in (-w / 2, w / 2)]; P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2]); box3('paint', f, -w / 2, w / 2, -.05, .05, y + .85, y + .85 + h, col); sign(k, P(-w / 2, .05), P(w / 2, .05), y + .85, y + .85 + h, .02); sign(k, P(w / 2, -.05), P(-w / 2, -.05), y + .85, y + .85 + h, .02)
TR = []
def grove(poly, n, kinds, gap, no, s=(.85, 1.15)):
    b = poly.bounds; q = poly.difference(no); shapely.prepare(q); k = 0
    for _ in range(n * 60):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(q, *p) or any(dist(p, t) < gap for t in TR): continue
        TR.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
def shift_save(path, c, root):                           # 모델 원점을 공원 가운데로
    dx, dy, dz = X(c[0]), g_(*c), Z(c[1])
    for s_ in G.values(): s_[0][:] = [(p[0] - dx, p[1] - dy, p[2] - dz) for p in s_[0]]
    save(path, root); print(path, sum(len(s_[4]) // 3 for s_ in G.values()))
RB = unary_union([r.line.buffer(r.w / 2 + r.sw + 1) for r in ROADS2 + ROADS])
# ── 대현산장미원 ──
Pr = [([(601, 438), (610, 444), (620, 458), (630, 468), (642, 469), (651, 469)], 2.6), ([(599, 482), (610, 482), (624, 481), (636, 481)], 3), (ring((640, 506), 19, 21, -100, 175, 30), 3.2), (ring((640, 506), 9.5, 11, 60, 170, 14), 2), ([(646, 497), (650, 505), (658, 512)], 2), ([(657, 487), (664, 494), (674, 502), (676, 514), (677, 528), (684, 543)], 2.4), ([(656, 520), (664, 530), (672, 540), (677, 547)], 2.6), (ring((684, 556), 10.5, 11, 0, 360, 30), 2.4), ([(684, 545), (684, 567)], 1.8), ([(673.5, 556), (694.5, 556)], 1.8), ([(659, 512), (676, 514)], 2)]
Pr = [(smooth(p) if isinstance(p, list) and len(p) > 2 else LS(p) if isinstance(p, list) else p, w) for p, w in Pr]; walk_ = unary_union([p.buffer(w / 2 + .4) for p, w in Pr]); TENT = [np.array(p) for p in ((638.6, 488.4), (645.6, 501), (627.6, 515.4), (621, 501.6))]; tp = Polygon(TENT)
for i, (p, w) in enumerate(Pr): strip('path', p, w, .09 + i * .004)
strip('path', LS([TENT[0] * .5 + TENT[3] * .5, TENT[1] * .5 + TENT[2] * .5]), 15.5, .06)
for i, (l, off, tx) in enumerate([(Pr[2][0], 4.0, 'rose1'), (Pr[2][0], -4.0, 'rose3'), (Pr[7][0], -3.2, 'rose1'), (Pr[7][0], 3.4, 'rose2'), (Pr[5][0], 3, 'rose3'), (Pr[5][0], -3, 'rose2'), (Pr[6][0], 3.1, 'rose1'), (Pr[6][0], -3.1, 'rose3'), (Pr[0][0], 3, 'rose2'), (Pr[1][0], -3.2, 'rose1')] + [(LS([(609, 452 + k * 4.4), (614 + k * 3.6, 452 + k * 4.4)]), 0, ('rose1', 'rose2', 'rose3')[k % 3]) for k in range(6)] + [(ring((684, 556), 5, 5.4, a + 14, a + 76, 6), 0, ('rose1', 'rose3', 'rose2', 'rose3')[a // 90]) for a in (0, 90, 180, 270)]):
    q = l.parallel_offset(abs(off), 'left' if off > 0 else 'right') if off else l
    q = q.difference(unary_union([walk_, tp.buffer(1), RB])) ; [hedge(g, 0, 2.6, .72, tx) for g in (q.geoms if hasattr(q, 'geoms') else [q]) if g.length > 5]
hy = [7.2, 4.6, 7.2, 4.6]; y0 = max(g_(*p) for p in TENT); N_ = 10; M_ = lambda u, v: (lambda p, h: V3(p, y0 + h - .5 * sin(pi * u) * sin(pi * v)))((TENT[0] * (1 - u) + TENT[1] * u) * (1 - v) + (TENT[3] * (1 - u) + TENT[2] * u) * v, (hy[0] * (1 - u) + hy[1] * u) * (1 - v) + (hy[3] * (1 - u) + hy[2] * u) * v)      # 흰 막구조 지붕
for i in range(N_):
    for j in range(N_): q = [M_(i / N_, j / N_), M_((i + 1) / N_, j / N_), M_((i + 1) / N_, (j + 1) / N_), M_(i / N_, (j + 1) / N_)]; quad('paint', *q, None, '#f4f5f3'); quad('paint', *[(v[0], v[1] - .08, v[2]) for v in q[::-1]], None, '#e3e6e4')
for p, h in zip(TENT, hy): c = sum(TENT) / 4; q = p + (p - c) / np.hypot(*(p - c)) * 2; bar('paint', V3(q, g_(*q) - .3), V3(p, y0 + h), .22, '#eceeed')
for x, z, a in ((673.5, 555, 1.57), (686, 545.5, .2), (688, 567, 0), (601, 447, .6), (658.5, 503, 1.3)): arch_(x, z, a, ('#e77f9c', '#e2566f', '#f3c4d2')[int(x) % 3])
cyl('conc', X(684), Z(556), g_(684, 556) - .3, g_(684, 556) + .5, 1.3, n=14); [blob(X(684 + cos(a) * 1), g_(684, 556) + .8, Z(556 + sin(a) * 1), .55, .5, .55, c, True) for a, c in ((0, '#e2566f'), (2.1, '#f3c4d2'), (4.2, '#f2d15a'))]
for x, z, a in ((630, 500, .6), (634, 507, .6), (650, 484, 1.2), (668, 520, 1.5), (690, 548, .8), (678, 565, 2.4)): bench(x, z, a)
post(604.5, 490, 'rosep', 1.35); post(607, 548, 'rosep', .7); [cyl('paint', X(x), Z(z), g_(x, z) - .1, g_(x, z) + .85, .11, n=8, col=c) for x, z, c in ((604, 482, '#2f6b45'), (604.4, 479, '#d9b92c'), (604.6, 485, '#2f6b45'))]
for i in range(16): p = LS([(606, 494), (603, 512), (607, 530), (617, 547)]).interpolate(i / 15, normalized=True); q = R0.uniform(.5, .9); blob(X(p.x + 2), g_(p.x + 2, p.y) + .2, Z(p.y), q, q * .7, q, '#a5a199', True)      # 길가 바위
for p in along(Pr[2][0], 24) + along(Pr[5][0], 26): lamp(p[0] + 2.4, p[1])
no = unary_union([walk_.buffer(1.6), tp.buffer(5), RB, Polygon([(602, 442), (640, 470), (640, 484), (602, 484)]), Point(684, 556).buffer(15), Point(640, 506).buffer(24)])
grove(PARKS_['장미원'].buffer(-2), 74, ['round', 'round', 'round', 'pine', 'pine', 'ginkgo', 'round', 'maple'], 7.5, no); c1 = (650, 480); shift_save(os.path.join(OUT, 'rosepark.glb'), c1, 'DaehyeonsanRoseGarden'); G.clear()
# ── 독서당공원 ──
Pd = [([(604, 556), (613, 580), (626, 602), (642, 640), (647, 690), (661, 720), (673, 748), (677, 780), (669, 802), (663, 816), (645, 845), (635, 870), (631, 900), (628, 944)], 3), ([(694, 737), (672, 748), (655, 768), (655, 795), (664, 814)], 2.6), ([(664, 814), (676, 826), (682, 812)], 2.4)]; Pd = [(smooth(p), w) for p, w in Pd]; walk_ = unary_union([p.buffer(w / 2 + .4) for p, w in Pd])
for i, (p, w) in enumerate(Pd): strip('path', p, w, .09 + i * .004); [strip('paint', p, .28, .13, off=o * (w / 2 + .1), col='#8d8676') for o in (-1, 1)]
def pavil(x, z, a=0):                                    # 육각 정자
    y = g_(x, z); cyl('conc', X(x), Z(z), y - .8, y + .35, 2.7, n=6); H_ = [(X(x) + 2.2 * cos(a + i * pi / 3), Z(z) - 2.2 * sin(a + i * pi / 3)) for i in range(6)]
    for p in H_: cyl('paint', *p, y + .35, y + 2.9, .12, n=6, col='#7a4a2c', cap=False)
    cyl('paint', X(x), Z(z), y + 2.8, y + 4.6, 3.3, .12, n=6, col='#4b5a52'); cyl('paint', X(x), Z(z), y + 2.7, y + 2.82, 3.25, 3.3, n=6, col='#6b4a33'); [bar('paint', (*H_[i][:1], y + .85, H_[i][1]), (H_[i + 1][0], y + .85, H_[i + 1][1]), .1, '#8a5a36') for i in range(5)]
pavil(665, 764, .3); pavil(652, 868, .1)
for x, z, a in ((641, 860, .9), (636, 884, 1.3), (650, 838, .8), (668, 738, .9), (651, 705, 1.1), (636, 620, 1)): bench(x, z, a)
f = Fr(692, 694, radians(8)); y = max(g_(692 + a, 694 + b) for a in (-6, 6) for b in (-4, 4)); box3('wall', f, -4.6, 4.6, -2.6, 2.6, y - 3, y + 3.0, '#cdb79a'); box3('paint', f, -5, 5, -3, 3, y + 3.0, y + 3.3, '#6f756f', 'nsewtb'); P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2]); sign('wc', P(-1.6, 2.6), P(1.6, 2.6), y + 2.3, y + 2.9); [box3('paint', f, a - .5, a + .5, 2.58, 2.64, y, y + 2, '#54686f', 's') for a in (-3, 3)]
post(630, 938, 'dokp', .4); post(690, 742, 'dokp', 1.2); post(610, 566, 'dokp', .9)
for p in along(Pd[0][0], 34): lamp(p[0] + 2.4, p[1])
# 독서당로57길 동쪽: 신동아아파트 붉은 벽돌 담장과 철망
Lw = LS(list(RD['독서당로57길 북쪽'].line.coords)[-26:] + list(RD['독서당로57길'].line.coords)[1:]); Lw = Lw.parallel_offset(9 / 2 + 2 + .9, 'left'); Lw = Lw if Lw.geom_type == 'LineString' else max(Lw.geoms, key=lambda g: g.length); Lw = Lw if Lw.centroid.x > RD['독서당로57길'].line.centroid.x else RD['독서당로57길'].line.parallel_offset(7.4, 'right')
P = np.array(along(Lw, 3.4)); P = P[(P[:, 1] > 600) & (P[:, 1] < 940)]; H_ = outer(*P.T); u = 0
for i in range(len(P) - 1):
    a, b = P[i], P[i + 1]; d = dist(a, b) / S; ya, yb = Y(H_[i]), Y(H_[i + 1]); n = np.array((-(b - a)[1], (b - a)[0])) / dist(a, b) * .45
    for s_ in (-1, 1): q = (a + n * s_, b + n * s_, ya, yb, u, u + d) if s_ < 0 else (b + n * s_, a + n * s_, yb, ya, u + d, u); quad('rbrick', V3(q[1], q[3] - 1.5), V3(q[0], q[2] - 1.5), V3(q[0], q[2] + 1.1), V3(q[1], q[3] + 1.1), ((q[5] / 1.3, 2.6), (q[4] / 1.3, 2.6), (q[4] / 1.3, 0), (q[5] / 1.3, 0)))
    quad('conc', V3(a - n, ya + 1.1), V3(a + n, ya + 1.1), V3(b + n, yb + 1.1), V3(b - n, yb + 1.1)); u += d
fence([tuple(p) for p in P], 'rail', 1.1, '#6d7472', H=H_ + 1.1 * S)
grove(PARKS_['독서당공원'].buffer(-2), 150, ['pine', 'pine', 'pine', 'round', 'round', 'round', 'round', 'ginkgo', 'maple'], 8, unary_union([walk_.buffer(1.5), RB, Point(665, 764).buffer(8), Point(652, 868).buffer(8), box(682, 684, 702, 704)])); c2 = (650, 770); shift_save(os.path.join(OUT, 'dokpark.glb'), c2, 'DokseodangPark'); kit.gh = _gh
