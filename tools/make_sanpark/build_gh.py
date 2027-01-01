# 응봉근린공원(금호산) 시설 (build.py가 이어서 돌린다). 금호터널 입구 막음은 따로 뽑는다(굴이 생기면 그 장소 줄만 지운다)
def bench2(c, a): f = Fr(*c, a); g = YG(*c); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .26, g + .6, g + .95, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .26, g - .1, g + .6, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def cone5(x, y0, y1, z, r, c):                          # 소나무 한 단: 옆 5면 + 밑면
    c = np.array(lin(c)); s = G.setdefault('leaf', ([], [], [], [], [])); a = _q.uniform(0, 6.28); P = [(x + r * cos(a + 2 * pi * i / 5), y0, z + r * sin(a + 2 * pi * i / 5)) for i in range(5)]
    for i in range(5):
        p, q = P[i], P[(i + 1) % 5]; m = a + 2 * pi * (i + .5) / 5; n = np.array((cos(m), .55, sin(m))); n = n / np.linalg.norm(n); o = len(s[0])
        for v, k, uv in ((q, .72, (0, 1)), (p, .72, (1, 1)), ((x, y1, z), 1.12, (.5, 0))): s[0].append(v); s[1].append(tuple(n)); s[2].append(uv); s[3].append(tuple(c * k))
        s[4].extend((o, o + 1, o + 2))
    o = len(s[0])
    for p in P: s[0].append(p); s[1].append((0, -1, 0)); s[2].append((.5, .5)); s[3].append(tuple(c * .5))
    for i in (1, 2, 3): s[4].extend((o, o + i, o + i + 1))
_lt = ltree
def ltree(px, py, s, k):
    if k != 'pine': return _lt(px, py, s, k)
    x, z, y = X(px), Z(py), YG(px, py); h = 9.5 * s; cyl('paint', x, z, y - .3, y + h * .45, .2 * s, .13 * s, 4, '#6a4a38', False); c = _q.choice(['#3f6a3a', '#4a7442', '#386034'])
    for a, b_, r in ((.3, .66, 2.5), (.52, .84, 2.0), (.72, 1., 1.4)): cone5(x, y + h * a, y + h * b_, z, r * s, c)
for n, r, A in (('금호산 정상', 5.4, (.7, 2.6, 5.5)), ('동쪽 쉼터', 5.6, (1.2, 5.3)), ('운동 마당', 6.2, (1.6, 4.4)), ('서쪽 마당', 5.0, (2.0, 4.2)), ('포토존', 4.4, (4.9, 5.9)), ('터널 위 쉼터', 3.8, (1.0, 2.6)), ('남쪽 쉼터', 3.9, (.4, 2.2))): [bench2(off(n, a, r), -a - pi / 2) for a in A]
gymset(off('운동 마당', 2.9, 1.2), .3); gymset(off('서쪽 마당', .2, .8), -.4); pergola(off('동쪽 쉼터', 3.9, 3.0), .5, 4.4); pergola(off('터널 위 쉼터', 4.6, 2.6), .8, 4)
board(off('금호산 정상', 4.2, 5.4), 'peakb', off('금호산 정상', 4.2, 0), 2.6, 1.0); board(off('공원 입구', 2.2, 7.0), 'ebs', off('공원 입구', .2, 10), 3.0, 1.0); board((-978, 222), 'map', (-972, 214), 2.2, 1.5); board((-1010, 513), 'ghs', (-1002, 522), 2.4); board((-1272, 634), 'ghs', (-1262, 644), 2.4); board((-1570, 826), 'ebs', (-1586, 846), 3.0, 1.0)
# 포토존: 나무 마루 둘레 난간(서쪽 시내를 본다)
c = cen('포토존'); A = np.linspace(radians(95), radians(290), 11); R = 8.6; V9 = [(X(c[0] + R * cos(a)), YG(*c), Z(c[1] + R * sin(a))) for a in A]; [bar('paint', (v[0], v[1] - .6, v[2]), (v[0], v[1] + 1.15, v[2]), .1, '#6e5238') for v in V9]; [bar('paint', (p[0], p[1] + t, p[2]), (q[0], q[1] + t, q[2]), .07, '#a98a62') for p, q in zip(V9, V9[1:]) for t in (1.1, .75, .4)]
# 숲 놀이터: 미끄럼틀·그네·통나무
c = cen('숲 놀이터'); y = YG(*c); f = Fr(c[0] - 3, c[1] - 2, .5); [box3('wood', f, a - .08, a + .08, b_ - .08, b_ + .08, y - .2, y + 2.6, None, 'nsewt') for a in (-.9, .9) for b_ in (-.9, .9)]; box3('wood', f, -1, 1, -1, 1, y + 1.3, y + 1.42, None, 'nsewtb'); quad('paint', f(-1.3, -1.3, y + 2.6), f(-1.3, 1.3, y + 2.6), f(0, 1.3, y + 3.5), f(0, -1.3, y + 3.5), None, '#3f7f9a'); quad('paint', f(0, -1.3, y + 3.5), f(0, 1.3, y + 3.5), f(1.3, 1.3, y + 2.6), f(1.3, -1.3, y + 2.6), None, '#3f7f9a')
for s, t in ((1, 0), (-1, 0)): P = [f(1, -.4, y + 1.38), f(1, .4, y + 1.38), f(3.6, .4, y + .25), f(3.6, -.4, y + .25)]; quad('paint', *(P if s > 0 else P[::-1]), None, '#e0a02c')
g9 = Fr(c[0] + 6, c[1] + 5, .2); [bar('paint', g9(a, b_, y - .1), g9(a, 0, y + 2.4), .09, '#2f8f7c') for a in (-1.8, 1.8) for b_ in (-.8, .8)]; bar('paint', g9(-1.8, 0, y + 2.4), g9(1.8, 0, y + 2.4), .1, '#2f8f7c'); [(box3('paint', g9, a - .25, a + .25, -.12, .12, y + .5, y + .56, '#2b2c2d', 'nsewtb'), [bar('paint', g9(a + s, 0, y + .55), g9(a + s, 0, y + 2.4), .025, '#9aa2a6') for s in (-.22, .22)]) for a in (-.8, .8)]
# 배드민턴장: 청록 골판 지붕의 긴 건물
b_ = BLD[0]; c = b_['g'].centroid; y = YG(c.x, c.y); W9 = mass(b_['g'], 'cpanel', y - .8, y + 5.0, 'whroof', 0); gable('groofc', list(b_['q']), y + 5.0, 1.5, 'cpanel', .35)
_P = [np.array(D(*q), float) for q in b_['q']]; _r0, _r1 = (_P[0] + _P[3]) / 2, (_P[1] + _P[2]) / 2      # 청록 지붕을 덧씌운다
for p, q, a, e in ((_P[0], _P[1], _r0, _r1), (_P[2], _P[3], _r1, _r0)):
    o = (p - a) * .1; n = 16
    for i in range(n): t0, t1 = i / n, (i + 1) / n; u = lambda A_, B_, t: tuple(A_ + (B_ - A_) * t); v = [V3(u(p + o, q + o, t0), y + 5.05), V3(u(p + o, q + o, t1), y + 5.05), V3(u(a, e, t1), y + 6.75), V3(u(a, e, t0), y + 6.75)]; quad('paint', *v[::-1], None, '#3c6468' if i % 2 else '#426d70')
for w in W9:
    if w.L > 20: band(w, 'nglassd', 1.2, w.L - 1.2, y + 3.3, y + 4.4, .06); [w.box('paint', w.L * i / 8 - .12, w.L * i / 8 + .12, 0, .14, y - .6, y + 5, '#c9d0d4', 'frl') for i in range(9)]
s9 = max((w for w in W9 if w.L > 20), key=lambda w: w.n[1]); s9.pic('garaged', s9.L * .45, s9.L * .55, .1, y, y + 2.6); tx_(s9, 'badm', s9.L * .74, y + 2.1, .8, .12)
for t in (.2, .5, .8): q = (-1018 + 12 * t * 2, 219 + 11 * t * 2); PDH['공원 입구']['g'].buffer(-3).contains(Point(q)) and car(*q, -.7)
[lamp(*off(n, a, r)) for n, a, r in (('금호산 정상', 1.7, 6.3), ('동쪽 쉼터', .1, 6.3), ('운동 마당', 5.6, 6.9), ('서쪽 마당', .9, 5.8), ('터널 위 쉼터', 5.6, 4.2), ('숲 놀이터', 5.0, 7.2), ('차 돌리는 곳', .9, 6.4), ('공원 입구', 3.4, 12))]
for p in PT:                                            # 금호산길·터널 위 산책로 가로등
    if p['n'] not in ('금호산길', '터널 위 산책로'): continue
    for s in np.arange(18, p['L'] - 14, 46): a, e = [np.array(p['l'].interpolate(v).coords[0]) for v in (s, s + 1)]; n = np.array((-(e - a)[1], (e - a)[0])) / np.hypot(*(e - a)); lamp(*(a + n * (p['w'] / 2 + 1.6)))
for g in BLOCKS: k = g.area / 281586; forest(g, max(8, int(1500 * k)), 13.2)
out('gh', 'GeumhosanPark')
# ── 금호터널 입구 막음(임시): 콘크리트 벽에 어두운 굴 모양 둘. 진짜 굴이 들어오면 map_data.js의 "금호터널 입구 막음" 줄을 지운다 ──
for p in PORTALS:
    m, k = np.array(p['m']), np.array(p['k']); w = fw(p['a'], p['b'], tuple(m - k * 20)); y0 = min(float(v) for v in outer(*np.array([p['a'], p['b'], p['m']]).T)) / S; yt = p['top'] / S + 1.1; L = w.L
    w.box('rwall', -.6, L + .6, -.5, .25, y0 - 1.5, yt, None, 'frlt'); w.box('paint', -.8, L + .8, -.6, .45, yt - .1, yt + .45, '#c9c6bf', 'frltbk'); H = min(6.4, yt - y0 - 1.6)
    for s in (.27, .73):
        r = L * .195; cx = L * s; A = [(cx - r, y0 - .8), (cx + r, y0 - .8)] + [(cx + r * cos(t), y0 + H - r * .62 + r * .62 * sin(t)) for t in np.linspace(0, pi, 9)]
        for i in range(1, len(A) - 1): tri('paint', w.P(A[0][0], .3, A[0][1]), w.P(A[i][0], .3, A[i][1]), w.P(A[i + 1][0], .3, A[i + 1][1]), ((0, 0),) * 3, '#1b1d20')
        for a, b9 in zip(A[1:], A[2:] + A[:1]): bar('paint', w.P(a[0], .34, a[1]), w.P(b9[0], .34, b9[1]), .5, '#d8d5cc')
    w.sg('tun', L / 2 - 2.6, L / 2 + 2.6, .31, yt - 1.35, yt - .35)
out('mak', 'GeumhoTunnelCover')
