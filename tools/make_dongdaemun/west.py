# 훈련원공원, 방산 모퉁이와 동호로 상가, 옛 미군 공병단 터 공사장, 삼성파크빌 — build.py에서 exec
def draw_west():
    # 모퉁이 파란 유리 건물(서울아이비치과), 벽돌 4층, 분홍·붉은 벽돌 낮은 집, 갈색 4층
    y = Y(BY['bs1']); shell(B['bs1'], y, 19, 'bbld', roofm='roofw', roof=None, cap='#d5dadd', skirt=3, par=1.2)
    for w in walls(B['bs1']):
        if w.L < 3: continue
        w.box('paint', -.05, w.L + .05, 0, .25, y + 17.2, y + 20.2, '#dfe3e5', 'frltb'); w.box('paint', -.05, .35, 0, .3, y + 3.6, y + 19, '#cfd5d8', 'frl')
        if w.n[0] > .7: w.box('gtile', 0, w.L, 0, .2, y + 4, y + 17.2, None, 'frl'); [wins(w, y + r, 'dwin', 1.4, 1.4, 2.4, .6) for r in (4, 7.4, 10.8, 14)]
        fronts(w, y, ['w1', 'c2', 'c13'], h=2.6, awn=['#d88a6a', '#3f8a78'], bay=5.5, tex='stall', col='#e6e3da'); w.L > 7 and w.n[0] < 0 and w.sg('ibc', w.L * .12, w.L * .88, .14, y + 6.4, y + 8.8)
    w = max((w for w in walls(B['bs1']) if w.n[0] < -.2), key=lambda w: w.L); blade(w, .5, y + 5, 'w2', 6.4, 1.4)
    y, yt, fr, ws = bld('bs2', 4, 'dbrick', 3.5, 3.9, ['c2', 'w3', 'w6'], ('cgl', 3, 1.9, .5), awn=['#4a48a8'], vs=(), sides=1, up=((2, 'w4'),), band_='#dfe0dc', bay=6); blade(fr[0], fr[0].L * .45, y + 5, 'w22', 6, .9); blade(fr[0], .5, y + 5, 'w21', 6, .9)
    bld('bs4', 3, 'paint', 3.3, 3.9, ['w23', 'w13'], ('dwin', 1.6, 1.3, 2.2), awn=['#8f9694'], col='#e2b9b4'); bld('bs5', 2, 'rbrick', 3.6, 4, ['w5', 'w23'], ('nwin', 2.2, 1.5, 1.8), awn=['#8a3a3e', '#2f6fc0'], bay=7)
    bld('bs3', 4, 'brown', 3.4, 3.8, ['w23', 'c4', 'w23'], ('dwin', 3, 1.7, .4), awn=['#2f7a7a', '#a0705a'], sides=2, band_='#e6e2dc')
    y = Y(BY['bs6']); shell(B['bs6'], y, 3.2, 'corrg', par=.1, roof='#a9adac', skirt=2.5); [fronts(w, y, ['y1', None, 'y4', None], h=2.2, sh=.7, bay=5, tex='stall', awn=['#4a5a52']) for w in facing('bs6', -1, 0, 6)]
    y = Y(BY['st6']); shell(B['st6'], y, 3.3, 'galv', par=.1, roof='#4f86b8', skirt=2)
    [fronts(w, y, ['w7', 'w8', None, 'c4', None, None, None, None], h=2.3, sh=.8, bay=5, tex='shutter' if i else 'stall', awn=['#2f7fc0']) for i, w in enumerate(facing('st6', -1, 0, 6))]
    # 붉은 벽돌 옛 건물(긴 박공 + 직각 박공)
    for P4, h in (([(186, 520), (190, 503), (340, 530), (336, 548)], 7.5), ([(190, 504), (222, 509), (216, 553), (184, 546)], 8.5), ([(308, 526), (344, 532), (352, 560), (318, 556)], 7)):
        P = G_(*P4); c = P.centroid; y = YG(c.x, c.y); shell(P, y, h, 'redw' if h > 8 else 'rbrick', par=0, skirt=2)
        for w in walls(P): w.L > 5 and [wins(w, y + z, 'nwin', 1.1, 1.9, 3, .8) for z in (0, 3.6)]
        q = D_(*P4); gable(q if dist(q[0], q[1]) < dist(q[1], q[2]) else q[1:] + q[:1], y + h, 4.2, 'brown', 'rbrick')
    # 공사장 천막 창고 넷과 가림 울타리
    for k, h in (('st1', 6), ('st2', 7), ('st3', 7.5), ('st4', 8)):
        y = YG(B[k].centroid.x, B[k].centroid.y); shell(B[k], y, h, 'tent', par=0, skirt=2); q = quad4(k); gable(q, y + h, 2.2, 'tent', 'tent', .2); [w.L > 10 and w.box('paint', w.L * .4, w.L * .6, 0, .06, y, y + 4.4, '#7d8286', 'frlt') for w in walls(B[k])]
    L = SITEF.intersection(SITE.buffer(-.8)); L = max(geoms(L), key=lambda g: g.area).exterior; keep = [q for q in geoms(unary_union([B[k].buffer(.5) for k in ('st5', 'st6', 'bs3', 'bs6')]))]; L = L.difference(unary_union(keep))
    for g in (L.geoms if hasattr(L, 'geoms') else [L]):
        P = [tuple(p) for p in LineString(g.coords).segmentize(6).coords]; len(P) > 2 and fence(P, 'sfence', 2.2, '#2c2e30', H=ys(P), every=2)
    R1 = random.Random(9)
    for q, r, h in (((440, 380), 12, 2.6), ((600, 360), 14, 2.2), ((520, 420), 10, 2.0), ((430, 610), 12, 3.4), ((560, 560), 13, 2.6), ((320, 600), 13, 2.8), ((700, 470), 9, 2.4), ((660, 560), 10, 2)):      # 흙더미
        p = D(*q); y = YG(*p); n = 14; J_ = [R1.uniform(.8, 1.15) for _ in range(n)]; rg = lambda f, z: [(X(p[0]) + r * f * J_[i] * cos(2 * pi * i / n), y + z, Z(p[1]) - r * f * J_[i] * sin(2 * pi * i / n)) for i in range(n)]; a, b = rg(1, -.2), rg(.45, h)
        [quad('soil2', a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n)]; [tri('soil', b[i], b[(i + 1) % n], (X(p[0]), y + h + .3, Z(p[1])), ((0, 0), (.3, 0), (.1, .3))) for i in range(n)]
    for q, a, c in (((536, 536), .3, '#e0702c'), ((366, 634), 1.4, '#e0a02c'), ((388, 636), 1.5, '#e0b02c'), ((362, 586), .1, '#e0b02c')):      # 굴착기
        p = D(*q); f = Fr(p[0], p[1], a); y = YG(*p); [box3('paint', f, -1.8, 1.8, s - .3, s + .3, y, y + .8, '#2a2b2c') for s in (-1, 1)]; box3('paint', f, -1.6, 1.3, -1.2, 1.2, y + .9, y + 2.2, c); box3('paint', f, .2, 1.3, -1.1, 0, y + 2.2, y + 3.1, '#39444c'); bar('paint', f(1.2, .5, y + 1.8), f(3.6, .5, y + 4.4), .4, c); bar('paint', f(3.6, .5, y + 4.4), f(5.2, .5, y + 1.6), .32, c); box3('paint', f, 4.7, 5.6, 0, 1, y + .6, y + 1.5, '#55585a')
    for i in range(9): p = D(505 + i * 17, 632 + i * 3.6); f = Fr(p[0], p[1], -.2); y = YG(*p); box3('paint', f, -3, 3, -1.25, 1.25, y, y + 2.6, ['#cfd4d8', '#e2e4e4', '#8fa3b4'][i % 3]); box3('paint', f, -1.2, .2, 1.27, 1.3, y + 1, y + 2, '#3a444c', 's')
    # 동호로 상가: 벽돌 타일 5층(cafe dot 건물), 낮은 가게들, 삼성파크빌
    y, yt, fr, ws = bld('y1', 5, 'gtile', 3.6, 4.4, [None], ('gwinb', 3.2, 2, .4), sides=1, shopw='shop4', bay=7); fr[0].sg('w11', fr[0].L * .7, fr[0].L * .95, .3, y + 3.6, y + 4.4); bld('y2', 5, 'redw', 3.3, 3.8, [None], ('dwin', 1.4, 1.2, 3), col=None)
    bld('y3', 2, 'corrg', 3.2, 3.8, ['w20', 'c12', 'w9', 'w10'], ('dwin', 1.6, 1.3, 1.6), awn=['#2f7fc0', '#2f7a68'], bay=6); y, yt, fr, ws = bld('z3', 2, 'rbrick', 3.4, 3.9, ['w12', 'w14', 'w13', 'y3', 'w15', 'w18', 'w19'], ('nwin', 1.8, 1.4, 3), awn=['#5a4a46', '#2f4fc0', '#a83a48', '#2f7a7a'], bay=7)
    bld('z4', 3, 'orng', 3.5, 4, ['w16', 'w17', 'w18'], ('cgl', 3, 1.9, 1.6), awn=['#4f9a8a', None], sides=2, bay=7)
    for k, n in (('z1', 14), ('z2', 14)):
        y = Y(BY[k]); H = 5 + n * 2.95; shell(B[k], y, H, 'limes', roof='#b9b6ae', skirt=3, par=.8)
        for w in walls(B[k]):
            if w.L < 3: continue
            [wins(w, y + 5.4 + i * 2.95, 'gwinb', 2.0, 1.6, 1.3, .5) for i in range(n)]
            if w.L > 12: m = w.L * .5; w.box('brown', m - 1.4, m + 1.4, 0, .5, y, y + H + 4.6, None, 'frltb'); w.n[0] < -.4 and k == 'z2' and w.sg('spb', m - 5, m + 5, .1, y + 5, y + 6.2)
        c = B[k].centroid; an = atan2(-longest(k, -1, 0).u[1], longest(k, -1, 0).u[0]); f = Fr(c.x, c.y, an); box3('paint', f, -5.5, 5.5, -7, 7, y + H + 4.4, y + H + 4.9, '#6c675f', 'nsewtb'); box3('brown', f, -1.6, 1.6, -3, 3, y + H, y + H + 4.4)
    # 훈련원공원: 체육관, 둥근 광장과 무대, 벽천, 소나무·느티나무
    y = Y(BY['k1']); shell(B['k1'], y, 10, 'wsid', roofm='roofw', roof=None, par=.4, skirt=2.5); [wins(w, y + 5.6, 'gwinb', 4, 1.8, 1, .4) for w in walls(B['k1']) if w.L > 8]; c = B['k1'].centroid; f = Fr(c.x, c.y, -.21); [box3('paint', f, -8 + i * 2.7, -5.7 + i * 2.7, -8 + j * 2.7, -5.7 + j * 2.7, y + 10.6, y + 10.75, '#2c3c58', 'nsewt') for i in range(6) for j in range(6)]; y = Y(BY['k2']); shell(B['k2'], y, 4.5, 'wsid', roof='#e2e5e5', skirt=2); w = longest('k2', 0, 1); wins(w, y, 'gwinb', 3, 2.4, .6, .4); w.sg('hun', w.L * .2, w.L * .8, .1, y + 3.3, y + 4.2)
    p = D(515, 746); f = Fr(p[0], p[1], .55); y = YG(*p); box3('conc', f, -5, 5, -4, 4, y - .2, y + .8); [box3('paint', f, a - .2, a + .2, b - .2, b + .2, y + .8, y + 5, '#e2e4e2', 'nsew') for a in (-4, 4) for b in (-3, 3)]; box3('paint', f, -5.6, 5.6, -4.6, 4.6, y + 5, y + 5.4, '#eceeec', 'nsewtb')
    for q, l, a in (((424, 786), 11, -.15), ((484, 796), 11, -.15), ((440, 746), 9, 1.45), ((570, 778), 24, .5), ((338, 797), 6, 0), ((425, 850), 8, .1), ((612, 812), 6, 1.3)):      # 그늘막
        p = D(*q); f = Fr(p[0], p[1], a); y = YG(*p); [bar('paint', f(i, j, y), f(i, j, y + 2.8), .14, '#8a7a66') for i in np.linspace(-l / 2, l / 2, max(2, int(l / 4))) for j in (-1.2, 1.2)]; box3('paint', f, -l / 2 - .3, l / 2 + .3, -1.6, 1.6, y + 2.8, y + 2.95, '#b9a88c', 'nsewtb')
    p = D(303, 738); y = YG(*p); cyl('conc', X(p[0]), Z(p[1]), y - .2, y + .5, 5.4, n=20); disc(p, y + .52, 4.9, '#6fa3b8')
    keep = PARK.difference(unary_union([CIRC.buffer(3), G_((330, 712), (420, 725), (545, 730), (545, 800), (400, 815), (335, 750))] + [B[k].buffer(3) for k in ('k1', 'k2', 'z1', 'z2')] + [LineString(D_(*q)).buffer(4) for q in (((385, 800), (380, 850), (382, 885)), ((500, 800), (490, 850), (485, 905)), ((535, 765), (590, 758), (642, 772)))])).buffer(-2.5); b_ = keep.bounds; R2 = random.Random(4); T_ = []; t = 0
    while len(T_) < 100 and t < 4000:
        t += 1; q = (R2.uniform(b_[0], b_[2]), R2.uniform(b_[1], b_[3]))
        if keep.contains(Point(q)) and all(dist(q, a) > 10.5 for a in T_): T_.append(q)
    [tree(*q, R2.choices(['pine', 'round', 'ginkgo'], [4, 5, 1])[0], R2.uniform(.9, 1.2)) for q in T_]
    [car(*D(*q), a) for q, a in (((228, 668), 1.0), ((236, 674), 1.0), ((248, 686), 1.1), ((226, 696), .9), ((236, 700), .9))]
