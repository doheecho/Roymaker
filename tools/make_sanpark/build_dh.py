# 대현산 시설 (build.py가 이어서 돌린다)
def bench2(c, a): f = Fr(*c, a); g = YG(*c); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .26, g + .6, g + .95, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .26, g - .1, g + .6, '#2b2c2d', 'nsew') for s in (-.75, .75)]
pavilion(cen('큰매봉 정상'), 2.9, 'pav2', ang=.2); stone(off('큰매봉 정상', 2.6, 5.3), 'peak2', 'h2', off('큰매봉 정상', 2.6, 9))
for n, r, A in (('큰매봉 정상', 5.5, (.6, 4.0, 5.2)), ('북쪽 쉼터', 3.9, (2.2, 3.8)), ('서쪽 빈터', 4.5, (3.5, 5.1)), ('능선 운동터', 4.6, (4.1, 5.2))): [bench2(off(n, a, r), -a - pi / 2) for a in A]
gymset(off('능선 운동터', 1, .6), .4); gymset(off('서쪽 빈터', 1, 1), .2); pergola(off('북쪽 쉼터', 5.3, 2.4), .3, 4); board(D(165, 485), 'dhs', D(130, 500)); board(D(310, 690), 'dhs', D(280, 715)); board(D(458, 170), 'dhs', D(440, 130)); board(off('남쪽 갈림', 1.2, 3.4), 'map', off('남쪽 갈림', 4.3, 9), 2.0, 1.4)
[lamp(*off(n, a, r)) for n, a, r in (('큰매봉 정상', 1.6, 6.2), ('북쪽 쉼터', .6, 4.6), ('남쪽 갈림', 3.4, 3.6), ('서쪽 빈터', 1.2, 5.2), ('능선 운동터', 2.8, 5.2))]
B9 = {b_['n']: b_ for b_ in BLD}; CO = lambda q, u, v: tuple(np.array(D(*q[0])) * (1 - u) * (1 - v) + np.array(D(*q[1])) * u * (1 - v) + np.array(D(*q[2])) * u * v + np.array(D(*q[3])) * (1 - u) * v)
# 체육관 옆 초록 구장과 주차 줄
y = YG(*CO(QC, .5, .5)) + .05; c4 = [CO(QC, *q) for q in ((.04, .03), (.96, .03), (.96, .97), (.04, .97))]; W9 = [V3(c, y) for c in c4]; quad('courtg', W9[3], W9[2], W9[1], W9[0], ((0, 5), (2.4, 5), (2.4, 0), (0, 0))); lines([CO(QC, *q) for q in ((.12, .07), (.88, .07), (.88, .93), (.12, .93))], .12, y + .03, close=True); lines([CO(QC, .12, .5), CO(QC, .88, .5)], .12, y + .03)
for a, b_ in zip(c4, c4[1:] + c4[:1]): n = 5; P = [tuple(np.array(a) + (np.array(b_) - a) * i / n) for i in range(n + 1)]; fence(P, 'wire', 4, '#4a7a5a', [(y - .05) * S] * (n + 1), .1); fence(P[::-1], 'wire', 4, None, [(y - .05) * S] * (n + 1))
for i in range(8):
    p = D(768 + 2.2 * i, 448 + 12.5 * i); q = D(838 + .4 * i, 448 + 12.5 * i); g = YG(*p) + .04
    i % 3 != 1 and PDH['체육관 터']['g'].buffer(-3).contains(Point(p)) and car(*p, 0); i % 3 != 0 and PDH['체육관 터']['g'].buffer(-3).contains(Point(q)) and car(q[0] - 4, q[1], pi)
forest(BLOCKS[0], 620, 10.5); out('dh', 'DaehyeonsanPark')
# ── 대현산체육관: 흰 벽 + 가로 창, 어두운 태양광 지붕 ──
b_ = B9['gym']; y = YG(*b_['g'].centroid.coords[0]); W_ = mass(b_['g'], 'cpanel', y - .8, y + 9.2, 'whroof', .8, '#eceeee'); k = [CO(QG, *q) for q in ((.18, .1), (.82, .1), (.82, .74), (.18, .74))]; V9 = [V3(c, y + 9.45) for c in k]; quad('nglassd', V9[3], V9[2], V9[1], V9[0], ((0, 9), (3, 9), (3, 0), (0, 0)))
for w in W_:
    w.box('paint', 0, w.L, 0, .12, y + 8.9, y + 10.0, '#dfe5e8', 'frltb'); w.L > 20 and (band(w, 'nglassd', 1.2, w.L - 1.2, y + 5.6, y + 7.6, .06), [w.box('paint', w.L * i / 7 - .2, w.L * i / 7 + .2, 0, .3, y - .6, y + 8.9, '#c9d0d4', 'frl') for i in range(8)], [w.pic('w_grid', w.L * (i + .5) / 7 - 1.4, w.L * (i + .5) / 7 + 1.4, .06, y + 1.0, y + 2.8) for i in range(7)])
s9 = max(W_, key=lambda w: w.n[1]); s9.pic('sf_grey', s9.L * .28, s9.L * .72, .1, y, y + 3.2, 2); s9.box('paint', s9.L * .22, s9.L * .78, 0, 2.6, y + 3.4, y + 3.75, '#3f5f7a', 'frltb'); [s9.box('paint', s9.L * t - .12, s9.L * t + .12, 2.2, 2.44, y - .2, y + 3.4, '#c9d0d4', 'frlk') for t in (.24, .76)]; tx_(s9, 'gym', s9.L / 2, y + 4.6, 1.5, .12); l9 = max(W_, key=lambda w: -w.n[0]); tx_(l9, 'gym', l9.L / 2, y + 7.75, 1.05, .14); out('gym', 'DaehyeonsanGym', tuple(b_['g'].centroid.coords[0]))
# ── 공영주차장: 열린 3층 주차 건물, 옥상 지붕판 ──
g9 = max(geoms(B9['park']['g'].intersection(SITE.buffer(-3))), key=lambda q: q.area).simplify(.5); y = YG(*g9.centroid.coords[0]); y0 = min(float(v) for v in TF(*np.array(g9.exterior.coords).T)) / S - .8; W_ = mass(g9, 'conc', y0, y + .3, 'conc', 0); H = 3.0
for f_ in range(3):
    for w in W_:
        w.face('paint', 0, w.L, -.4, y + .3 + H * f_, y + H * (f_ + 1), None, '#3a4044'); w.box('paint', 0, w.L, -.4, .05, y + H * (f_ + 1) - .1, y + H * (f_ + 1) + 1.0, '#c9ccc9', 'frltb'); n = max(1, round(w.L / 6)); [w.box('paint', w.L * i / n - .2, w.L * i / n + .2, -.35, .02, y + H * f_ + .2, y + H * (f_ + 1), '#b9bdba', 'frl') for i in range(n + 1)]; f_ < 2 and w.L > 4 and fence([((lambda q: (q[0] * S + OX, q[2] * S + OZ))(w.P(s, -.05, 0))) for s in np.linspace(.3, w.L - .3, 4)], 'louvw' if 0 else 'rail', .9, None, [(y + H * (f_ + 1) + 1.0) * S] * 4)
flat_('asphalt', g9.buffer(-.3), y + 9.0); c = g9.centroid; f = Fr(c.x, c.y, -.45); [box3('bglass', f.sub(a, 0), -3.2, 3.2, -11, 11, y + 12.0, y + 12.15, None, 'nsewtb') or [box3('paint', f.sub(a, s), -.1, .1, -.1, .1, y + 9, y + 12, '#9aa0a2', 'nsew') for s in (-9, 0, 9)] for a in (-4.2, 4.2) if g9.contains(Point(f.sub(a, 0)(0, 0, 0)[0] * S + OX, f.sub(a, 0)(0, 0, 0)[2] * S + OZ))]
w = max(W_, key=lambda w: w.n[1] * 2 + w.L * .03); bd(w, 'pk', w.L * .2, w.L * .8, y + 7.4, y + 8.8, .15, True, '#2f6fb0') if 'bd' in globals() else w.sg('pk', w.L * .2, w.L * .8, .15, y + 7.4, y + 8.8); w.pic('garaged', w.L * .35, w.L * .65, .08, y + .1, y + 2.6); out('park', 'DaehyeonsanParking', tuple(g9.centroid.coords[0]))
# ── 숲속책쉼터: 나무 판벽 + 넓은 유리, 얇은 지붕과 마루 ──
b_ = B9['book']; y = YG(*b_['g'].centroid.coords[0]); W_ = mass(b_['g'], 'wood', y - .6, y + 3.3, 'groofc', .0); c = b_['g'].centroid
flat_('dpan' if 'dpan' in TX else 'slate', b_['g'].buffer(1.8, join_style=2), y + 3.75); [q.box('paint', 0, q.L, -.3, 0, y + 3.35, y + 3.78, '#3a3430', 'fb') for q in ring(b_['g'].buffer(1.8, join_style=2))[0]]
for w in W_: w.L > 4 and (w.pic('sf_wood', .5, w.L - .5, .06, y + .05, y + 2.7, max(1, round(w.L / 3.5))) if w.n[0] > .5 or w.n[1] > .5 else band(w, 'w_dark', w.L * .25, w.L * .75, y + 1.2, y + 2.4))
w = max(W_, key=lambda w: w.n[1]); tx_(w, 'book', w.L / 2, y + 2.78, .48, .12); [bench2((c.x + dx, c.y + dz), a) for dx, dz, a in ((15, 4, 1.57), (14, -6, 1.57))]; out('book', 'ForestLibrary', (c.x, c.y))
