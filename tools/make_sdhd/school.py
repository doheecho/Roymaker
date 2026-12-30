# 금호중학교: 카카오 스카이뷰의 지붕 윤곽(2024~2025 신축 공사 중 사진)에 4층 교사동 둘과 체육관을 세운다. 창·색은 모노레일 사진 뒤로 보이는 흰 벽·푸른 창을 따라 어림했다
G.clear(); SO = (-505.0, -665.0); ys0 = Y(YSCH); WHT, GRY, BLU, FR_ = '#e9ebec', '#a9aeb4', '#5f93b8', '#3b4650'
def walls(P):
    q = [tuple(p) for p in list(Polygon(P.exterior).simplify(.2).exterior.coords)[:-1]]; o = []
    for a, b_ in zip(q, q[1:] + q[:1]): w = Wall(a, b_); m = (np.array(a) + b_) / 2; o.append(w if not P.contains(Point(m + w.n * .25)) else Wall(b_, a))
    return o
def school(P, floors, fh, col, ribbon=True):
    top = ys0 + floors * fh
    for w in walls(P):
        w.face('paint', 0, w.L, 0, ys0 - 1.2, top + .9, None, col); w.back('paint', 0, w.L, -.3, top, top + .9, '#cfd3d5'); w.top('paint', 0, w.L, -.3, .05, top + .9, '#8f969b'); w.face('paint', 0, w.L, .03, ys0 - 1.2, ys0 + .5, None, GRY)
        if w.L < 4: continue
        for i in range(floors):
            y = ys0 + i * fh; n = max(1, round((w.L - 1.6) / 4.2)); st = (w.L - 1.6) / n
            if ribbon:
                w.box('paint', .8, w.L - .8, 0, .06, y + 1.0, y + 2.75, BLU, 'f'); [w.box('paint', .8 + st * k - .07, .8 + st * k + .07, 0, .14, y + .95, y + 2.8, WHT if k % 2 == 0 else FR_, 'frl') for k in range(n + 1)]; w.box('paint', .8, w.L - .8, 0, .1, y + 1.82, y + 1.9, FR_, 'f'); w.box('paint', 0, w.L, 0, .16, y + fh - .28, y + fh - .1, '#c3c8cb', 'ftb')
            else: i == floors - 1 and [w.box('paint', .8 + st * k + .4, .8 + st * (k + 1) - .4, 0, .08, y + .9, y + 2.9, BLU, 'f') for k in range(n)]
    poly('paint', P, top, True, '#c9cbc8'); return top
school(SCHB['main'], 4, 3.7, WHT); school(SCHB['south'], 4, 3.7, WHT); tg = school(SCHB['gym'], 3, 3.8, '#c6cbd0', False)
q = [np.array(p) for p in list(SCHB['gym'].minimum_rotated_rectangle.exterior.coords)[:4]]; m0, m1 = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
for a, b_ in ((q[0], q[3]), (q[2], q[1])):                # 체육관 얕은 박공 지붕
    s_, e_ = (m0, m1) if dist(a, q[0]) < .1 else (m1, m0); Q = [V3(a, tg + .3), V3(b_, tg + .3), V3(e_, tg + 1.9), V3(s_, tg + 1.9)]; quad('paint', *Q, None, '#7e8c96'); quad('paint', *Q[::-1], None, '#7e8c96')
for p in (SCHB['main'].representative_point(), Point(kr9(570, 385)), Point(kr9(150, 430))): f = Fr(p.x, p.y, .28); box3('paint', f, -2.6, 2.6, -2, 2, ys0 + 14.8, ys0 + 17.4, '#d5d8d9', 'nsewt')      # 옥탑
w = max((w for w in walls(SCHB['south']) if w.n[1] > .5), key=lambda w: w.L); lab(w, 'gmid', w.L * .3, w.L * .7, .2, ys0 + 14.9 - .2, ys0 + 16.6); c = w.L * .5; w.box('paint', c - 3.4, c + 3.4, 0, 2.6, ys0 + 3.3, ys0 + 3.7, '#5b666e', 'frltb'); [w.box('paint', s - .15, s + .15, 2.2, 2.5, ys0 - .2, ys0 + 3.3, '#5b666e', 'frlk') for s in (c - 3.1, c + 3.1)]; w.box('paint', c - 2.4, c + 2.4, 0, .12, ys0, ys0 + 2.9, '#2d3a42', 'f')
for i in range(3): p = w.P(w.L * .12 + i * 1.6, 5.5, 0); cyl('paint', p[0], p[2], ys0 - .2, ys0 + 8, .05, n=6, col='#cfd3d6')
if not FIELD.is_empty: _q = FIELD.buffer(-1.6); strip('paint', LineString(_q.exterior.coords), .14, .05, 4, 0, lambda x, z: np.full(np.shape(x), YSCH + .04), '#f3f4f0')
for g_ in geoms(SCH.difference(unary_union([SCHU.buffer(5), FIELD.buffer(3)])).buffer(-3), 20): [car(*(lambda p: (p.x, p.y))(g_.boundary.interpolate(s)), .28) for s in np.arange(10, min(g_.length, 60), 14)] if g_.centroid.x > -470 else None
_dx, _dz = X(SO[0]), Z(SO[1])
for m in G: G[m][0][:] = [(p[0] - _dx, p[1], p[2] - _dz) for p in G[m][0]]
save(os.path.join(OUTD, 'school.glb'), 'GeumhoMiddle')
