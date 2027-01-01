# ━━ 4. 인현상가(신성아파트)·진양상가 ━━
kit.PART[0] = '인현·진양상가'
for s in (1, -1):
    deckC('south', s, -1640, -1256, 'beamC', 'concW'); cap('barW', *sorted((s * 20, s * 35)), -1256, 1.1); walk('south', f'인현·진양상가 {"동" if s > 0 else "서"}쪽 데크', line(s * 22.6, -1636, -1260), 1.8); g_ = gaps('south', s)
    [(planter if int(z / 27) % 2 else bench)(s * 31.5, z) for z in np.arange(-1620, -1270, 27) if not any(g0 - 5 < z < g1 + 5 for g0, g1 in g_)]
# ── 인현 ──
z0, z1, *_ = BL['inhyeon']; YI = DK(-1580) + 8.0
low('inhyeon', -1, z0, z1, 20, ['print', 'box', 'shut', 'print', 'glass', 'print'], ['dong', 'kalla', None, 'kary', 'woojin', None, 'bind', 'pool', None]); low('inhyeon', 1, z0, z1, 20, ['box', 'print', 'glass', 'shut', 'print'], ['dong', None, 'diary', 'apr', None, 'bind', 'silk', None])
low('jinyang', -1, BL['jinyang'][0], BL['jinyang2'][1], 20, ['glass', 'flower', 'real', 'jewel', 'shut', 'flower', 'print'], ['seoulb', 'spf', 'hanarb', 'jew2', None, 'flowh', 'solom', None, 'wholes', 'gong', None]); low('jinyang', 1, BL['jinyang'][0], BL['jinyang2'][1], 20, ['print', 'flower', 'glass', 'jewel', 'cafe', 'box', 'flower'], ['apr', 'flowh', None, 'jew2', 'illc', 'menu', 'spf', None, 'honsu', None])
for s in (1, -1):
    w = side(s, z0, z1, 20); tube(w.P(0, .75, GY(s * 20, z0) + .5), w.P(w.L, .75, GY(s * 20, z1) + .5), .045, '#e8b820'); [tube(w.P(x, .75, GY(s * 20, z0 + (x / w.L if s < 0 else 1 - x / w.L) * (z1 - z0)) - .2), w.P(x, .75, GY(s * 20, z0 + (x / w.L if s < 0 else 1 - x / w.L) * (z1 - z0)) + .5), .045, '#e8b820') for x in np.arange(.5, w.L, 2.4)]
    upper(s, z0, z1, 20, YI, ['print', 'box', 'glass', 'print'], col='beamC', ps='beamC', br='brickD', w4='b4', sgs=['cat', None, 'dong', None, 'cat2'])
    w = side(s, z0, z1, 20); w.box('hotW', 0, w.L, -.2, .25, YI - .95, YI + .75, '#c9dbea', 'frltkb')
    w = end(s, *sorted((20, 20)), z0) if 0 else None
top('rfC', -20, 20, z0, z1, YI)
w = end(-1, -20, 20, z0); L = w.L; g, D = GY(0, z0), DK(z0); cs = [.4, 8.6, 17, L - .4]      # 북면(마른내로)
for c in cs: w.box('beamC', c - .4, c + .4, -.5, .2, g - .6, YI - .9, None, 'frl')
sign('sinv', w, cs[2], g + .7, .24); B = [(a + .4, b - .4) for a, b in zip(cs, cs[1:])]
for i, (a, b) in enumerate(B):
    m = (a + b) / 2; holes(w, 'belge' if i < 2 else 'beamC', a, b, g - .5, g + 3.0, [(a + .5, a + 2.6, g + .6, g + 2.7, 'sky'), (a + 2.9, a + 4.9, g + .6, g + 2.7, 'sky'), (b - 2.2, b - .5, g + .1, g + 2.5, 'doorg')] if i < 2 else [(a + .6, a + 2.6, g + .1, g + 2.7, None)] + [(a + 3.6, b - .4, g + .8, g + 2.5, 'd2')], .2)
    holes(w, 'beamC', a, b, g + 3.0, D - .3, [(a + .5, m - .2, g + 4.7, g + 5.9, 'd2'), (m + .2, b - .5, g + 4.7, g + 5.9, 'd2')], .15, sill='#d8d0b4'); ac(w, m, g + 4.45, .0); ac(w, b - 1, g + 4.4)
    holes(w, 'beamC', a, b, D - .3, D + 3.5, [(a + .3, b - .3, D + .1, D + 2.8, 'glass')], .3); holes(w, 'brickD', a, b, D + 3.5, YI - .9, [(a + .1, m, D + 4.55, D + 6.6, 'b4'), (m, b - .1, D + 4.55, D + 6.6, 'b4')], .2); sg('cat' if i % 2 else 'cat2', w, m, D + 5.2, -.14, b - a - .4); i < 2 and sg('jel', w, m, D + 3.65, .12, b - a - .2)
    w.box('beamC', a, b, 0, .15, g + 3.95, g + 4.15, None, 'ftb')
a, b = B[2]; w.box('mint', a + .5, a + 2.7, -2.2, -2.1, g, g + 2.9, None, 'f'); w.box('mint', a + .45, a + .6, 0, .06, g, g + 2.8, None, 'frl'); w.box('mint', a + 2.6, a + 2.75, 0, .06, g, g + 2.8, None, 'frl'); [w.box('concG', a + .6, a + 2.6, -.3 - .28 * (i + 1), -.3 - .28 * i, g, g + .17 * (i + 1), None, 'ft') for i in range(6)]
sg('ibk', w, 8.6, g + 2.95, .25, 15.5); sg('ibk2', w, 20.5, g + 2.95, .25, 5); sg('money', w, 6.4, g + 1.3, .05); w.box('hotW', -.2, L + .2, -.3, .3, YI - .95, YI + .8, '#c9dbea', 'frltkb'); letters(w, '신성아파트', FN['HAN'], 1.25, L / 2 + .5, YI - .55, .31, .12, '#2f5fb8', sp=.22)
slab(1, -20, 20, -1640, z0, 'deckp', 'beamC', 'beamC', .4, .9, 30); w = end(-1, -35, 35, -1640); D = DK(-1640)
for k, s_ in (('dpl', 7.2), ('ads', 12.2), ('golf', 17.1), ('ihs', 22.2), ('ybm', 26.5), ('semu', 30.7), ('sinb', 36.5)): sg(k, w, s_, D - 2.05, .05)
w.box('beamC', 9.2, 36, -.5, -.05, D - 1.0, D - .5, None, 'frlb')
# 신성아파트 6개 층
def apt(z0, z1, u, y0, n, fh, m, wk, bay, ww=1.9, wh=1.35, awnc=None, cg=0, acp=.45, ends=(1, 1), rail=None):
    H = y0 + n * fh
    for s in (1, -1):
        v = side(s, z0, z1, u); nb = round(v.L / bay); d = v.L / nb; holes(v, m, 0, v.L, y0, H, grid(0, v.L, nb, ww, y0, fh, .95, wh, n, wk), .15, sill='#e3e2dc'); [v.box('concW', 0, v.L, 0, .07, y0 + fh * j - .08, y0 + fh * j + .1, None, 'ftb') for j in range(n + 1)]
        for i in range(nb):
            x = d * (i + .5); i % 4 == 0 and pipe(v, d * i + .15, y0, H, .09, .06, '#c6cac8' if not awnc else '#3f8a72')
            for j in range(n):
                y = y0 + fh * j; r = RW.random(); awnc and r < .7 and awn(v, x - ww / 2 - .1, x + ww / 2 + .1, y + .95 + wh + .2, .6, .28, awnc); (j < 5 and r < cg) and cage(v, x - ww / 2 - .05, x + ww / 2 + .05, y + .85, y + .95 + wh + .05); RW.random() < acp and i < nb - 1 and ac(v, x + d * .5 - .05, y + .5, .05, True, .9)
    return H
ZT0, ZT1 = z0 + 14, z1 - 3; HI = apt(ZT0, ZT1, 16, YI, 6, 2.95, 'h4', 'w2', 3.6, awnc='#3f9a6a', acp=.5); top('rfW', -16, 16, ZT0, ZT1, HI); par(16, ZT0, ZT1, HI, .9); two('barD', ZT0, ZT1, 15.5, .6, lambda z: HI + .9); two('barD', ZT0, ZT1, -15.5, .6, lambda z: HI + .9); roofstuff(14, ZT0, ZT1, HI, 8); post('h4', P(0, -1590), 0, 8, 12, HI, HI + 3.4, None, 'frltk')
for s, z in ((-1, ZT0), (1, ZT1)):
    w = end(s, -16, 16, z); L = w.L; holes(w, 'h4', 0, L, YI, HI, [(a, a + 1.8, YI + 2.95 * j + .95, YI + 2.95 * j + 2.3, 'w2') for a in (1.2, 5.4, L - 7.2, L - 3) for j in range(6)], .15); [w.box('brickD', 8.2, L - 8.2, 0, .05, YI + 2.95 * j + .4, YI + 2.95 * j + 2.6, None, 'frltb') for j in range(6)]; [w.box('concW', 0, L, 0, .1, YI + 2.95 * j - .1, YI + 2.95 * j + .12, None, 'ftb') for j in range(7)]; [awn(w, a - .1, a + 1.9, YI + 2.95 * j + 2.5, .6, .28, '#3f9a6a') for a in (1.2, 5.4) for j in range(6)]; [ac(w, a, YI + 2.95 * j + .4, .05) for a in (4, L - 4.4) for j in range(6) if RW.random() < .6]; pipe(w, .2, YI, HI, .12, .09, '#3f8a72')
# ── 진양 ──
Z0, _1, *_ = BL['jinyang']; _2, Z1, *_ = BL['jinyang2']; YJ = max(DK(-1390), DK(-1262)) + 8.1; fh = 2.85
for s in (1, -1):
    upper(s, Z0, Z1, 20, YJ, ['flower', 'flower', 'jewel', 'flower', 'glass', 'print'], col='tileW', ps='concW', w4='d2', sgs=['flow', None, 'flowh', 'spf', None, 'jew2', None]); w = side(s, Z0, Z1, 20); w.box('concW', 0, w.L, 0, 1.9, YJ - .25, YJ + .05, None, 'frltb'); w.box('barW' if 0 else 'concW', 0, w.L, 1.75, 1.9, YJ, YJ + .9, None, 'frltk')
    [strut('paint', w.P(x, .05, YJ - 2.6), w.P(x, 1.75, YJ - .25), .18, .28, '#8fa0aa') for x in np.arange(1.5, w.L, 3.0)]
top('rfC', -20, 20, Z0, Z1, YJ)
HJ = apt(Z0 + 4, Z1 - 6, 15.5, YJ, 13, fh, 'tileW', 'w2', 3.3, ww=1.7, cg=.45, acp=.5); um = -1.5; HK = HJ + fh
top('rfC', -15.5, 15.5, Z0 + 4, Z1 - 6, HJ); par(15.5, Z0 + 4, Z1 - 6, HJ, .9, 'tileW'); roofstuff(13, Z0 + 10, -1400, HJ, 9); post('tileW', P(0, -1470), 0, 9, 14, HJ, HJ + 4, None, 'frltk')
v = side(1, -1386, Z1 - 6, 15.6); holes(v, 'tileW', 0, v.L, HJ, HK, grid(0, v.L, round(v.L / 3.3), 1.7, HJ, fh, .9, 1.3, 1, 'w2'), .15); v = side(-1, -1386, Z1 - 6, -um); v.face('tileW', 0, v.L, HJ, HK, 0, v0=0); top('rfG', um, 15.6, -1386, Z1 - 6, HK); v = end(-1, um, 15.6, -1386); v.face('tileW', 0, v.L, HJ, HK, 0, v0=0); post('tileW', P(7, -1330), 0, 7, 9, HK, HK + 3.6, None, 'frltk'); antenna(3, -1290, HK)
w = end(-1, -15.5, 15.5, Z0 + 4); L = w.L; holes(w, 'tileW', 0, L, YJ, HJ, [(a, a + 1.6, YJ + fh * j + .95, YJ + fh * j + 2.25, 'w2') for a in (1, 4.2, L - 5.8, L - 2.6) for j in range(13)] + [(L / 2 - 1.5, L / 2 + 1.5, YJ + fh * j + 1.1, YJ + fh * j + 2.3, 'w4') for j in range(13)], .15); w.box('pink', 7.2, 8.0, 0, .05, YJ, HJ, None, 'frl'); w.box('pink', L - 8, L - 7.2, 0, .05, YJ, HJ, None, 'frl')
w = end(-1, -20, 20, Z0); w.face('spray', 0, w.L, GY(0, Z0) - .5, YJ, 0, v0=0); [win(w, 'dark', a, a + 4, DK(Z0) + .3, DK(Z0) + 2.6, .03) for a in (3, 10.5, 18)]
w = end(1, -20, 20, BL['inhyeon'][1]); w.face('beamC', 0, w.L, GY(0, -1524) - .5, YI, 0, v0=0); [win(w, 'w2g', a, a + 2, DK(-1524) + y, DK(-1524) + y + 1.4, .03) for a in (2, 6, 10, 14, 18, 22) for y in (1, 4.6)]
# 남면 탑: 흰 타일 | 분홍 | 회색 | 흰 | 들어간 진회 발코니 칸 | 분홍 | 흰 (오른쪽이 한 층 높다)
w = end(1, -15.5, 15.5, Z1 - 6); L = w.L; X_ = [0, .13 * L, .18 * L, .24 * L, .45 * L, .60 * L, .72 * L, L]; J = range(13); y = lambda j: YJ + fh * j
def col_(m, a, b, H, xs, k='w2', ww=1.5, wh=1.2, top__=HJ): holes(w, m, a, b, YJ, top__, [(x - ww / 2, x + ww / 2, y(j) + 1.0, y(j) + 1.0 + wh, k) for x in xs for j in H], .14, sill='#dddcd6')
col_('tileW', X_[0], X_[1], J, [1.35]); col_('pink', X_[1], X_[2], J, [], top__=HJ); col_('h2', X_[2], X_[3], J, [(X_[2] + X_[3]) / 2], 'small', .7, .9); col_('tileW', X_[3], X_[4], J, [X_[3] + 1.1, X_[4] - 1.15], ww=1.55)
col_('pink', X_[5], X_[6], range(14), [(X_[5] + X_[6]) / 2], ww=1.3, top__=HK); holes(w, 'tileW', X_[6], L, YJ, HK, [(X_[6] + .6, L - .6, y(0) + .7, y(0) + 2.5, 'big')] + [(x - .75, x + .75, y(j) + 1, y(j) + 2.2, 'w2') for x in (X_[6] + 1.35, L - 1.4) for j in range(1, 14)], .14, sill='#dddcd6')
a, b = X_[4], X_[5]; w.box('paint', a, b, -1.5, -1.4, YJ, HK, '#8f9296', 'f'); [w.box('tileW', *q, -1.4, 0, YJ, HK, None, f) for q, f in (((a - .02, a), 'r'), ((b, b + .02), 'l'))]
for j in range(14): w.box('paint', a, b, -1.4, .0, y(j) - .12, y(j) + .95, '#4a4d54', 'ftb'); win(w, 'w4', a, (a + b) / 2, y(j) + .95, y(j) + 2.45, -.9); win(w, 'w4', (a + b) / 2, b, y(j) + .95, y(j) + 2.45, -.9); w.box('paint', a - .1, b + .1, -.1, .75, y(j) - .2, y(j) - .05, '#5d6067', 'frltb')
w.face('hotW', X_[5], L, HK, HK + .1); w.box('hotW', X_[4], L, -.3, .12, HK, HK + 1.1, None, 'frltk'); [win(w, 'ofc', X_[5] + .3 + (L - X_[5] - .6) / 3 * i, X_[5] + .3 + (L - X_[5] - .6) / 3 * (i + 1), HJ + 1.0, HJ + 2.3, .03) for i in range(0)]
w.box('hotW', 0, X_[4], -.3, .1, HJ - .1, HJ + 1.35, None, 'frltk'); letters(w, '진양꽃상가', FN['HAN'], 1.15, X_[4] / 2, HJ + .12, .1, .12, ['#3f7a4a', '#3f7a4a', '#d2382f', '#3f7a4a', '#3f7a4a'], sp=.12)
for x in (X_[3] + 1.1, X_[4] - 1.15, X_[6] + 1.35, L - 1.4, 1.35):
    for j in range(1, 13): RW.random() < .5 and ac(w, x + (1.05 if x < L - 2 else -1.05), y(j) + .5, .04, True, .85); j < 5 and RW.random() < .7 and cage(w, x - .8, x + .8, y(j) + .95, y(j) + 2.25, 0, .35)
[strut('paint', w.P(x, .1, YJ), w.P(x, .1, HJ), .07, .07, '#c9ccca') for x in (X_[1] + .1, X_[3] + .05, X_[6] + .1)]
# 남면 포디움: 둥근 기둥 5, 3·4층 높은 개구부, 겹 처마, 박공
w = end(1, -20, 20, Z1); L = w.L; g, D = GY(0, Z1), DK(Z1); cx_ = [.9, 7.2, 12.8, 18.4, L - .9]; yh = YJ - 1.6
holes(w, 'tileW', 0, L, D - 1.2, yh, [(a + .75, b - .75, D + .15, D + 3.75, 'dark') for a, b in zip(cx_, cx_[1:])], .5); [w.box('hotW', a + .6, b - .6, 0, .25, D + 3.75, D + 3.95, None, 'ftb') for a, b in zip(cx_, cx_[1:])]
for c in cx_: cyl('tileW', w.raw(c, .25), g - .5, yh, .56, .56, 20, None, False); cyl('paint', w.raw(c, .25), yh - .55, yh - .05, .6, .6, 20, '#7f9f52'); cyl('paint', w.raw(c, .25), D + .1, D + .4, .6, .6, 20, '#7f9f52')
for o, p, q, c in ((.85, yh, yh + .22, '#7b7f84'), (1.05, yh + .22, yh + .4, '#5d6167'), (1.2, yh + .4, yh + .55, '#8b8f93'), (1.05, yh + .55, yh + 1.65, '#dccf9a'), (1.25, yh + 1.65, yh + 1.85, '#6b6f74')): w.box('paint', -.3, L + .3, -.4, o, p, q, c, 'frltb')
[w.box('paint', x, x + .05, 1.05, 1.08, yh + .55, yh + 1.65, '#c2b47c', 'frl') for x in np.arange(.5, L, 1.25)]
for s in (1, -1): v = side(s, Z1 - 7, Z1, 20); v.box('paint', 0, v.L, -.2, 1.0, yh + .55, yh + 1.65, '#dccf9a', 'frltb'); v.box('paint', 0, v.L, -.2, 1.2, yh + 1.65, yh + 1.85, '#6b6f74', 'frltb')
c = L / 2; gw, gy, gt = 4.9, yh + .05, YJ + 4.6; sh = yh + 2.3; pg = Polygon([(-gw, gy), (gw, gy), (gw, sh), (0, gt), (-gw, sh)]).difference(Point(0, gy).buffer(2.55, 24)).difference(box(-9, gy - 9, 9, gy)); extr(w, pg, c, 0, 1.0, .5, '#f0efea', lambda a, b: (c + a, b))      # 흰 박공
for a_, b_ in (((-gw - .35, sh - .15), (0, gt + .18)), ((0, gt + .18), (gw + .35, sh - .15))): strut('paint', w.P(c + a_[0], 1.35, a_[1]), w.P(c + b_[0], 1.35, b_[1]), 1.1, .3, '#5f646a', 'lrtbe')
for r0, r1, o, cc in ((2.95, 2.55, 1.62, '#8d9297'), (2.6, 2.2, 1.45, '#b7bbbd'), (2.25, 1.85, 1.28, '#8d9297')): extr(w, Point(0, gy).buffer(r0, 24).difference(Point(0, gy).buffer(r1, 24)).difference(box(-9, gy - 9, 9, gy)), c, 0, o - .5, .5, cc, lambda a, b: (c + a, b))
w.box('paint', c - 1.9, c + 1.9, .6, .7, gy, gy + 1.9, '#4d5256', 'f')
letters(w, 'World Pet 21', FN['MYEONG'], 1.35, c, gy + 3.25, 1.52, .14, ['#56687c'] * 6 + ['#3f9a92'] * 4 + ['#d2382f'] * 2, arc=3.5)
letters(w, '귀금속시계도매', FN['HAN'], 1.25, 7.0, yh - 1.55, .9, .16, ['#3f4f4a'] * 5 + ['#c0392b'] * 2, sp=.03, mw=8.6, back=True); letters(w, '진양꽃상가', FN['HAN'], 1.3, 19.2, yh - 1.55, .9, .16, ['#3f4f4a', '#3f4f4a', '#c0392b', '#3f4f4a', '#3f4f4a'], sp=.08, back=True); letters(w, 'METRO', FN['CINZ'], .6, 2.4, yh + .85, 1.08, .06, '#8a744a'); letters(w, 'LEISURE TOWN', FN['CINZ'], .6, L - 3.4, yh + .85, 1.08, .06, '#8a744a')
# 2층 데크 띠: 흰 타일 + 위아래 연두띠, 간판줄
slab(1, -20, 20, Z1, -1256, 'deckp', 'tileW', 'beamC', .4, 1.0, 30); w = end(1, -35.5, 35.5, -1255.6); L = w.L; D = DK(-1256); w.box('tileW', 0, L, -.35, .25, D - 1.75, D + 1.05, None, 'frltkb'); w.box('paint', -.02, L + .02, -.37, .29, D + .7, D + 1.1, '#7fa84a', 'frltkb'); w.box('paint', -.02, L + .02, -.37, .29, D - 1.8, D - 1.45, '#7fa84a', 'frltkb')
for s in (1, -1): v = side(s, -1290 if s < 0 and False else -1268, -1255.6, 35.5); v.box('tileW', 0, v.L, -.35, 0, D - 1.75, D + 1.05, None, 'ftkb'); v.box('paint', 0, v.L, -.37, .04, D + .7, D + 1.1, '#7fa84a', 'ftkb'); v.box('paint', 0, v.L, -.37, .04, D - 1.8, D - 1.45, '#7fa84a', 'ftkb')
for k, x, yy, m in (('hana1', 2.5, -1.35, 4.2), ('sport', 10.6, -.55, 10.8), ('blank', 10.6, -1.42, 9), ('honsu', 20.4, -.45, 6.6), ('nomad', 20.4, -1.38, 4.4), ('hoji', 26.4, -.9, 3.9), ('goob', 33.2, -1.42, 9.4), ('mn', 31.2, -.55, 5.6), ('chr', 40.9, -.95, 5), ('flow', 36.3, -.5, 3.9)): sg(k, w, x, D + yy, .32, m)
sg('gong', w, 5.9, D - 1.3, .34, 1.9)
# 1층: 파리바게뜨·귀금속 상가, 둥근 투명 지붕, 갈색 계단, 세로 간판
w = end(1, -20, 20, Z1); L = w.L; w.face('tileW', 0, L, g - .5, D - 1.1, -.9, v0=0); [shop(w, k, a, b, g + .1, g + 3.2, -.86) for k, a, b in (('jewel', .9, 6.9), ('cafe', 7.6, 12.4), ('jewel', 13.2, 18), ('flower', 18.8, L - .9))]; sg('paris', w, 10, g + 3.35, -.7); sg('jew2', w, 15.8, g + 3.3, -.7, 5.2); sg('wholes', w, 22, g + 3.3, -.7, 5.4)
for i in range(18): w.box('wood', 19.2, 22.4, -.8 + .0 + .29 * (17 - i), -.8 + .29 * (18 - i), g - .3, g + .17 * (i + 1), None, 'frlt')
w_ = end(1, -35, 35, -1256.4)
for s, k, k2 in ((1, 'flowv', 'nomv'), (-1, 'flowv', 'room')): p = P(s * 33.6, -1257.6); cyl('tileW', p, GY(s * 33.6, -1257) - .5, D - 1.7, .55, .55, 20, None, False); v = cw((P(s * 33.6, -1255.7)[0], P(s * 33.6, -1255.7)[1]), 0, 1.1); sign(k, v, .55, GY(s * 33.6, -1256) + 1.2, .05); v = cw((P(s * 20.9, -1256.2)[0], P(s * 20.9, -1256.2)[1]), 0, 1.1); sign(k2, v, .55, GY(s * 21, -1256) + 1.2, .05)
for u in (-20.9, -7, 7, 20.9): cyl('tileW', P(u, -1257.6), GY(u, -1257) - .5, D - 1.7, .55, .55, 20, None, False)
w = cw(P(-15, -1250), 0, 3.6); gy = GY(-15, -1250); A = np.linspace(0, pi, 11); f = lambda t, o: w.P(1.8 - 1.8 * cos(t), o, gy + 1.9 + 1.8 * sin(t))      # 에스컬레이터 둥근 투명 지붕
for a, b in zip(A, A[1:]): quad('glass', f(b, 2.5), f(a, 2.5), f(a, -3.5), f(b, -3.5)); [strut('paint', f(a, o), f(b, o), .09, .09, '#d9dcdc') for o in (2.5, .5, -1.5, -3.5)]
[w.box('glass', x, x + .02, -3.5, 2.5, gy + .1, gy + 1.9, None, 'rl') for x in (0, 3.6)]; w.box('paint', 0, 3.6, 2.3, 2.5, gy + 2.0, gy + 2.95, '#2456b0', 'frltkb'); sg('cafe', w, 1.8, gy + 2.02, 2.52, 3.4, .9); [strut('paint', w.P(x, 2.2, gy + .2), w.P(x, -3.6, gy + 3.4), .7, .5, '#4a4d52') for x in (.95, 2.6)]
v = side(-1, Z1 - 8, Z1, 20.2); sg('seoulb', v, 2.5, GY(-20, Z1) + 2.6, .1, 4.6); v = side(1, Z1 - 8, Z1, 20.2); sg('flowh', v, 2.5, GY(20, Z1) + 2.9, .1); proj('seoulr', -1, 20.5, -1290, 2.4); proj('rent', -1, 20.5, -1330, 1.9); proj('seoulp', -1, 20.5, -1268, 1.9); proj('rent', 1, 20.5, -1400, 1.9); proj('flowv', 1, 20.5, -1345, 1.6); proj('room', 1, 20.5, -1310, 1.9); proj('sambv' if 0 else 'room', -1, 20.5, -1440, 1.9)
p = P(37.5, -1352.4); sg('flowh', cw(p, 0, 2.6), 1.3, GY(37.5, -1352) + 3.2, .1, 2.5); elevator(1, -1350)
[stair('south', *q, 'wood', 'barD') for q in STAIR['south']]
for s, z, d in STAIR['south']: [tube(V(s * (37.3 + k), z + d * 9, GY(s * 37, z + d * 9)), V(s * 37.3, z + d * 4, DK(z) - 1.6), .11, '#55585f', 10) for k in (-2.4, 2.4)]
done('south', 'InhyeonJinyang')
