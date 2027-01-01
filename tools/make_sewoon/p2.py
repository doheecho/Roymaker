# ━━ 2. 다시세운보행교 + 청계·대림상가 ━━
kit.PART[0] = '청계·대림상가'
for a, b in ((-35.2, -32.7), (-31.3, -28.8)):             # 은청색 상자보 두 개, 사이 틈에 가로보
    top('alu', a + .5, b - .5, -2464, -2376, lambda z: DK(z) - 1.45, None, True)
    for u, du in ((a, .5), (b, -.5)):
        for p, q in zip(np.linspace(-2464, -2376, 8), np.linspace(-2464, -2376, 8)[1:]):
            A, B = (p, q) if u == a else (q, p); uv = [(A / S / 3, 1), (B / S / 3, 1), (B / S / 3, .55), (A / S / 3, .55)]; quad('alu', V(u + du, A, DK(A) - 1.45), V(u + du, B, DK(B) - 1.45), V(u, B, DK(B) - .1), V(u, A, DK(A) - .1), uv)
top('deckp', -35.2, -28.8, -2464, -2376, DK); rib('alu', -1, -2464, -2376, 35.2, lambda z: DK(z) - .12, lambda z: DK(z) + .14); rib('alu', 1, -2464, -2376, -28.8, lambda z: DK(z) - .12, lambda z: DK(z) + .14)
for z in np.arange(-2458, -2378, 9): w = end(1, -32.8, -31.2, z); w.box('alu', 0, w.L, -.2, .2, DK(z) - 1.3, DK(z) - .5, None, 'fkb')
for u in (-35, -29): two('barW', -2464, -2376, u, 1.15); [beam('paint', V(u, a, DK(a) + 1.2), V(u, b, DK(b) + 1.2), .08, .07, '#dfe2e2') for a, b in zip(np.linspace(-2464, -2376, 6), np.linspace(-2464, -2376, 6)[1:])]
for z in (-2461, -2377):                                  # 다리를 벌린 흰 기둥
    for u in (-22, -37.5): post('alu', P(u, z), 0, .9, 1.1, GY(u, z) - .8, DK(z) - 1.1, None, 'frlk')
    w = end(1, -38, -21.5, z); w.box('alu', 0, w.L, -.55, .55, DK(z) - 2.2, DK(z) - 1.3, None, 'frltkb')
walk('mid', '다시세운보행교', line(-32, -2468, -2372), 2.2)
# 청계천 북쪽 둑의 흰 지그재그 계단탑
g, D = GY(-39, -2470), DK(-2466); nf = 4; hf = (D - g) / nf
for i in range(nf):
    za, zb = (-2480, -2466) if i % 2 == 0 else (-2466, -2480); u = -38.2 if i % 2 == 0 else -40.8; A, B = V(u, za, g + hf * i), V(u, zb, g + hf * (i + 1)); strut('alu', (A[0], A[1] - .1, A[2]), (B[0], B[1] - .1, B[2]), 1.5, .22); [strut('barW', V(u + k, za, g + hf * i + .55), V(u + k, zb, g + hf * (i + 1) + .55), .02, 1.05) for k in (-1.15, 1.15)]
    w = end(1, -42, -37, zb); w.box('alu', 0, w.L, -.9 if zb > za else -.9, .9, g + hf * (i + 1) - .25, g + hf * (i + 1), None, 'frltkb')
for u in (-42, -37):
    for z in (-2481, -2465): cyl('paint', P(u, z), g - .4, D + .2, .12, .12, 8, '#e3e6e6')
# 옆면: 산림동 쪽
for k, KL, SL_, SR in (('cheonggye', ['tool', 'lamp', 'tool', 'box', 'lamp', 'shut'], ['bhose', 'swt', None, 'kanal', 'bogm', 'sunl', 'acad', None], ['swt', None, 'kanal', 'bhose', 'sunl', None, 'bogm']), ('daerim', ['lamp', 'led', 'tool', 'elec', 'lamp', 'shut', 'box'], ['acad', 'oz', None, 'eulji', 'donk', 'obok', 'taey', 'samb', None, 'samj', 'sunl', 'acad', 'oz'], ['samb', 'taey', None, 'obok', 'eulji', 'oz', 'donk', None, 'samj', 'acad'])):
    z0, z1, *_ = BL[k]; low('cheong', -1, z0, z1, 20, KL, SL_); low('cheong', 1, z0, z1, 20, KL[2:] + KL[:2], SR)
YP = DK(-2230) + 10.0; zo = -2112; zn = -2352
for s in (1, -1):
    upper(s, zn, zo, 20, YP, ['lamp', 'elec', 'print', 'cafe', 'led', 'tool'], y5=DK(-2230) + 6.9, w5='t4', sgs=[None, 'bogm', None, 'taey', None, 'oz'], ac_=.4); deckC('mid', s, -2376, -2088)
    cap('barW', *sorted((s * 20, s * (29 if s < 0 else 35))), -2376, 1.1); cap('barW', *sorted((s * 20, s * 29)), -2088, 1.1); g_ = gaps('mid', s)
    [cube(s, z, i) for i, z in enumerate(np.arange(-2330, -2100, 17)) if i % 4 != 1 and not any(g0 - 6 < z < g1 + 6 for g0, g1 in g_)]; [(planter if int(z / 24) % 2 else bench)(s * 30.5, z) for z in np.arange(-2345, -2100, 24)]
    for a, b in (((-2372, -2156) if s > 0 else (-2326, -2092)),): walk2(s, a, b)
    walk('mid', f'청계·대림상가 {"동" if s > 0 else "서"}쪽 데크', line(s * 24.5, -2372, -2092)); v = side(s, zn, -2092, 20); v.box('concW', 0, v.L, -.25, .05, YP, YP + .8, None, 'ftk')
top('rfC', -20, 20, zn, -2092, YP)
# 청계 북면: 데크 앞머리 + 노란 부림산업 간판줄
slab(1, -20, 20, -2376, -2352, 'deckp', 'concG', 'concG', .42, .9, 6); cap('barW', -20, 20, -2376, 1.1); [shoulder(1, -2374, u) for u in (-18, -6, 6, 18)] if 0 else [post('concW', P(u, -2374), 0, .85, .85, GY(u, -2374) - .5, DK(-2374) - .9, None, 'frlk') for u in (-18.8, -6.3, 6.3, 18.8)]
w = end(-1, -20, 20, -2376); D = DK(-2376); w.box('concW', 0, w.L, -.1, .05, D - 1.0, D + .05, None, 'frlb'); sg('scg', w, 6.4, D - .95, .12, 12.4); sg('bulim', w, 19.2, D - 1.55, .14, 12.4); sg('bhose', w, 22, D - 2.7, .12)
w = end(-1, -20, 20, -2362); g = GY(0, -2362); L = w.L
for i, (a, b, k) in enumerate(((.5, 6.6, 'tool'), (7.2, 12.6, 'box'), (13.2, 18.6, 'tool'), (19.2, 25.1, 'tool'))): shop(w, k, a, b, g + .1, g + 3.1, -.3); w.box('concW', a - .6, a, -.4, .05, g - .5, D - .4, None, 'frl'); sg(('bhose', 'samj', 'swt', 'bsan')[i], w, (a + b) / 2, g + 3.2, .1, 5.2, 1.5)
w.box('concW', 25.1, L, -.4, .05, g - .5, D - .4, None, 'frl'); holes(w, 'brickO', .0, L, g + 3.1, D - .3, [(a, a + 2.2, g + 4.9, g + 6.3, 'w2g') for a in (1.4, 4, 8, 10.4, 14, 16.4, 20, 22.6)], .15, -.02)
w = end(-1, -20, 20, zn); D = DK(zn); holes(w, 'concW', 0, L, D - .3, YP, [(1, 7.8, D + .1, D + 2.8, 'cafe'), (9, 16.4, D + .1, D + 2.8, 'print'), (17.6, 24.4, D + .1, D + 2.8, 'lamp')] + grid(.6, L - .6, 6, 3.5, D + 4.3, 3.5, 0, 1.45, 1, 'al4') + grid(.6, L - .6, 6, 3.7, D + 7.7, 3, 0, 1.3, 1, 't4'), .25); [w.box('concW', x - .3, x + .3, -.3, .25, D - .3, YP + .3, None, 'frlt') for x in (.3, 8.4, 17.1, L - .3)]; letters(w, '청계상가', FN['HAN'], 1.5, L / 2, YP - .5, .3, .24, '#ecebe4', back=True)
# 윗몸(아파트·사무실 층): 흰 바닥판 줄 + 붉은 벽돌 칸
def slabtower(z0, z1, u, y0, n, fh, wk='al4', bay=4.0, m='brickO'):
    H = y0 + n * fh
    for s in (1, -1):
        v = side(s, z0, z1, u); nb = round(v.L / bay); d = v.L / nb; holes(v, m, 0, v.L, y0, H, grid(0, v.L, nb, d * .62, y0, fh, .95, 1.4, n, wk), .15, sill='#d8d5cb'); [v.box('concW', 0, v.L, 0, .12, y0 + fh * j - .16, y0 + fh * j + .2, None, 'ftb') for j in range(n + 1)]; [v.box('concW', d * i - .14, d * i + .14, 0, .09, y0, H, None, 'frl') for i in range(0, nb + 1)]
        [ac(v, d * (i + .5) + d * .41, y0 + fh * j + .35, .05, True, .9) for i in range(nb - 1) for j in range(n) if RW.random() < .42]
    return H
H1 = slabtower(-2346, -2286, 16.5, YP, 3, 3.1); H2 = slabtower(-2278, -2124, 16.5, YP, 7, 3.0)
for s, z, H, n, fh in ((-1, -2346, H1, 3, 3.1), (1, -2286, H1, 3, 3.1), (-1, -2278, H2, 7, 3.0)):
    w = end(s, -16.5, 16.5, z); holes(w, 'concC', 0, w.L, YP, H, [(a, a + 1.5, YP + fh * j + 1, YP + fh * j + 2.3, 'w2') for a in (2, 5, w.L - 6.5, w.L - 3.5) for j in range(n)], .15); [w.box('concW', 0, w.L, 0, .1, YP + fh * j - .1, YP + fh * j + .2, None, 'ftb') for j in range(n + 1)]
for z0, z1, H, r in ((-2346, -2286, H1, 'rfW'), (-2278, -2124, H2, 'rfG')): top(r, -16.5, 16.5, z0, z1, H); par(16.5, z0, z1, H, .9); roofstuff(15, z0, z1, H, 9)
post('concC', P(4, -2180), 0, 8, 10, H2, H2 + 4.5, None, 'frltk'); post('concC', P(-4, -2250), 0, 9, 8, H2, H2 + 4, None, 'frltk')
w = end(1, -16.5, 16.5, -2124); L = w.L; fh = 3.0             # 대림 남쪽 윗몸: 크림색 계단탑 + 노란 톱니 + 지그재그 모자이크 + 붉은 벽돌
c0, c1 = L * .30, L * .84; w.face('brickO', 0, c0, YP, H2, 0, v0=0); [w.box('hotW', 0, c0, 0, .14, YP + fh * j - .1, YP + fh * j + 1.15, None, 'fbt') for j in range(7)]; w.box('hotW', 0, .5, 0, .15, YP, H2, None, 'frl')
w.box('concC', c0, c1, 0, .9, YP - 1.2, H2 + 4.5, None, 'frltb'); w.face('mosa', c0 + 4.3, c0 + 6.8, YP - .6, H2 + 4.2, .93); [w.box('concW', c0 + 4.15 + k, c0 + 4.3 + k, .9, 1.02, YP - .7, H2 + 4.3, None, 'frl') for k in (0, 2.65)]
for j in range(int((H2 - YP + 5) / .8)): q = .18 if j % 2 else .42; w.box('paint', c0 - .01, c0 + q, .9, .96, YP - .9 + .8 * j, YP - .1 + .8 * j, '#e6b53a', 'fr'); w.box('paint', c1 - q, c1 + .01, .9, .96, YP - .9 + .8 * j, YP - .1 + .8 * j, '#e6b53a', 'fl')
[w.box('brickO', c0 + 8.2, c0 + 10.6, .9, .96, YP + fh * j + .9, YP + fh * j + 2.5, None, 'frltb') for j in range(7)]; holes(w, 'brickO', c1, L, YP, H2, [(c1 + .7, c1 + 2.2, YP + fh * j + .95, YP + fh * j + 2.3, 'w2') for j in range(7)], .15); [w.box('concW', c1, L, 0, .12, YP + fh * j - .1, YP + fh * j + .25, None, 'ftb') for j in range(8)]
# 대림 남면(을지로)
w = end(1, -20, 20, -2092); L = w.L; g, D = GY(0, -2092), DK(-2092); h5 = D + 5.9; cs = [.35, 8.65, 16.95, L - .35]
for c in cs: w.box('mint', c - .4, c + .4, -.8, .1, g - .5, D - 1.3, None, 'frlk'); w.box('concW', c - .4, c + .4, -.8, .12, D - 1.3, YP + .2, None, 'frltk')
for s in (1, -1): v = side(s, -2104, -2092, 20); [v.box('mint', x, x + .8, -.8, 0, g - .5, D - 1.3, None, 'frlk') for x in ((0,) if s < 0 else (v.L - .8,))]
w.box('concW', -.2, L + .2, -1, .45, D - 1.35, D + .12, None, 'frltb'); letters(w, '대림상가', FN['HAN'], 1.15, L / 2 - 3.6, D - 1.12, .46, .16, '#fbfbf7', sp=.06); letters(w, 'DAELIMSANGGA', FN['BK'], .72, L / 2 + 4.2, D - .95, .46, .12, '#fbfbf7', sp=.02)
w.face('glass', 0, L, D + .1, D + 1.25, .3); hp(w, 0, L, D + 1.28, .3, .04, '#c9cdcd')
for x in np.arange(.8, L, 1.5): RW.random() < .6 and blob(*w.P(x, .0, D + .2), .36, .95, pick(GRN))
top('deckp', -20, 20, zo, -2092, lambda z: DK(z) + .03); q = [V(u, z, y) for u, z, y in ((-20, -2092, h5 + .2), (20, -2092, h5 + .2), (20, zo, h5 - 1.6), (-20, zo, h5 - 1.6))]; quad('corr', q[3], q[2], q[1], q[0], ((0, 0), (6, 0), (6, 3), (0, 3)))      # 비스듬한 골판 천장
for a, b in zip(cs, cs[1:]):
    a, b = a + .4, b - .4; w.box('concW', a, b, -.6, .15, h5, h5 + 1.0, None, 'ftb'); m = (a + b) / 2; holes(w, 'concW', a, b, h5 + 1.0, YP, [(a + .05, m, h5 + 1.05, YP - .75, 't4'), (m, b - .05, h5 + 1.05, YP - .75, 't4')], .2); [w.box('concW', m + k * 2 - .07, m + k * 2 + .07, -.2, .02, h5 + 1, YP - .7, None, 'frl') for k in (-1, 0, 1)]
w.box('concW', -.2, L + .2, -.3, .5, YP - .75, YP + .15, None, 'frltb'); sg('tax', w, cs[0] + 3, h5 + 2.1, -.1); sg('boot', w, cs[2] + 4.2, YP - .7, .52, 6, .8)
for s in (1, -1): v = side(s, zo, -2092, 20); holes(v, 'concW', 0, v.L, h5, YP, [(.9, v.L / 2 - .2, h5 + 1.05, YP - .75, 't4'), (v.L / 2 + .2, v.L - .9, h5 + 1.05, YP - .75, 't4')], .2); [v.box('concW', x, x + .5, -.5, .1, D, h5, None, 'frlk') for x in (v.L / 2 - .25,)]
v = end(1, -20, 20, zo); holes(v, 'concC', 0, L, D - .2, h5 + .2, [(1, 8, D + .1, D + 2.8, 'lamp'), (9.4, 15.6, D + .1, D + 2.9, 'glass'), (17, 24.5, D + .1, D + 2.8, 'led')], .2); sg('sunl', v, 4.5, D + 2.9, .1); sg('bogm', v, 20.6, D + 2.9, .1)
v = end(1, -20, 20, -2100); [shop(v, k, a, a + 7.2, g + .1, g + 3.1, .01) for a, k in ((.9, 'lamp'), (9.2, 'glass'), (17.5, 'led'))]; v.face('concW', 0, L, g - .5, D - .4, -.01); sg('sunl', v, 4.6, g + 3.2, .1, 5); sg('oz', v, 21, g + 3.2, .1, 5); sg('rest', v, 12.8, g + 3.2, .1)
# 청록 유리 승강기탑(철골 X 가새)
p = P(-17, -2087.6); y0, y1 = GY(-17, -2087) - .3, YP - 1.2; c = '#4e6d6a'
for an in (0, pi / 2, pi, -pi / 2):
    q = (p[0] - sin(an) * 1.45 * S, p[1] + cos(an) * 1.45 * S); v = cw(q, an, 2.9); v.face('glass', 0, 2.9, y0, y1); v.box('paint', -.08, .08, -.08, .08, y0, y1, c, 'frlk'); n = 5; hh = (y1 - y0) / n
    for j in range(n): v.box('paint', 0, 2.9, -.06, .06, y0 + hh * (j + 1) - .14, y0 + hh * (j + 1), c, 'ftbk'); strut('paint', v.P(.05, 0, y0 + hh * j), v.P(2.85, 0, y0 + hh * (j + 1)), .09, .09, c); strut('paint', v.P(2.85, 0, y0 + hh * j), v.P(.05, 0, y0 + hh * (j + 1)), .09, .09, c)
post('paint', p, 0, 3.1, 3.1, y1, y1 + .25, '#5f7f7c', 'frltkb'); post('paint', p, 0, 1.9, 1.9, y0 + 3.6, y0 + 6, '#dfe3e3', 'frltkb')
for s, z in ((-1, -2362), (1, -2362)): w = cw((P(s * 32.2, -2370)[0], P(s * 32.2, -2370)[1] - .42 * S), pi, 1); s < 0 and sign('sambv', w, .5, GY(s * 32.2, z) + 2.4, .03)
proj('acadv', -1, 21.2, -2246, 1.5)
[stair('mid', *q) for q in STAIR['mid']]; elevator(1, -2340); done('mid', 'SewoonMid')
