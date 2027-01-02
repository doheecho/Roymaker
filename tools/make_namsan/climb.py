# 오름길: 돌계단·나무 난간·잠두봉 전망대·팔각정 쉼터 (build.py가 이어서 읽는다)
L = LC['climb']; M = L.M; RS = .28; l = STEPS.l; hw = STEPS.w / 2
def cross(d): c, e = l.interpolate(max(0, d - .4)), l.interpolate(min(l.length, d + .4)); u = np.array((e.x - c.x, e.y - c.y)); u /= np.hypot(*u); p = np.array(l.interpolate(d).coords[0]); nn = np.array((u[1], -u[0])); return p + nn * hw, p - nn * hw      # 왼쪽(산 바깥쪽)·오른쪽(성곽 쪽)
ds = np.arange(0, l.length, .1); hs = STEPS.f(ds); cutd, cuth = [0.], [float(hs[0])]; cur = float(hs[0])
for d, h in zip(ds, hs):
    if h >= cur + RS: cur += RS; cutd.append(float(d)); cuth.append(cur)
    elif d - cutd[-1] > 2.6: cur = max(cur, float(h)) if h > cur else float(h) if cur - h > .05 else cur; cutd.append(float(d)); cuth.append(cur)
cutd.append(l.length); nst = 0
for i, h in enumerate(cuth):
    d0, d1 = cutd[i], cutd[i + 1]
    if d1 - d0 < .01: continue
    a0, b0 = cross(d0); a1, b1 = cross(d1); m = 'stepg'; M.poly(m, [L.P(*b0, h), L.P(*b1, h), L.P(*a1, h), L.P(*a0, h)][::-1] if False else [L.P(*a0, h), L.P(*b0, h), L.P(*b1, h), L.P(*a1, h)])
    lo = cuth[i - 1] if i else h - .5
    if h - lo > .02: M.poly('gran', [L.P(*a0, lo - .04), L.P(*b0, lo - .04), L.P(*b0, h), L.P(*a0, h)]); nst += 1
    for (p, q) in ((a0, a1), (b1, b0)): M.poly('gran', [L.P(*p, h - 1.6), L.P(*q, h - 1.6), L.P(*q, h), L.P(*p, h)])
print('계단', nst, '단')
sh = lambda x, z: float(STEPS.h(x, z)[0]); gap = lambda p: JAM.buffer(2.2).contains(Point(p)) or PVP.buffer(1.5).contains(Point(p))
def srail(side, d0, d1):
    run = []
    for d in np.arange(d0, d1, 3.3):
        a, b = cross(d); p = a if side > 0 else b
        if gap(p): len(run) > 1 and rail(L, run, sh, pw=.11); run = []
        else: run.append(tuple(p))
    len(run) > 1 and rail(L, run, sh, pw=.11)
dw = l.project(Point(CLIMB[16])); srail(1, 4, l.length - 11); srail(-1, 4, dw - 4)
# ── 잠두봉 전망대 ──
y = JH / S; jr = JAM.buffer(-.5); op = STEPS.g.buffer(1.6); R_ = [q for q in getattr(LineString(jr.exterior.coords).difference(op), 'geoms', [LineString(jr.exterior.coords).difference(op)]) if q.length > 4]
for q in R_: rail(L, list(q.coords), lambda x, z: JH, pw=.12, rails=(1., .7, .4))
for a in (-2.4, -1.57, -.75): p = (-5392 + 12 * cos(a), 62 + 12 * sin(a)); X_, Z_ = L.X(p[0]), L.Z(p[1]); cyl(M, 'paint', X_, Z_, y, y + 1.05, .09, .07, 8, '#5d6a70'); bar(M, 'paint', (X_ - .32 * cos(a), y + 1.12, Z_ - .32 * sin(a)), (X_ + .32 * cos(a), y + 1.2, Z_ + .32 * sin(a)), .24, '#3f5f78')      # 망원경
for p, a in (((-5400, 70), 2.2), ((-5384, 70), -2.2)): bench(L, *p, a, JH)
board(L, -5403, 77, 'b_jam', (-5394, 80), JH)
# ── 팔각정 쉼터 ──
c = (L.X(PAV[0]), L.Z(PAV[1])); y = PVH / S; n_ = 8; r = 3.4; A_ = [pi / 8 + 2 * pi * i / n_ for i in range(n_)]; p_ = lambda a, q, h: (c[0] + q * cos(a), h, c[1] + q * sin(a)); cyl(M, 'gran', *c, y - .5, y + .4, r + .9, n=8, a0=pi / 8); y += .4
for a, b in zip(A_, A_[1:] + [A_[0] + 2 * pi]):
    q = p_(a, r, 0); cyl(M, 'dan', q[0], q[2], y, y + 2.9, .17, n=8); bar(M, 'paint', p_(a, r, y + 2.75), p_(b, r, y + 2.75), .25, '#3f7a5a'); R2_ = r + 1.5; P3 = [p_(b, R2_, y + 2.75), p_(a, R2_, y + 2.75), p_((a + b) / 2, .12, y + 5.1)]; w_ = 2 * R2_ * sin(pi / n_); M.poly('giwa', P3, [(0, R2_ / 2.6), (w_ / 2.6, R2_ / 2.6), (w_ / 5.2, 0)]); M.poly('dan', [P3[1], P3[0], P3[2]]); bar(M, 'giwa', p_(a, R2_, y + 2.85), p_(a, .2, y + 5.1), .2)
    if not STEPS.g.buffer(8).contains(Point(PAV[0] + 7 * cos((a + b) / 2), PAV[1] + 7 * sin((a + b) / 2))): bar(M, 'wood', p_(a, r - .1, y + .42), p_(b, r - .1, y + .42), .4, None, .09); bar(M, 'dan', p_(a, r, y + .9), p_(b, r, y + .9), .08)
cyl(M, 'giwa', *c, y + 4.9, y + 5.7, .28, .1, 8)
board(L, -5514, 239, 'b_climb', (-5522, 246)); board(L, -5232, 210, 'b_climb', (-5238, 216))
for d in np.arange(20, l.length - 14, 42): a, b = cross(d); u = (a - b) / np.hypot(*(a - b)); q = a + u * 1.4; gap(q) or lamp(L, *q, sh(*a) - .2)
wb = LineString(WALL).buffer(8); fc = SB.intersection(SBX(SPL, -2000, 0, 2000)).buffer(-3).difference(unary_union([STEPS.g.buffer(6), wb, JAM.buffer(9), SBX(-5420, 10, -5364, 52), PVP.buffer(6), Point(-5158, 350).buffer(26)] + [p.g.buffer(3.4) for p in PB[3:]])); forest(L, fc, 150, 15, GB)
for q in ((-5476, 196), (-5480, 168), (-5456, 168), (-5424, 104), (-5384, 104), (-5342, 112), (-5300, 158), (-5262, 176)): Point(q).within(SB.buffer(-4)) and not STEPS.g.buffer(4).contains(Point(q)) and [box(M, 'rock', L.fr(q[0] + Q.uniform(-3, 3), q[1] + Q.uniform(-3, 3), Q.uniform(0, 3)), -s_, s_, -s_ * .7, s_ * .7, hg(*q) / S - .6, hg(*q) / S + s_ * .8) for s_ in (Q.uniform(.7, 1.3), Q.uniform(.5, .9))]
