# ━━ 1. 북쪽: 다시세운광장 + 세운상가 ━━
kit.PART[0] = '세운상가'; z0, z1 = -2750, -2674; ya = lambda z: max(GY(-20, z), GY(20, z)) + 3.3 * max(0, (z - z0 - 8) / (z1 - z0 - 8)); yt = ya(z1)
top('plz', -19.5, 17, z0, z1, ya); top('plz', -19.5, 17, z1, -2663, yt); yl = lambda z: ya(z) if z < z1 else yt
for s, u in ((-1, 19.5), (1, 17)):                        # 경사로 옆: 아래는 기둥과 보로 뚫리고 안쪽에 유적 전시실 유리
    U = s * u; zo = z0 + 8 + (z1 - z0 - 8) * .62; rib('concW', s, z0, zo, u, lambda z: GY(U, z) - .6, lambda z: ya(z) + .12); rib('concW', s, zo, -2663, u, lambda z: yl(z) - .75, lambda z: yl(z) + .12); two('barW', z0 + 26, -2663, U, 1.1, yl)
    rib('paint', s, zo, -2663, u - 2.6, lambda z: GY(U, z) - .5, lambda z: yl(z) - .3, col='#26282a'); top('concG', *sorted((U, U - s * 2.6)), zo, -2663, lambda z: GY(U, z) + .1); top('concG', *sorted((U, U - s * 2.6)), zo, -2663, lambda z: yl(z) - .4, None, True); rib('glass', s, zo, -2663, u - .6, lambda z: GY(U, z) + .1, lambda z: GY(U, z) + 1.15)
    [post('concW', P(U - s * .5, z), 0, .75, .9, GY(U, z) - .6, yl(z) - .3, None, 'frlk') for z in np.linspace(zo, -2664.5, 5)]
w = end(-1, -19.5, 17, z0); w.face('concW', 0, w.L, GY(0, z0) - .6, ya(z0))
yd = DK(-2650); n = ceil((yd - yt) / .168); r = (yd - yt) / n; ru = .29 * S; zs0 = -2650 - ru * n
if zs0 > -2663: top('plz', -19.5, 17, -2663, zs0, yt)
for i in range(n): z = zs0 + ru * i; y = yt + r * (i + 1); w = end(-1, -9, 9, z); w.face('concG', 0, w.L, y - r, y); top('plz', -9, 9, z, z + ru, y)
fs = lambda z: yt + (yd - yt) * (z - zs0) / (-2650 - zs0)
for s in (1, -1):
    rib('concW', s, zs0, -2650, 9, lambda z: GY(s * 9, z) - .5, lambda z: fs(z) + .05, 99); two('barW', zs0, -2650, s * 9, 1.1, fs); u0, u1 = (9, 17) if s > 0 else (-19.5, -9); w = end(1, u0, u1, max(zs0, -2663)); w.face('concW', 0, w.L, GY(u0, -2660) - .6, yt); cap('barW', u0, u1, max(zs0, -2663), 1.1, yt)
two('barW', zs0, -2650, 0, 1.0, fs)
post('concW', P(-14, z0 + 5), pi, 5.6, .5, GY(-14, z0) - .3, GY(-14, z0) + 1.5); sign('plaza', cw(P(-14, z0 + 4.55), pi, 5.6), 2.8, GY(-14, z0) + .35, .03)
for z in range(-2738, -2674, 15): tree(P(-31.5, z), GY(-31.5, z) - .2, 5.2); post('paint', P(-31.5, z), 0, 1.5, 1.5, GY(-31.5, z) - .3, GY(-31.5, z) + .12, '#8c877e', 'frltk')
for z in range(-2728, -2680, 15):
    for u in (-13, 11): w = cw(P(u, z), pi / 2, 3); y = ya(z); w.box('wood', 0, 3, -.27, .27, y + .33, y + .45, None, 'frltkb'); [w.box('concW', a, a + .3, -.25, .25, y - .3, y + .33, None, 'frlk') for a in (.2, 2.5)]
for z in (-2735, -2705, -2680): p = P(4, z); cyl('paint', p, ya(z), ya(z) + 4.6, .07, .05, 8, '#4b4e52'); post('led', p, 0, .5, .25, ya(z) + 4.5, ya(z) + 4.62, None, 'frlkb')
slab(1, -35, 35, -2650, -2634, 'deckp', 'alu', 'alu', .45, .95, 7); [two('barW', -2650, -2634, s * 35, 1.1) for s in (1,)]; cap('barW', -35, -9, -2650, 1.1); cap('barW', 9, 35, -2650, 1.1); [cyl('concW', P(u, z), GY(u, z) - .5, DK(z) - .9, .32, .32, 14, None, False) for u in (-33.5, -12, 12, 33.5) for z in (-2648, -2636)]; top('deckp', -20, 20, -2634, -2619.5, DK); top('alu', -20, 20, -2634, -2619.5, lambda z: DK(z) - .45, None, True)
for s in (1, -1):                                         # 앞 데크 모서리의 둥근 은색 띠
    for i in range(6): a, b = (pi / 2 * i / 6, pi / 2 * (i + 1) / 6); q = lambda t: V(s * (35 + 1.1 * sin(t)), -2650 - 1.1 * cos(t) + 1.1, DK(-2650)); A, B = q(a), q(b); A, B = (B, A) if s < 0 else (A, B); quad('alu', (B[0], B[1] - .95, B[2]), (A[0], A[1] - .95, A[2]), A, B) if s < 0 else quad('alu', (A[0], A[1] - .95, A[2]), (B[0], B[1] - .95, B[2]), B, A)
Z0, Z1, *_ = BL['sewoon']; yp = DK(-2540) + 10.0; zo = -2490      # zo = 남쪽 트인 3·4층이 끝나는 곳
SL = ['lamp', 'elec', 'tool', 'led', 'elec', 'shut', 'tool', 'elec']
low('sewoon', -1, Z0, Z1, 20, SL, ['tong', 'cctvp', 'bat', 'ils', None, 'dehu', 'koun', 'samw', 'digi', 'dabo', 'hanj', 'kt'])
low('sewoon', 1, Z0, Z1, 20, SL[3:] + SL[:3], ['dabo', 'samw', None, 'ils', 'tong', 'hong', 'bat', 'dehu', 'cctvp', 'surim'])
for s in (1, -1):
    upper(s, Z0, zo, 20, yp, ['elec', 'print', 'cafe', 'tool', 'led', 'elec'], y5=DK(-2540) + 6.9, w5='al4', sgs=[None, 'ils', None, 'samw', 'tong', None], ac_=.35)
    deckC('north', s, -2634, -2464); a, b = (20, 29) if s < 0 else (20, 35); cap('barW', *sorted((s * a, s * b)), -2464, 1.1)
    g_ = gaps('north', s); [cube(s, z, i) for i, z in enumerate(np.arange(-2590, -2478, 17)) if i % 4 != 3 and not any(g0 - 6 < z < g1 + 6 for g0, g1 in g_)]
    e = [v for g in g_ for v in g]; lo = -2626 if s > 0 else -2608; walk2(s, lo, (-2545 if s > 0 else -2475)); s > 0 and walk2(s, -2494, -2474)
    for z in np.arange(-2600, -2480, 24): planter(s * 30.5, z) if int(z) % 48 else bench(s * 30.5, z)
# 남면(청계천): 기둥 넷·세 칸. 1~2층 가게 → 검은 간판띠 → 뚫린 3·4층 → 5층 띠창
w = end(1, -20, 20, Z1); g = GY(0, Z1); D = DK(Z1); L = w.L; h = lambda y: D + (y - 7.6); cs = [.3, 8.6, 17.0, L - .3]; T5 = h(17.7)
for c in cs: w.box('concW', c - .32, c + .32, -.6, .3, g - .6, T5 + .25, None, 'frltk')
B = [(a + .32, b - .32) for a, b in zip(cs, cs[1:])]
for a, b in B:
    m = (a + b) / 2; holes(w, 'concW', a, b, h(12.7), T5, [(a + .12, m - .06, h(14.65), h(15.7), 'al4'), (m + .06, b - .12, h(14.65), h(15.7), 'al4')], .4); [w.box('concW', a, b, 0, .1, y, y + .2, None, 'ftb') for y in (h(12.7), h(14.35), h(15.85), T5 - .2)]; w.face('concW', a, b, h(12.7), T5, -.55) if 0 else None
    for c in (.5, 1.0): beam('concW', w.P(a + (b - a) * (c - .25), -.2, h(12.7)), w.P(a + (b - a) * (c - .25), -13.5, h(13.5)), .28, .55)
letters(w, '세운상가', FN['HAN'], 1.75, L / 2, T5 - .55, .32, .28, '#efeee8', sp=.03, back=True); letters(w, 'SEWOON PLAZA', FN['BK'], .72, L / 2, T5 - 1.0, .32, .16, '#f3f2ec'); letters(w, 'FABLAB SEOUL', FN['BD'], .62, B[0][0] + 4.4, T5 - 1.0, .02, .08, '#9a9c98'); w.box('paint', B[0][0] + .95, B[0][0] + 1.5, 0, .07, T5 - 1.1, T5 - .5, '#9a9c98', 'frltb'); letters(w, '다시세운프로젝트', FN['BD'], .5, B[2][0] + 4, T5 - 1.0, .01, .04, '#c9c8c0')
top('rfC', -20, 20, zo - 1, Z1, yp); top('corr', -19.6, 19.6, zo, Z1, lambda z: h(12.7) + .85 * (Z1 - z) / (Z1 - zo), None, True); top('deckp', -20, 20, zo, Z1, lambda z: DK(z) + .02)
for s in (1, -1):                                         # 트인 층 옆: 기둥과 윗 띠
    v = side(s, zo, Z1, 20); holes(v, 'concW', 0, v.L, h(12.7), T5, [(1.2, 6.5, h(14.65), h(15.7), 'al4'), (7.5, v.L - .9, h(14.65), h(15.7), 'al4')], .3); [v.box('concW', c, c + .6, -.5, .2, D - .3, h(12.7), None, 'frlk') for c in (v.L * .48,)]; v.box('concW', 0, v.L, 0, .08, h(12.7), h(12.95), None, 'ftb')
q = end(1, -20, 20, zo); holes(q, 'concW', 0, L, D - .2, h(13.6), [(1, 6.5, D + .1, D + 2.8), (7.3, 10.3, D + .1, D + 2.8, 'glass'), (15.3, 18.3, D + .1, D + 2.8, 'glass'), (19, 24.6, D + .1, D + 2.8), (1, 6.5, D + 4, D + 5.2, 'al4'), (19, 24.6, D + 4, D + 5.2, 'al4')], .2); shop(q, 'elec', 1, 6.5, D + .1, D + 2.8, -.2); shop(q, 'cafe', 19, 24.6, D + .1, D + 2.8, -.2); ac(q, 8.5, D + 3.4); ac(q, 17, D + 3.4)
sg('inner', q, L / 2, D + 3.0, .2)
# 금갈색 계단탑 + 양옆 검은 가로살 + 살구빛 윗몸
Ht = yp + 10.6; zt = -2478
for a, b, o, H in ((-14.5, 14.5, zt - 12, Ht),):
    for s in (1, -1):
        v = side(s, Z0 + 12, o, 14.5); nb = round(v.L / 3.9); holes(v, 'salmon', 0, v.L, yp, H, grid(0, v.L, nb, 1.9, yp, 3.3, 1.0, 1.35, 3, 'd2'), .14, sill='#e2cfc2'); [v.box('salmon', 0, v.L, 0, .06, yp + 3.3 * j - .1, yp + 3.3 * j + .08, None, 'ftb') for j in (1, 2, 3)]; [ac(v, (i + .97) * v.L / nb, yp + 3.3 * j + 1.0) for i in range(nb - 1) for j in range(3) if RW.random() < .4]
    for s, z in ((1, o), (-1, Z0 + 12)):
        v = end(s, a, b, z); X1 = v.L; holes(v, 'salmon', 0, X1, yp, H, [(1.2, 2.3, yp + 3.3 * j + 1.1, yp + 3.3 * j + 2.2, 'small') for j in range(3)] + [(X1 - 2.6, X1 - 1.4, yp + 3.3 * j + 1.1, yp + 3.3 * j + 2.2, 'small') for j in range(3)] + [(X1 - 5.4, X1 - 4.4, yp + 3.3 * j + 1.1, yp + 3.3 * j + 2.2, 'small') for j in range(1, 3)], .14)
    top('rfC', a, b, Z0 + 12, o, H)
par(14.5, Z0 + 12, zt - 12, Ht, .8, 'salmon'); top('rfC', -20, 20, Z0, zo, yp)
for s in (1, -1): v = side(s, Z0, Z1, 20); v.box('concW', 0, v.L, -.25, .05, yp, yp + .8, None, 'ftk')
v = cw(P(0, zt - 9), 0, 4.0); y0, y1 = D, Ht + 4.6; v.box('gold', .75, 3.25, -3.2, .12, y0, y1, None, 'frl'); [v.box('louvG', a, a + .75, -3.0, 0, y0, y1 - .35, None, 'frl') for a in (0, 3.25)]; v.box('gold', -.05, 4.05, -3.3, .16, y1 - .35, y1, None, 'frltkb'); v.box('gold', 0, 4, -3.2, -3.0, y0, y1, None, 'k'); [v.box('gold', -.05, 4.05, 0, .14, y, y + .22, None, 'ftb') for y in np.arange(yp, y1 - 1, 3.3)]
v = cw(P(9, zt - 16), 0, 5.5); v.box('salmon', 0, 5.5, -4, 0, Ht, Ht + 2.6, None, 'frltk'); win(v, 'small', 2, 3, Ht + .8, Ht + 1.8, .02)
v = cw(P(-8, zt - 18), 0, 4.5); v.box('salmon', 0, 4.5, -4, 0, Ht, Ht + 3.4, None, 'frltk'); antenna(-14, zt - 14, Ht); antenna(10, Z0 + 16, Ht)
# 1·2층 앞면
a, b = B[0]; top_ = h(5.5); w.box('concG', a, b, -7, -6.9, g - .5, D - .4, None, 'f'); [w.box('paint', a, b, -.02, .02, y, y + .05, '#8d7a5a', 'f') for y in ()]
shop(w, 'lamp', a, b, g + .1, h(2.65), -.5); shop(w, 'lamp', a, b, h(3.35), h(5.45), -.35); quad('paint', w.P(a, -.5, h(2.65)), w.P(b, -.5, h(2.65)), w.P(b, .1, h(2.65)), w.P(a, .1, h(2.65)), None, '#8a8072'); w.box('belge', a, b, -.5, -.42, g - .4, g + .35, None, 'ft'); sg('daey', w, (a + b) / 2, h(2.6), .2, b - a); sg('hana', w, (a + b) / 2, h(5.5), .25, b - a); sg('fifty', w, (a + b) / 2, h(6.5), .3, b - a); sg('led4', w, (a + b) / 2, h(7.75), .3, b - a)
[w.box('belge', c - .25, c + .25, -.5, .05, g - .4, h(2.6), None, 'frl') for c in (a + 2.7, a + 5.3)]
for c in (a + .15, b - .15): [strut('paint', w.P(c, .1, h(3.35) + j * .42), w.P(c + (.28 if j % 2 else -.02), .1, h(3.35) + j * .42 + .42), .05, .05, '#e9ecec') for j in range(5)]
a, b = B[1]; w.face('paint', a, b, h(5.3), h(9.5), .32, col='#26282b'); w.box('paint', a, b, -.2, .32, h(5.3), h(9.5), '#26282b', 'rltbk'); sg('maker2', w, (a + b) / 2, h(5.55), .36, b - a - .1)
w.box('paint', a, b, -8.2, -8.1, g - .5, h(5.3), '#3b3c3e', 'f'); [w.box('paint', *q_, -8.1, -.1, g - .5, h(5.3), '#8d8a82', f_) for q_, f_ in (((a - .05, a), 'r'), ((b, b + .05), 'l'))]; quad('paint', w.P(a, -8.1, h(5.3)), w.P(b, -8.1, h(5.3)), w.P(b, 0, h(5.3)), w.P(a, 0, h(5.3)), None, '#4a4a48'); sg('inner', w, (a + b) / 2 - .4, h(3.7), -3.4, 3.6, 1.5)
ns = 15; ry = (h(4.1) - g) / ns / 1; [w.box('concG', a + 1.3, b - 1.6, -.9 - .31 * (i + 1), -.9 - .31 * i, g - .4, g + .165 * (i + 1), None, 'frlt') for i in range(ns)]; w.box('concG', a, b, -8.1, -.9 - .31 * ns, g, g + .165 * ns, None, 'ft')
for c in (a + 1.3, a + 3.6, b - 1.6): tube(w.P(c, -.9, g + 1.0), w.P(c, -.9 - .31 * ns, g + .165 * ns + 1.0), .03, '#c9cccc'); [tube(w.P(c, -.9 - .31 * i, g + .165 * i), w.P(c, -.9 - .31 * i, g + .165 * i + 1.0), .02, '#c9cccc', 4) for i in range(0, ns + 1, 3)]
a, b = B[2]; sg('welcome', w, (a + b) / 2, h(7.75), .3, b - a); sg('elec', w, (a + b) / 2, h(5.55), .3, b - a); w.box('paint', a, b, -.1, .2, h(6.75), h(7.7), '#bfe0e2', 'frltb')
shop(w, 'vape', a, b, h(3.3), h(5.5), -.3); w.box('paint', a, b, -.3, .12, h(2.75), h(3.3), '#1f3038', 'ftb'); sg('pacs', w, (a + b) / 2, h(2.72), .14, b - a - 1, .5); w.box('paint', a, b, -.5, -.05, g - .5, h(2.75), '#24333c', 'f'); win(w, 'dark', a + 2.9, b - .4, g + .5, h(2.5), -.03); win(w, 'door', a + 1.2, a + 2.4, g + .1, h(2.4), -.03); [w.box('paint', c - .1, c + .1, -.05, .05, g - .4, h(5.5), '#a8cfd4', 'frl') for c in (a + .1, b - .1)]
for x in (a + 1.5, a + 4, a + 6.4): cyl('paint', w.raw(x, 1.8), g - .2, g + .75, .08, .08, 8, '#5f6468')
# 북면: 회백 상자 + 유리 + 'Makercity Sewoon'
w = end(-1, -20, 20, Z0); D = DK(Z0); g = GY(0, Z0); w.face('louv', 0, L, g - .5, D - .4, -.02); holes(w, 'hotW', 0, L, D - .4, yp, [(1.2, L - 7, D + .15, D + 3.4, 'sky'), (1.2, L - 7, D + 5.2, D + 6.9, 'sky'), (L - 6, L - 4.6, D + .1, D + 2.4, 'door'), (L - 3.6, L - 1, D + 5.2, D + 6.9, 'sky')], .22); w.box('paint', 0, L, 0, .35, D + 3.6, D + 4.8, '#6f7579', 'frltb'); letters(w, 'Makercity Sewoon', FN['BD'], .95, 8.6, D + 3.88, .35, .08, '#f6f6f2')
w.box('paint', -.2, L + .2, -.1, .5, yp - .3, yp + .5, '#dfe2e1', 'frltb'); strut('concW', w.P(L - 6.5, 1.0, D + 4.9), w.P(L + .3, 1.0, D + .3), .25, 1.7); strut('barW', w.P(L - 6.5, 1.9, D + 6.2), w.P(L + .3, 1.9, D + 1.6), .03, 1.0)
for z in (Z0 + 16, Z0 + 46): w = cw(P(-5 if z < -2590 else 8, z), 0, 6); post('paint', P(-5 if z < -2590 else 8, z), 0, 6, 4, Ht, Ht + 3, '#d9c3b6', 'frltk')
v = cw(P(8.5, Z0 + 12), pi, 4.4); v.box('gold', 0, 4.4, -4, .1, yp, Ht + 3.6, None, 'frltk'); v.box('louvG', .8, 3.6, .1, .16, yp + .5, Ht + 3, None, 'f'); v = end(-1, -14.5, 14.5, Z0 + 12); [v.box('brickD', 6.4, 8.8, 0, .07, yp + 3.3 * j + .7, yp + 3.3 * j + 2.9, None, 'frltb') for j in range(3)]
v = cw(P(-6, Z0 + 13), pi, 9); [v.box('paint', x, x + .12, -.1, .02, Ht, Ht + 3.4, '#26282b', 'frltk') for x in (0, 2.9, 5.8, 8.8)]; [v.box('paint', 0, 8.92, -.1, .02, y, y + .12, '#26282b', 'frltkb') for y in (Ht + 1.0, Ht + 3.3)]; letters(v, '세운옥상', FN['HAN'], 2.0, 4.5, Ht + 1.35, .02, .16, '#f2f2ee', back=True)
for s in (1, -1): two('barD', Z0 + 14, zt - 13, s * 13.2, 1.1, lambda z: Ht + .8)
top('wood', -12, 12, Z0 + 14, Z0 + 34, Ht + .06); w = cw(P(0, Z0 + 20), pi, 9); [w.box('wood', 0, 9, -3 + .6 * i, -2.4 + .6 * i, Ht, Ht + 1.35 - .33 * i, None, 'frltk') for i in range(4)]; roofstuff(13, Z0 + 60, zt - 22, Ht, 7)
for s in (-1, 1): z = -2470; w = cw((P(s * 32.2, z)[0], P(s * 32.2, z)[1] + .4 * S), 0, 1); sign('ent', w, .5, GY(s * 32.2, z) + 1.6, .03); w = cw((P(s * 32.2, -2628)[0], P(s * 32.2, -2628)[1] - .4 * S), pi, 1); sign('elv', w, .5, GY(s * 32.2, -2628) + 1.7, .03)
w = end(1, -34, -20.5, -2463.6); sg('park', w, w.L / 2, DK(-2464) - 2.1, .05, w.L); w = end(-1, -34, -20.5, -2634.4); sg('h3m', w, w.L / 2, DK(-2634) - 3.2, .05)
[stair('north', *q) for q in STAIR['north']]; elevator(-1, -2585)
for s in (1, -1): walk('north', f'세운상가 {"동" if s > 0 else "서"}쪽 데크', line(s * 24.5, -2642, -2470))
walk('north', '세운상가 앞 데크', [(u, -2642) for u in (-33, -16, 0, 16, 33)]); WALK['north'].append(('다시세운광장', 'plaza', 3, [(0, z, yl(z)) for z in np.linspace(z0 + 1, zs0, 8)])); WALK['north'].append(('광장 계단', 'stairs', 3, [(-4.5, zs0, yt), (-4.5, -2650, yd), (-4.5, -2642, None)]))
done('north', 'SewoonNorth')
