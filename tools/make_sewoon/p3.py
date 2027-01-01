# ━━ 3. 삼풍상가·호텔 PJ + 진회 철골 공중보행로 ━━
kit.PART[0] = '삼풍상가·호텔PJ'; G0 = GY(0, -1960); YR = G0 + 17.6
def boxwin(w, k, a, b, y0, y1, m='alu', d=.22, f=.11):   # 은색 상자틀이 튀어나온 창
    win(w, k, a, b, y0, y1, .04); [w.box(m, p, q, 0, d, c, e, None, 'frltb') for p, q, c, e in ((a - f, a, y0 - f, y1 + f), (b, b + f, y0 - f, y1 + f), (a, b, y0 - f, y0), (a, b, y1, y1 + f))]
def lantern(w, s, y): w.box('paint', s - .22, s + .22, 0, .2, y, y + .95, '#6d3344', 'frltb'); [w.face('led', s - .17 + .18 * i, s - .03 + .18 * i, y + .07 + .29 * j, y + .3 + .29 * j, .21) for i in range(2) for j in range(3)]
z0, z1, n, lo, up = BL['sampung']
def arcade(s, z0, z1, m, kinds, sgs, rec=3.0, y1=4.7, cm='gran'):      # 1층 회랑: 굵은 돌기둥 + 물러난 가게
    nb = max(1, round((z1 - z0) / S / 6)); zs = np.linspace(z0, z1, nb + 1); zs = zs[::-1] if s > 0 else zs
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        w = side(s, min(a, b), max(a, b), lo); L = w.L; g = GY(s * lo, (a + b) / 2); w.box(cm, -.75, .75, -1.3, .05, g - .6, g + y1, None, 'frlk'); i == nb - 1 and w.box(cm, L - .75, L + .75, -1.3, .05, g - .6, g + y1, None, 'frlk'); lantern(w, 0, g + 2.2); w.box('concG', 0, L, -1.2, .05, g - .5, g + .16, None, 'ft')
        quad('belge', w.P(0, -1.2, g + .16), w.P(L, -1.2, g + .16), w.P(L, -rec, g + .16), w.P(0, -rec, g + .16), ((0, 0), (L / 2.4, 0), (L / 2.4, .8), (0, .8))); w.face('belge', 0, L, g, g + y1, -rec, v0=0); shop(w, kinds[i % len(kinds)], .5, L - .5, g + .2, g + 3.1, -rec + .03); k = sgs[i % len(sgs)]; k and sg(k, w, L / 2, g + 3.2, -rec + .1, L - .8, 1.1)
        quad('alu', w.P(0, -rec, g + y1), w.P(L, -rec, g + y1), w.P(L, 0, g + y1), w.P(0, 0, g + y1), ((0, 0), (2, 0), (2, 1), (0, 1))); w.box('led', L / 2 - .6, L / 2 + .6, -1.9, -1.8, g + y1 - .05, g + y1 - .01, None, 'b')
for s in (1, -1):
    arcade(s, z0, z1, 'gran', ['glass', 'cafe', 'print', 'glass', 'real', 'shut'], ['yumi', 'yak', None, 'donk2', None, 'spf', None, 'seven'] if s < 0 else ['spf', None, 'yak', None, 'yumi', None])
    w = side(s, z0, z1, lo); g = GY(s * lo, -1960); nb = round(w.L / 6); d = w.L / nb; w.face('gran', 0, w.L, g + 4.5, YR, 0, v0=0); [boxwin(w, 'samp', d * i + c, d * i + c + 1.55, g + 5.9 + 3.15 * j, g + 7.9 + 3.15 * j) for i in range(nb) for c in (1.2, 3.3) for j in range(3)]; [w.box('gran', 0, w.L, 0, .06, g + 5.0 + 3.15 * j, g + 5.14 + 3.15 * j, None, 'ftb') for j in range(4)]
    w.box('alu', -2, w.L + 2, -.4, 3.3, YR - .15, YR + .75, None, 'frltb'); quad('corr', w.P(-2, 0, YR - .17), w.P(w.L + 2, 0, YR - .17), w.P(w.L + 2, 3.2, YR - .17), w.P(-2, 3.2, YR - .17), ((0, 0), (24, 0), (24, .8), (0, .8)))
for s, z in ((-1, z0), (1, z1)):
    w = end(s, -lo, lo, z); L = w.L; g = GY(0, z); w.face('gran', 0, L, g + 4.5, YR, 0, v0=0); shop(w, 'bank' if s < 0 else 'glass', 1.4, L - 1.4, g + .2, g + 4.2, -1.6); w.face('gran', 0, L, g - .5, g + 4.6, -1.62, v0=0); [w.box('gran', c - .7, c + .7, -1.6, .05, g - .5, g + 4.6, None, 'frl') for c in (.7, 6.6, 12.8, 19, L - .7)]; quad('alu', w.P(0, -1.6, g + 4.6), w.P(L, -1.6, g + 4.6), w.P(L, 0, g + 4.6), w.P(0, 0, g + 4.6))
    [w.box('belge', 0, L, -.1 + .33 * k, .23 + .33 * k, g - .5, g + .5 - .16 * k, None, 'frlt') for k in range(3)]; [boxwin(w, 'samp', a, a + 1.55, g + 5.9 + 3.15 * j, g + 7.9 + 3.15 * j) for a in np.arange(1.6, L - 2, 3.05) for j in range(3)]; w.box('alu', -1, L + 1, 0, 2.6, g + 4.55, g + 5.15, None, 'frltb'); w.box('alu', -2, L + 2, -.4, 3.3, YR - .15, YR + .75, None, 'frltb')
w = end(-1, -lo, lo, z0); g = GY(0, z0); sg('scb', w, w.L / 2, g + 5.2, .5); proj('spn', -1, 21, -1990, 2.2) if 0 else sg('spn', side(-1, z0, z1, lo), 9.1, g + 5.0, .12)
def tower3(u, z0, z1, y0, n, fh, m, wk, ww, wh, bay, sill=None, box=False):
    H = y0 + n * fh
    for v in [side(s, z0, z1, u) for s in (1, -1)] + [end(1, -u, u, z1), end(-1, -u, u, z0)]:
        nb = max(1, round(v.L / bay)); g_ = grid(0, v.L, nb, ww, y0, fh, .95, wh, n, wk); holes(v, m, 0, v.L, y0, H, g_, .14, sill=sill); [v.box('alu', 0, v.L, 0, .06, y0 + fh * j - .05, y0 + fh * j + .07, None, 'ftb') for j in range(n + 1)]
    return H
HS = tower3(17, z0 + 8, z1 - 6, YR + .6, 9, 3.1, 'gran', 'ofc', 2.5, 1.5, 3.4); top('rfC', -lo, lo, z0, z1, YR + .6); top('rfC', -17, 17, z0 + 8, z1 - 6, HS); par(17, z0 + 8, z1 - 6, HS, 1.0, 'gran'); roofstuff(15, z0 + 8, z1 - 6, HS, 9); post('gran', P(0, -1990), 0, 11, 9, HS, HS + 4.2, None, 'frltk'); post('louv', P(0, -1912), 0, 17, 6, HS, HS + 2.6, None, 'frlk')
w = end(-1, -17, 17, z0 + 8); letters(w, '삼풍상가', FN['HAN'], 1.7, w.L / 2, HS - .2, .05, .2, '#4a5866', back=True)
# 삼풍~PJ 사이: 유리 칸 + 피제이센터 처마 + 타공 철망 계단탑
g = GY(0, -1878); za, zb = -1890, -1866; top('rfC', -19, 19, za, zb, g + 11.4)
for s in (1, -1):
    w = side(s, za, zb, 19); holes(w, 'rock', 0, w.L, g - .5, g + 11.4, [(1.1, w.L - 1.1, g + .2, g + 4.0, 'glass'), (1.1, w.L - 1.1, g + 5.1, g + 10.7, 'pjc')], .3); w.box('paint', -.3, w.L + .3, 0, 1.9, g + 4.05, g + 4.95, '#1f2022', 'frltb'); sg('pjc', w, w.L / 2, g + 4.1, 1.95, 8, .8); w.box('alu', 0, w.L, 0, .1, g + 7.7, g + 8.1, None, 'ftb')
    q = P(s * 37.2, -1878); c = cw(q, 0, 3.0); y1 = DK(-1878) + 4.4; [c.box('aluD', a, a + .16, -b_, -b_ + .16, g - .4, y1, None, 'frlkt') for a in (0, 2.84) for b_ in (3.2, -3.0)]
    for an, l in ((0, 3.0), (pi, 3.0), (pi / 2, 6.2), (-pi / 2, 6.2)): o = 3.1 if l == 3.0 else 1.5; v = cw((q[0] - sin(an) * o * S, q[1] + cos(an) * o * S), an, l); v.face('perf', 0, l, g + 3.1, y1 - .3); [v.box('aluD', 0, l, -.08, .08, y, y + .2, None, 'fktb') for y in (g + 2.9, DK(-1878) - .2, y1 - .3)]; l > 4 and [strut('aluD', v.P(a, 0, g + 3.1), v.P(b, 0, DK(-1878) - .2), .12, .12) for a, b in ((0, l), (l, 0))]
    for j in range(2): A, B = ((-2.6, 2.6) if j == 0 else (2.6, -2.6)); h0, h1 = g + (DK(-1878) - g) / 2 * j, g + (DK(-1878) - g) / 2 * (j + 1); x = .8 if j == 0 else 2.2; strut('aluD', c.P(x, A, h0), c.P(x, B, h1), 1.2, .2)
# 호텔 PJ
z0, z1, n, lo, up = BL['pj']; G1 = GY(0, -1784); YQ = G1 + 15.2
for s in (1, -1):
    arcade(s, z0, z1, 'rock', ['glass', 'cafe', 'food', 'glass', 'lobby'], [None, 'bobae2', None, 'pizza', None, None] if s > 0 else ['silk', None, 'mam', None, 'pizza', None], 2.6, 4.3, 'rock')
    w = side(s, z0, z1, lo); nb = round(w.L / 6); d = w.L / nb; g = GY(s * lo, -1784); H = []
    for i in range(nb): H += [(d * i + c, d * i + c + 1.0, g + 5.6 + 4.9 * j, g + 8.5 + 4.9 * j, 'pjv') for c in (1.3, 3.7) for j in range(2)]
    holes(w, 'rock', 0, w.L, g + 4.2, YQ, H, .2); [w.box('rockS', 0, w.L, 0, .07, g + y, g + y + .5, None, 'ftb') for y in (4.6, 9.4, 14.2)]; w.box('alu', 0, w.L, 0, .9, g + 4.05, g + 4.45, None, 'frltb')
    w.box('louv', -.2, w.L + .2, 0, .55, YQ, YQ + 3.4, None, 'frltb'); w.box('alu', -2, w.L + 2, 0, 3.0, YQ + 3.4, YQ + 3.75, None, 'frltb')
    k = w.L - 11 if s < 0 else 0; win_ = (k + .2, k + 10.8)      # 남쪽 모서리는 유리벽이 돌아간다
    nx = 3; [win(w, 'pjc', win_[0] + (10.6 / nx) * i, win_[0] + (10.6 / nx) * (i + 1), g + 5.0, g + 14.9, .1) for i in range(nx)]; [w.box('aluD', win_[0] + 1.18 * i - .03, win_[0] + 1.18 * i + .03, .1, .24, g + 5.0, g + 14.9, None, 'frl') for i in range(10)]
top('rfC', -lo, lo, z0, z1, YQ + 3.4); w = end(-1, -lo, lo, z0); w.face('rock', 0, w.L, GY(0, z0) + 4, YQ + 3.4, 0, v0=0)
mz0, mz1, mu = z0 + 8, z1 - 5, 17; HP = YQ + 3.4 + 10.2; y0 = YQ + 3.4
for v in [side(s, mz0, mz1, mu) for s in (1, -1)] + [end(1, -mu, mu, mz1), end(-1, -mu, mu, mz0)]:
    L = v.L; south = v.n[1] > .7; H = [(L * .09, L * .33, y0 + 2.6, y0 + 3.7, 'hot'), (L * .52, L * .78, y0 + 2.6, y0 + 3.7, 'hot'), (L * .38, L * .48, y0 + 2.4, y0 + 3.9, 'dark'), (.5, L - .5, y0 + 6.6, y0 + 8.9, 'hot')] if L < 30 else [(a, a + 4.6, y0 + r, y0 + r + 1.5, 'hot') for a in np.arange(1, L - 5, 5.6) for r in (2.3, 6.8)]; holes(v, 'hotW', 0, L, y0, HP, H, .25); v.box('hotW', -.1, L + .1, -.3, .25, HP - .1, HP + .7, None, 'frltkb')
top('rfW', -mu, mu, mz0, mz1, HP); post('hotW', P(0, -1835), 0, 12, 8, HP, HP + 4, None, 'frltk'); cyl('paint', P(-9, -1842), HP, HP + .3, 3.2, 3.2, 20, '#8a8f92'); roofstuff(14, mz0 + 30, mz1, HP, 6)
# PJ 남면
w = end(1, -20, 20, z1); g = GY(0, z1); L = w.L; yc = g + 5.0; w.face('lobby' if 0 else 'aluD', 0, L, g - .5, yc, -4.2); shop(w, 'lobby', .8, 7.6, g + .1, g + 3.7, -4.1); shop(w, 'lobby', 16.4, 24, g + .1, g + 3.7, -4.1); w.box('concG', 7.9, 15.6, -5, .6, g - .5, g + .05, None, 't')
ns = 14; [w.box('concG', 8.2, 15.4, -.5 - .3 * (i + 1), -.5 - .3 * i, g - .4, g + .17 * (i + 1), None, 'fltr') for i in range(ns)]; w.box('paint', 7.9, 8.2, -4.7, -.4, g - .4, g + 1.1, '#6a6c70', 'frlt'); w.box('paint', 15.4, 15.7, -4.7, -.4, g - .4, g + 1.1, '#6a6c70', 'frlt')
for c in (1.0, 7.3, 15.9, L - 1.0): w.box('rock', c - .8, c + .8, -1.4, .3, g - .5, yc, None, 'frlk')
for x in (1.0 - 1, L): pass
quad('alu', w.P(0, -4.2, yc), w.P(L, -4.2, yc), w.P(L, 0, yc), w.P(0, 0, yc)); w.box('paint', -2.2, L + 2.2, -.2, 2.6, yc, yc + .62, '#5c5f62', 'frltb'); w.box('paint', -2.2, L + 2.2, 2.6, 2.66, yc + .05, yc + .57, '#85898c', 'frltb'); w.box('led', .8, L - .8, 2.3, 2.4, yc - .04, yc - .01, None, 'b')
ga, gb, gt = .3, 14.0, yc + 10.1; ny, nx = 6, 12
for i in range(4): win(w, 'pjc', ga + (gb - ga) / 4 * i, ga + (gb - ga) / 4 * (i + 1), yc + .6, yc + .6 + (gt - yc - .6) / 2, .05); win(w, 'pjc', ga + (gb - ga) / 4 * i, ga + (gb - ga) / 4 * (i + 1), yc + .6 + (gt - yc - .6) / 2, gt, .05)
[w.box('aluD', ga + (gb - ga) / nx * i - .03, ga + (gb - ga) / nx * i + .03, .05, .24, yc + .6, gt, None, 'frl') for i in range(nx + 1)]; [w.box('aluD', ga, gb, .05, .12, yc + .6 + (gt - yc - .6) / ny * j - .03, yc + .6 + (gt - yc - .6) / ny * j + .03, None, 'ftb') for j in range(ny + 1)]
w.face('aluD', 0, L, yc, gt, .0); sg('pjb', w, 17.9, yc + .9, .35, 7.4); [w.box('aluD', *q, .3, .46, a, b, None, 'frltb') for q, a, b in (((14.0, 14.16), yc + .7, yc + 11.7), ((21.6, 21.76), yc + .7, yc + 11.7), ((14.0, 21.76), yc + 11.55, yc + 11.7))]
def blades(a, b, y0, y1, o=0, flare=0):                  # 검은 가로 루버(실제 깊이)
    k = (y1 - y0) / .3
    for j in range(int(k)): y = y0 + .3 * j; q = flare * (1 - j / k); w.box('paint', a, b + q, .0, o + .5, y, y + .1, '#606365', 'frltb'); w.box('paint', a, b + q, .0, o + .42, y + .1, y + .2, '#2b2d2f', 'frb')
w.box('aluD', -.2, L + .2, -.2, .02, gt, YQ + 3.4, None, 'frlt'); blades(-.5, L + .5, yc + 11.8, YQ + 3.5, .35); blades(21.9, L + .5, yc + .7, yc + 11.8, .35, .9); blades(-.5, 14.0, gt, yc + 11.8, .35)
letters(w, 'HOTEL PJ', FN['BD'], .95, 11.3, yc + .72, 2.45, .14, '#fbfbf8', back=True); letters(w, 'PJ', FN['CINZ'], 2.5, 11.3, yc + 1.55, 2.45, .16, '#fbfbf8', sx=.62, sp=-.12, back=True)
[sg('ppp', w, c, g + 1.3, .36) for c in (15.9, L - 1.0)]; sg('hpjs', w, 18.6, g + 3.7, -3.9); sg('pizza', w, 4.3, g + 3.55, -3.9); sg('wine', side(-1, z1 - 4, z1, 20), 1.3, g + 1.0, .08); sg('bobae', side(1, z1 - 4, z1, 20), 1.25, g + 1.1, .08)
p = P(-22.6, z1 + 1.5); sign('pjgo', cw(p, 0, 1), .5, GY(-22.6, z1) + .05, .06); sg('union', side(-1, -2030, -2020, 20), 3, GY(-20, -2025) + 5.6, .1); sg('pass', side(-1, -1995, -1985, 20), 3, GY(-20, -1990) + 9.0, .12)
# 공중보행로(삼풍·PJ 양옆): 고무·목재 바닥, 골강판 밑면, 진회 트러스
for s in (1, -1):
    slab(s, 29, 35, -2088, -1652, 'wood', 'aluD', 'soffD', .3, .5, 7.3); zs = list(np.linspace(-2088, -1652, 24)); g_ = gaps('sam', s); chord([(s * 29, z) for z in zs], .46, .32, -.42); chord([(s * 35, z) for z in zs], .46, .32, -.42)
    truss([(s * 29, z) for z in zs]); truss([(s * 35, z) for z in zs], g_); rails('barD', 'sam', s, -2088, -1652, 1.1, 34.6); two('barD', -2088, -1652, s * 29.4, 1.1); [beam('paint', V(s * 34.6, a, DK(a) + 1.14), V(s * 34.6, b, DK(b) + 1.14), .07, .05, '#6a6d73') for a, b in zip(zs, zs[1:]) if not any(q0 - 1 < b and a < q1 + 1 for q0, q1 in g_)]; [beam('paint', V(s * 29.4, a, DK(a) + 1.14), V(s * 29.4, b, DK(b) + 1.14), .07, .05, '#6a6d73') for a, b in zip(zs, zs[1:])]
    for z in np.arange(-2084, -1652, 9.4): w = end(1, *sorted((s * 29, s * 35)), z); w.box('aluD', 0, w.L, -.08, .08, DK(z) + 2.7, DK(z) + 2.88, None, 'fktb')
    for z in (-2084, -2040, -2018, -1992, -1966, -1940, -1914, -1895, -1862, -1836, -1810, -1784, -1758, -1732, -1706, -1694): [rcol(s * u, z, .24, .8) for u in (32, 34.6)]; w = end(1, *sorted((s * 31, s * 35.4)), z); w.box('aluD', 0, w.L, -.16, .16, DK(z) - .85, DK(z) - .45, None, 'fkrltb')
    walk('sam', f'삼풍·PJ {"동" if s > 0 else "서"}쪽 보행교', line(s * 32, -2092, -1646), 2.2)
# 마른내로 위를 가로지르는 앞 보행교: 서쪽 2/3는 안쪽에 유리벽
slab(1, -35, 35, -1652, -1640, 'wood', 'aluD', 'soffD', .3, .6, 30); xs = list(np.linspace(-35, 35, 9)); truss([(u, -1652) for u in xs if abs(u) <= 29 or abs(u) == 29] if 0 else [(-29, -1652), (0, -1652), (29, -1652)]); chord([(-35, -1652), (35, -1652)], .46, .32, -.42); chord([(-35, -1640), (35, -1640)], .46, .32, -.42); cap('barD', -29, 29, -1651, 1.1)
w = end(-1, -18, 26, -1651.2); w.face('glass', 0, w.L, DK(-1651) + .1, DK(-1651) + 2.5); [w.box('aluD', w.L / 20 * i - .03, w.L / 20 * i + .03, -.05, .05, DK(-1651), DK(-1651) + 2.5, None, 'frlk') for i in range(21)]; [w.box('aluD', 0, w.L, -.04, .04, DK(-1651) + .5 * j, DK(-1651) + .5 * j + .05, None, 'fktb') for j in range(1, 5)]
for s in (1, -1): truss([(s * 35, -1652), (s * 35, -1640)]); cap('barD', 20, 35, -1640, 1.1) if 0 else None
for u in (-34, -17, 17, 34): rcol(u, -1645, .27, .8)
walk('sam', '마른내로 앞 보행교', [(u, -1646) for u in (-32, -16, 0, 16, 32)], 2.2)
[stair('sam', s, z, d, 'aluD', 'barD') for s, z, d in STAIR['sam']]; elevator(-1, -1960); elevator(1, -1850)
for s, z, gr in ((-1, -1925, False), (1, -1740, True)):   # 지하도 출입구: 둥근 투명 지붕
    p = P(s * 39, z); y = GY(s * 39, z); w = cw(p, -pi / 2, 9); w.box('gran', 0, 9, -1.5, 1.5, y - .4, y + 1.0, None, 'frltk'); A = np.linspace(0, pi, 9); f = lambda t, a: w.P(a, -1.5 * cos(t), y + 1 + 1.7 * sin(t)); n_ = 9
    for a, b in zip(A, A[1:]): quad('glass', f(b, 0), f(b, 9), f(a, 9), f(a, 0), None, '#7fe0c8' if gr else None)
    for c in np.linspace(0, 9, 7): [strut('paint', f(a, c), f(b, c), .07, .07, '#3f9c88' if gr else '#c9cfd2') for a, b in zip(A, A[1:])]
done('sam', 'SampungPJ')
