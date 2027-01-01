# 무학봉 시설 (build.py가 이어서 돌린다)
pavilion(cen('정상'), 2.9, 'pav1', ang=.2); stone(off('정상', .9, 5.2), 'peak1', 'h1', off('정상', .9, 9)); [bench(*P_(*off('정상', a, 5.3)), -a + pi / 2) if 0 else None for a in ()]
def bench2(c, a): f = Fr(*c, a); g = YG(*c); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .26, g + .6, g + .95, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .26, g - .1, g + .6, '#2b2c2d', 'nsew') for s in (-.75, .75)]
for n, r, A in (('정상', 5.4, (2.4, 3.4, 4.6, 5.6)), ('근린공원 마당', 6.4, (2.2, 3.9, 5.3)), ('운동 쉼터', 4, (3.9,)), ('북쪽 쉼터', 3.3, (.6, 2.2)), ('어울림 마당', 5.4, (3.6, 4.7, 5.8))): [bench2(off(n, a, r), -a - pi / 2) for a in A]
f = cen('서쪽 전망'); cyl('wood', X(f[0]), Z(f[1]), YG(*f) - .6, YG(*f) + .12, 3.9, n=10); [bar('paint', (X(f[0]) + 3.7 * cos(a), YG(*f) + 1.1, Z(f[1]) + 3.7 * sin(a)), (X(f[0]) + 3.7 * cos(a + .42), YG(*f) + 1.1, Z(f[1]) + 3.7 * sin(a + .42)), .07, '#7a5a3a') or bar('paint', (X(f[0]) + 3.7 * cos(a), YG(*f), Z(f[1]) + 3.7 * sin(a)), (X(f[0]) + 3.7 * cos(a), YG(*f) + 1.1, Z(f[1]) + 3.7 * sin(a)), .08, '#7a5a3a') for a in np.arange(1.6, 4.9, .42)]
pergola(off('근린공원 마당', -.3, 4.6), .3); gymset(off('운동 쉼터', 1, .8), .4); gymset(off('근린공원 마당', 1.9, 4.6), 0); board(off('근린공원 마당', 2.9, 6.6), 'map', off('근린공원 마당', 0, 1), 2.0, 1.4)
c = D(178, 455); board(off('난계로소공원', .1, 4.5), 'nan', off('난계로소공원', pi, 20)); board(D(132, 492), 'mhb', D(90, 510)); board(D(1000, 590), 'mhb', D(995, 625))
# 난계로소공원: 길쭉한 블록 마당, 긴 의자·꽃밭·파고라
n9 = cen('난계로소공원'); pergola((n9[0] + 2, n9[1] - 16), 1.35, 4.5); pergola((n9[0] + 5, n9[1] + 18), 1.5, 4.5); [bench2((n9[0] + dx, n9[1] + dz), 1.5) for dx, dz in ((4, -4), (5, 4))]; [lamp(n9[0] + dx, n9[1] + dz) for dx, dz in ((-5, -24), (-1, 2), (1, 26))]
for dx, dz in ((-6, -12), (-4, 8)):
    f = Fr(n9[0] + dx, n9[1] + dz, 1.45); g = YG(n9[0] + dx, n9[1] + dz); box3('gran1', f, -2.6, 2.6, -.9, .9, g - .3, g + .45); [lblob(*(lambda p: (p[0], g + .7, p[2]))(f(a, _q.uniform(-.4, .4), 0)), .6, .45, _q.choice(['#d86a8a', '#e8b93a', '#f0e6ea', '#6d9a43', '#c94f5f'])) for a in np.linspace(-2.1, 2.1, 7)]
# 흙마당: 배드민턴 네트와 줄, 의자, 그늘막
h9 = cen('흙마당'); y = YG(*h9) + .03; Rr = lambda a, b_: (h9[0] + a, h9[1] + b_); lines([Rr(-10, -5), Rr(10, -5), Rr(10, 5), Rr(-10, 5)], .08, y, '#f4f1e6', True); lines([Rr(0, -5), Rr(0, 5)], .08, y, '#f4f1e6'); [bar('paint', (X(h9[0]), y, Z(h9[1] + s)), (X(h9[0]), y + 1.6, Z(h9[1] + s)), .08, '#6a7074') for s in (-5.6, 5.6)]; fence([Rr(0, -5.6), Rr(0, 5.6)], 'wire', .8, None, [(y + .8) * S] * 2); pergola(Rr(-15, 8), 1.57, 4); [bench2(Rr(a, 11), pi) for a in (-4, 4)]; gymset(Rr(16, -6), 1.57)
# 어울림소공원
pergola(off('어울림 마당', -.9, 3.8), .5); gymset(off('어울림 위', .5, .5), .8); board(D(572, 1390), 'oul', D(560, 1430)); [lamp(*D(*q)) for q in ((600, 1392), (655, 1352), (728, 1400))]
[lamp(*off(n, a, r)) for n, a, r in (('정상', 5.1, 6.4), ('근린공원 마당', 4.6, 7.6), ('북쪽 쉼터', 3.4, 4), ('운동 쉼터', 5.5, 4.6))]
for g, n, gap in ((BLOCKS[0], 0, 9), ): pass
for g in BLOCKS: forest(g, max(12, int(g.area / 150)), 9.2)
out('mh', 'MuhakbongPark')
