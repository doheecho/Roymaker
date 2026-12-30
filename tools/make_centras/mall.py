# 통합 상가(shops.glb): 난계로·마장로 쪽(101~103동 마당 밑), 왕십리로길 쪽 A~D동(107~110동 밑), 남서쪽(127·128·131동 밑). build.py가 불러 쓴다
class Run:                                               # 꺾인 벽선(px, 바깥에서 보아 왼→오른). 자리는 m
    def __init__(r, *P): r.l = LineString(D_(*P)); r.L = r.l.length / S
    def pt(r, s): p = r.l.interpolate(s * S); return (p.x, p.y)
    def w(r, a, b): return Wall(r.pt(a), r.pt(b))
def slab(w, m, s0, s1, o, a0, a1, b0_, b1_, col=None): t = TX.get(m, (0, (1, 1)))[1]; quad(m, w.P(s0, o, a0), w.P(s1, o, a1), w.P(s1, o, b1_), w.P(s0, o, b0_), ((s0 / t[0], -a0 / t[1]), (s1 / t[0], -a1 / t[1]), (s1 / t[0], -b1_ / t[1]), (s0 / t[0], -b0_ / t[1])), col)
def skin(w, g0, y0, wave, top, o=0, m='beige', seam=True):      # y0부터 물결 유리띠(청록), 그 위 베이지 돌벽. wave(s), top(s): 전체 자리 s에서의 높이
    n = max(1, round(w.L / 2.6))
    for i in range(n):
        a, b = w.L * i / n, w.L * (i + 1) / n; wa, wb, ta, tb = wave(g0 + a), wave(g0 + b), top(g0 + a), top(g0 + b)
        if max(wa, wb) > y0 + .02: slab(w, 'teal', a, b, o - .12, y0, y0, wa + .05, wb + .05); quad('paint', w.P(a, o - .12, wa), w.P(b, o - .12, wb), w.P(b, o, wb), w.P(a, o, wa), None, '#6d675f')
        slab(w, m, a, b, o, max(wa, y0), max(wb, y0), ta, tb); quad('paint', w.P(a, o + .1, ta), w.P(b, o + .1, tb), w.P(b, o - .5, tb), w.P(a, o - .5, ta), None, '#8d887f'); slab(w, 'paint', a, b, o + .1, ta - .16, tb - .16, ta, tb, '#7b766e')
        quad('beige', w.P(b, o - .5, tb - 3), w.P(a, o - .5, ta - 3), w.P(a, o - .5, ta), w.P(b, o - .5, tb))
def fitw(L, spec): t = sum(q[1] for q in spec); return [(q[0], q[1] * L / t, *(q[2:] or ({},))) for q in spec]
def signs(w, y, o, sg):                                  # [(이름, 왼쪽 비율, 오른쪽 비율, 아래, 위)]
    for k, a, b, u, v in sg: w.sg(k, w.L * a, w.L * b, o, y + u, y + v)
def front(w, y, q, h=3.15, d=.5, m='beige'):             # 1층 한 칸: 가게 유리·차양·판 간판
    L = w.L; t = q.get('t', 'shop'); w.face('black', 0, L, .02, y - 1.2, y + .03)
    if t == 'ent':
        recess(w, .3, L - .3, .55, y, y + h, 'black', 'paver'); w.pic('shop4', .3, L - .3, -.55, y, y + h, 1); [w.box('black', a, a + .3, -.55, .06, y - .4, y + h, None, 'frl') for a in (0, L - .3)]
    elif t == 'wall': w.face(m, 0, L, 0, y - .3, y + h)
    else:
        shop(w, .14, L - .14, y, q.get('im', 'shop1'), h=h, d=d, awn=q.get('aw'), fr=q.get('fr')); [w.box(q.get('p', m), a, a + .14, -d, .04, y - .4, y + h, None, 'frl') for a in (0, L - .14)]
def nwall():
    PART[0] = '북서 상가'; P = [*NF, WF[0], *WF[1:]]; R = Run(*P); Ln, Lc = LineString(D_(*NF)).length / S, LineString(D_(NF[-1], WF[0])).length / S; Lw = R.L - Ln - Lc; yw = Y(YW)
    top = lambda s: yw + 1.0 + 1.9 * max(0, 1 - max(0, Ln - 6 - s, s - Ln - Lc - 14) / 26); aw = lambda c: c
    N1 = [('ent', 6, dict(t='ent', sg=[('golfn', .04, .96, 4.95, 5.4), ('haneulp', .04, .96, 4.4, 4.85), ('chai', .04, .96, 3.85, 4.3), ('emsn', .04, .96, 3.3, 3.75)])), ('ok', 9, dict(im='shop4', bd=[('okb', .04, .6, 3.0, 4.0)], win=[('okw', .3, .95, 2.35, 2.95)])), ('', 12, dict(im='shop4')), ('gagga', 7, dict(im='shop1', aw='#6a6b6e', bd=[('gagga', .2, .8, 2.55, 3.1)])), ('italyo', 7, dict(im='shop3', bd=[('italyo', .02, .98, 2.75, 4.7)], fr='#4a3527')), ('sbux', 8, dict(im='shop0', fr='#2b2d2e', sg=[('sbux', .02, .98, 4.7, 5.5)]))]
    C1 = [('corner', 8, dict(im='shop0', fr='#2b2d2e'))]
    W1 = [('sbux', 11, dict(im='shop0', fr='#2b2d2e', sg=[('sbux', .1, .95, 4.7, 5.5)])), ('ent', 6.5, dict(t='ent', sg=[('zic', .02, .48, 6.1, 6.6), ('melody', .5, .98, 6.1, 6.6), ('piano', .02, .48, 5.4, 5.9), ('pure', .5, .98, 5.4, 5.9), ('ems', .05, .9, 4.4, 5.2)])), ('sikd', 6, dict(im='shop4', bd=[('sikd', .1, .9, 3.0, 3.9)], fr='#1f2021')), ('mega', 6.5, dict(im='shop3', aw='#f0c22a', fr='#f0c22a', bd=[('mega', .05, .95, 3.35, 5.0)])), ('olive', 10, dict(im='shop2', fr='#dfe2dc', sg=[('olive', .1, .9, 4.4, 5.2)])), ('', 8, dict(im='shop4')), ('ent', 5, dict(t='ent', sg=[('eoso', .04, .96, 5.3, 5.75), ('wonj', .04, .96, 4.7, 5.15), ('haneulp', .04, .96, 4.1, 4.55)])), ('baek', 6, dict(im='shop3', aw='#c9b48e', bd=[('baek', .02, .98, 3.2, 4.5)])), ('moms', 7, dict(im='shop1', aw='#5a3a3e', bd=[('moms', .02, .98, 3.2, 4.5)])), ('manyeo', 6.5, dict(im='shop3', aw='#b8302a', bd=[('manyeo', .03, .97, 3.1, 5.3)])), ('', 5, dict(im='shop4')), ('areum', 8, dict(im='shop3', bd=[('areum', .05, .95, 3.2, 4.6)], win=[('areumw', .08, .92, .1, 3.0)])), ('mokhwa', 6, dict(im='shop3', aw='#d8c49a', bd=[('mokhwa', .02, .98, 3.25, 4.3)], fr='#5a3e30')),
          ('ent', 7, dict(t='ent', sg=[('jang', .02, .48, 5.8, 6.2), ('arth', .5, .98, 5.8, 6.2), ('bbp', .02, .48, 5.2, 5.6), ('gdr', .5, .98, 5.2, 5.6), ('kiwoom', .06, .94, 4.5, 5.0)])), ('eomji', 9, dict(im='shop1', aw='#b8323a', sg=[('eomji', .3, .8, 4.6, 5.6)])), ('', 8, dict(im='shop4')), ('mara', 8, dict(im='shop3', sg=[('mara', .05, .95, 4.5, 5.6)])), ('tmt', 6, dict(im='shop1', bd=[('tmt', .05, .95, 3.9, 5.4)])), ('udon', 7, dict(im='shop3', aw='#e2ddcf', sg=[('udon', .08, .92, 4.4, 5.5)])), ('tom', 17, dict(im='shop0', aw='#1f2021', bd=[('tomad', .03, .97, 3.3, 4.5)], sg=[('tom', .12, .9, 5.1, 6.0)])), ('ent', 7, dict(t='ent', sg=[('odri', .04, .96, 6.0, 6.5), ('cgolf', .04, .96, 5.45, 5.9), ('yongin', .04, .96, 4.9, 5.35), ('merry', .04, .96, 4.3, 4.8), ('icecafe', .04, .96, 3.75, 4.2), ('jihye', .04, .96, 3.2, 3.65)])), ('prime', 24, dict(im='shop2', bd=[('primeb', .06, .6, 3.4, 4.6)], sg=[('prime', .06, .72, 4.9, 6.2)]))]
    s = 0; Q = fitw(Ln, N1) + fitw(Lc, C1) + fitw(Lw, W1)
    for i, (k, b, q) in enumerate(Q):
        w = R.w(s, s + b); c = w.P(w.L / 2, 1.2, 0); y = Y(gh(c[0] * S + OX, c[2] * S + OZ)) + .04; nm = '마장로' if s < Ln else '난계로'; PART[0] = f'북서 상가({nm} 쪽)'
        for j in range(n_ := (max(1, round(b / 6.5)) if q.get('t') != 'ent' else 1)): v = R.w(s + b * j / n_, s + b * (j + 1) / n_); front(v, y, q)
        skin(w, s, y + 3.15, lambda t, y=y: y + 4.15 + .5 * sin(t / 7.5) + (.9 if abs(t - Ln - Lc / 2) < 9 else 0) if q.get('t') != 'ent' else y + 3.2, top)
        signs(w, y, .16, q.get('bd', [])); [w.sg(kk, L0, L1, -.4, y + u, y + v_, False) for kk, L0, L1, u, v_ in [(kk, w.L * a_, w.L * b_, u, v_) for kk, a_, b_, u, v_ in q.get('win', [])]]; signs(w, y, .12, q.get('sg', []))
        if k == 'corner': w.sg('centlas', w.L * .06, w.L * .94, .14, top(s) - 1.9, top(s) - .5); w.sg('sbdot', w.L * .42, w.L * .58, .16, y + 3.4, y + 4.6)
        w.top('grass', -.1, w.L + .1, -1.9, -.4, yw + .1); s += b
    w = R.w(0, .6); w.lt('beige', 0, -1.6, 0, w.P(0, 0, yw)[1] - 7, top(0)); w = R.w(R.L - .6, R.L); w.rt('beige', w.L, -2.2, 0, yw - 7, top(R.L)); w = Wall(D(288, 1446), D(310, 1452)); w.face('beige', -.4, w.L, .2, yw - 7, yw + 1.1)
    for a, b, c, d, h0, h1 in ((279, 312, 552, 625, .6, 3.0), (303, 319, 1080, 1150, .3, 1.8), (315, 332, 1398, 1437, .3, 1.8), (548, 574, 820, 912, 0, .9)): boxp((a, c), (b, d), yw + h0, yw + h1, 'louvb', '#2f3235')
def boxp(p, q, y0, y1, m, cap='#8b8a86', col=None):
    a, b, c, d = D(p[0], p[1]), D(p[0], q[1]), D(q[0], q[1]), D(q[0], p[1])
    for u, v in ((a, b), (b, c), (c, d), (d, a)): Wall(u, v).face(m, 0, dist(u, v) / S, 0, y0, y1, None, col)
    t = [V3(v, y1) for v in (b, c, d, a)]; quad('paint', *t, None, cap)
def flat(g, y, m='paint', col='#8d8c88', down=False):     # 지붕·바닥 판
    V, T_ = earcut(g); t = TX.get(m, (0, (1, 1)))[1]
    for a, b, c in T_:
        if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
        if down: b, c = c, b
        q = [V3(V[i], y) for i in (a, b, c)]; tri(m, *q, [(v[0] / t[0], v[2] / t[1]) for v in q], col if m == 'paint' else None)
def flight(a, b, w, y0, y1, m='gran2'):                   # 바깥 계단(px a 아래 → b 위, 폭 m)
    A, B = [np.array((X(p[0]), Z(p[1]))) for p in (D(*a), D(*b))]; n = max(3, round((y1 - y0) / .18)); u = (B - A) / dist(A, B); v = np.array((-u[1], u[0])) * w / 2
    for i in range(n): p, q = A + (B - A) * i / n, A + (B - A) * (i + 1) / n; h = y0 + (y1 - y0) * (i + 1) / n; k = y0 + (y1 - y0) * i / n; e = lambda c, s, y: (c[0] + s * v[0], y, c[1] + s * v[1]); quad(m, e(p, -1, k), e(p, 1, k), e(p, 1, h), e(p, -1, h)); quad(m, e(p, 1, k), e(p, -1, k), e(p, -1, h), e(p, 1, h)); quad(m, e(p, -1, h), e(p, 1, h), e(q, 1, h), e(q, -1, h)); quad(m, e(q, -1, h), e(q, 1, h), e(p, 1, h), e(p, -1, h)); [(quad(m, e(p, s, y0 - .6), e(q, s, y0 - .6), e(q, s, h), e(p, s, h)), quad(m, e(q, s, y0 - .6), e(p, s, y0 - .6), e(p, s, h), e(q, s, h))) for s in (1, -1)]
    for s in (1, -1): P = [(A + (B - A) * t + v * s * .97) * S + (OX, OZ) for t in np.linspace(0, 1, 6)]; fence([tuple(p) for p in P], 'bfence', 1.0, None, [(y0 + (y1 - y0) * t) * S for t in np.linspace(0, 1, 6)])
# ── 왕십리로길 쪽: 흰 화강석 기둥, 난간 달린 열린 복도, 위쪽 회갈색 판 ──
def emall(k, hs, F1, F2, F3=()):
    a, b = EB[k]; w = Wall(D(EX, b), D(EX, a)); y = Y(FL[k]); yt = Y(WT[WK[k]]) + .02; L = w.L; PART[0] = f'{k}동 상가({WK[k]}동 밑, 왕십리로길)'; ns = '밑'
    col = lambda s, y0, y1, o=.1, m='white', t=.28: w.box(m, max(0, s - t), min(L, s + t), -1.4, o, y0, y1, None, 'frl')
    ey = y
    for f, (h, F) in enumerate(zip(hs, (F1, F2, F3))):
        s = 0; Q = fitw(L, F); d = 1.0 if f == 0 else 1.6; yo = ey + h - .5; recess(w, 0, L, d, ey - (.6 if f == 0 else 0), yo, 'white', 'paver')
        for j, (kk, bw, q) in enumerate(Q):
            e = s + bw; im = q.get('im', 'shop4' if f == 0 else 'winb'); n = max(1, round(bw / 5.5)); col(s, ey - .6, yo, .1, 'dkgr' if j % 3 == 2 and f == 0 else 'white')
            if q.get('t') == 'pass': w.face('paint', s, e, -d + .02, ey, yo, None, '#17191b')
            else: w.pic(im, s + .28, e - .28, -d + .02, ey, yo - .3, n)
            for u in ('fr',):
                if q.get(u): w.box('paint', s + .28, e - .28, -d + .02, -d + .12, ey + 2.5, yo, q[u], 'fb')
            w.box('louvb', s + .28, e - .28, -.35, -.05, yo - .72, yo, None, 'fb')
            if q.get('aw'): r = [w.P(s + .3, 1.1, yo - .95), w.P(e - .3, 1.1, yo - .95), w.P(e - .3, 0, yo - .2), w.P(s + .3, 0, yo - .2)]; quad('paint', *r, None, q['aw']); quad('paint', *r[::-1], None, '#33363a')
            for g_, u0, u1 in q.get('sg', []): w.sg(g_, s + .3 + (bw - .6) * u0, s + .3 + (bw - .6) * u1, .08, yo - .84, yo + .06)
            for g_, u0, u1 in q.get('win', []): w.sg(g_, s + .3 + (bw - .6) * u0, s + .3 + (bw - .6) * u1, -d + .06, ey + .1, yo - .9)
            if f: w.pic('signglass', s + .28, e - .28, -.05, ey, ey + 1.05, n); w.back('signglass', s + .28, e - .28, -.07, ey, ey + 1.05)
            for g_, u0, u1 in q.get('rl', []): w.sg(g_, s + .3 + (bw - .6) * u0, s + .3 + (bw - .6) * u1, .02, ey + .1, ey + 1.05, False)
            s = e
        col(L, ey - .6, yo); w.box('white', 0, L, -.3, .12, yo, ey + h, None, 'fb'); ey += h
    w.face('white', 0, L, 0, ey, yt); s = 0
    for kk, bw, q in fitw(L, F2): e = s + bw; w.box('dkgr', max(0, s - .35), min(L, s + .35), 0, .07, ey, yt - .4, None, 'frl') if s else None; yt - ey > 1.4 and not q.get('lt') and w.face('taupe', s + .7, e - .7, .04, ey + .35, yt - .75); q.get('lt') and w.sg(q['lt'], s + bw * .35, s + bw * .75, .12, max(ey + .2, yt - 2.6), yt - .5); s = e
    w.box('white', -.1, L + .1, -.2, .16, yt - .45, yt, None, 'fbt')
    for p, r in (((EX, a), (EW, a)), ((EW, b), (EX, b)), ((EW, a), (EW, b))):
        v = Wall(D(*p), D(*r)); v.face('white', 0, v.L, 0, y - 3, yt)
        if v.L > 15: [v.pic('bwin', c - 2.2, c + 2.2, .04, Y(BASE0[WK[k]]) + 1.0, Y(BASE0[WK[k]]) + 2.4, .5) for c in np.arange(4, v.L - 3, 6.5)]
    flat(BX(EW, EX, a, b), yt - .03); return y
def emalls():
    sg = lambda k, a=.03, b=.97: [(k, a, b)]
    emall('A', (3.55, 3.3), [('beonji', 5, dict(im='shop3', sg=sg('beonji'), win=sg('beonw', .05, .95))), ('meal', 4, dict(im='shop1', sg=sg('meal'))), ('lazes', 7, dict(im='shop0', sg=sg('lazes'), fr='#1f2123')), ('kkul', 6, dict(im='shop3', sg=sg('kkul'))), ('', 3, dict(t='pass')), ('joeun', 6, dict(im='shop3', sg=sg('joeun'), win=sg('joeunw', .1, .9))), ('richi', 5.5, dict(im='shop3', sg=sg('richi'), win=sg('richiw', .1, .9))), ('', 5.5, dict(im='shop2', aw='#d8842e'))],
          [('kkomi', 6, dict(sg=sg('kkomi', .1, .9), rl=sg('kkomiw', .15, .85))), ('', 6, {}), ('smart', 6, dict(sg=sg('smart'), rl=sg('smartw'))), ('moon', 7, dict(sg=sg('moon', .05, .7), rl=[('moonw', .1, .6)])), ('', 6, {}), ('ikk', 6, dict(sg=sg('ikk', .1, .9), lt='lA'))])
    emall('B', (3.55, 3.3), [('niceg', 7, dict(im='shop3', sg=sg('niceg', .1, .9))), ('shain', 6, dict(im='shop4', sg=sg('shain'), win=[('shainw', .55, .95)])), ('white', 5, dict(im='shop1', sg=sg('white', .1, .9))), ('sinb', 5.5, dict(im='shop3', sg=sg('sinb'))), ('thedan', 5, dict(im='shop2', sg=sg('thedan'))), ('guksu', 6.5, dict(im='shop1', sg=sg('guksu', .2, .8))), ('otto', 7, dict(im='shop0', sg=sg('otto', .1, .9), fr='#1f2021'))],
          [('brain', 7, dict(sg=sg('brain', .05, .6), rl=sg('brainw'))), ('art', 7, dict(sg=sg('art'), rl=[('artw2', .03, .47), ('artw', .53, .97)])), ('', 5, {}), ('tudu', 6, dict(sg=sg('tudu', .1, .9), rl=sg('tuduw'))), ('eye3', 7, dict(sg=sg('eye3'), rl=[('eyew3', .05, .5)])), ('lines', 7, dict(sg=sg('lines'), rl=sg('linew'), lt='lB'))])
    emall('C', (3.7, 3.4), [('rabo', 5, dict(im='shop1', sg=sg('rabo'), fr='#5a3f6e')), ('yoyo', 4, dict(im='shop3', sg=sg('yoyo'), fr='#d9c23a')), ('katsu', 7, dict(im='shop1', sg=sg('katsu', .15, .85))), ('myung', 6, dict(im='shop3', sg=sg('myung'), win=sg('myungw', .08, .92))), ('', 3, dict(t='pass')), ('eutt', 5, dict(im='shop4', sg=sg('eutt'), win=sg('euttw', .1, .9))), ('venti', 5.5, dict(im='shop3', aw='#c8303a', sg=sg('venti'))), ('', 5, dict(im='shop4', aw='#6fb08a'))],
          [('raon', 12, dict(sg=sg('raon', .3, .75), rl=[('raonw', .04, .48), ('raonw', .52, .96)])), ('pullim', 7, dict(sg=sg('pullim'), rl=[('pulw', .1, .9)])), ('', 3, {}), ('inter', 6, dict(sg=sg('inter', 0, .8), rl=[('interw', .03, .97)])), ('arco', 6, dict(sg=sg('arco'), rl=sg('arcw'), lt='lC'))])
    y = emall('D', (3.8, 3.4, 3.4), [('bdduk', 8, dict(im='shop1', sg=sg('bdduk', .25, .75))), ('', 6, dict(im='shop4')), ('pharm', 5, dict(im='shop2', sg=sg('pharm'))), ('eye2', 6, dict(im='shop4', sg=sg('eye2', .05, .95), win=[('eyew', .1, .5)])), ('', 5.5, dict(im='shop4', win=[('eyew', .4, .9)]))],
              [('bae', 8, dict(sg=sg('bae', .2, .8))), ('', 6, {}), ('platf', 5, dict(sg=sg('platf'))), ('dajeong', 5.5, dict(sg=[('dajeong', .02, .48), ('aijin', .5, .98)], rl=[('dajw', .03, .48), ('aijw', .52, .97)])), ('pilone', 6, dict(sg=sg('pilone'), rl=sg('pilw'), lt='lD'))], [('', 8, {}), ('', 6, {}), ('hana1', 5, dict(rl=[('hana1', .03, .47), ('hana2', .5, .97)])), ('hana', 5.5, dict(sg=sg('hana'), rl=[('hana3', .2, .8)])), ('oai', 6, dict(sg=sg('oai')))])
    # D동 북쪽 모서리: 안과 유리벽, 2층 동물병원 둥근 발코니
    PART[0] = 'D동 상가(마장로 모서리)'; w = Wall(D(*DP[2]), D(*DP[1])); n_ = Wall(D(*DP[1]), D(*DP[0])); ws = Wall(D(*DP[0]), D(1200, 789)); T9 = y + 9.2
    for v in (w, n_, ws): v.face('white', 0, v.L, 0, y - .8, T9); v.box('white', -.05, v.L + .05, -.3, .14, T9 - .4, T9, None, 'ftbk')
    w.pic('shop0', .5, w.L - .4, .05, y, y + 3.1, 2); n_.pic('shop4', .4, n_.L - .4, .05, y, y + 3.1, 1); w.box('paint', .1, w.L, 0, .5, y + 3.15, y + 3.95, '#a7abad', 'frltb'); w.sg('eye1', .2, w.L - .1, .54, y + 3.2, y + 3.9); n_.box('paint', 0, n_.L, 0, .5, y + 3.15, y + 3.95, '#a7abad', 'frltb')
    for v, a_, b_ in ((w, .1, w.L), (n_, 0, n_.L)): v.box('gran2', a_, b_, 0, 1.0, y + 4.0, y + 4.2, None, 'frltb'); v.pic('signglass', a_, b_, 1.0, y + 4.2, y + 5.3, 3); v.back('signglass', a_, b_, .98, y + 4.2, y + 5.3); v.pic('winb', a_ + .3, b_ - .2, .05, y + 4.3, y + 6.3, 1); v.box('paint', a_, b_, 0, .8, y + 6.3, y + 7.2, '#57483a', 'frltb')
    w.sg('beige', .6, w.L - .3, .86, y + 6.35, y + 7.15); flat(Polygon(D_(*DP, (1290, 790), (1200, 790))), T9 - .03); flight((1200, 731), (1243, 731), 1.8, YG(*D(1196, 731)), y + 4.1)
    # 동과 동 사이 연결다리(나무 기둥)
    for (a, b, ks, ye) in ((968, 1042, 'D', (FL['C'], 3.7, 7.1)), (1255, 1303, 'B', (FL['B'], 3.55, 6.85))):
        g = BX(1268, EX, a, b); y0 = Y(ye[0]); q = Wall(D(EX, b), D(EX, a)); r = Wall(D(1268, a), D(1268, b))
        for h, t in ((ye[1], .35), (ye[2], .5)):
            flat(g, y0 + h, 'gran2'); flat(g, y0 + h - t, 'paint', '#c9c9c6', True); [v.face('white', 0, v.L, 0, y0 + h - t, y0 + h) for v in (q, r)]
        for v in (q, r): v.pic('signglass', 0, v.L, 0, y0 + ye[1], y0 + ye[1] + 1.05, 3); v.back('signglass', 0, v.L, -.02, y0 + ye[1], y0 + ye[1] + 1.05)
        for s in np.arange(1.2, q.L - .6, 1.5): q.box('paint', s - .09, s + .09, -.1, .1, y0 + ye[1] - .4, y0 + ye[2] - .8 + .5 * sin(s * 2.1), '#8a5f42', 'frlk')
        for yy in np.linspace(a + 6, b - 6, max(2, round((b - a) / 26))): boxp((1283, yy - 2), (1288, yy + 2), y0 - 1.5, y0 + ye[2] - .3, 'white'); boxp((1269, yy - 2), (1274, yy + 2), y0 - 2.5, y0 + ye[2] - .3, 'white')
    y1 = Y(FL['A']); w = Wall(D(EX, 1638), D(EW, 1638)); p, r = w.P(1.2, .06, 0), w.P(8.6, .06, 0); _sign0('comst', (p[0], p[2]), (r[0], r[2]), y1 + 4.2, y1 + 4.95, 0); flight((1284, 1631), (1238, 1631), 1.7, YG(*D(1288, 1631)), y1 + 3.6); flight((1284, 1524), (1240, 1524), 1.7, YG(*D(1288, 1524)), Y(FL['B']) + 3.6)
# ── 남서쪽 상가 ──
def south(R, y, Q, wave, top, h=3.3):
    s = 0
    for k, b, q in Q:
        w = R.w(s, s + b); n = max(1, round(b / 6.5)) if q.get('t') != 'ent' else 1
        vx = [R.l.project(Point(p)) / S for p in R.l.coords[1:-1]]; cu = lambda m: (lambda C: [c for i, c in enumerate(C) if i == 0 or c - C[i - 1] > .05])(sorted([s + b * j / m for j in range(m + 1)] + [v for v in vx if s + .3 < v < s + b - .3]))      # 꺾이는 점에서 나눠 벽이 선을 따라 돌게
        C = cu(n); [front(R.w(c, e), y, q, h=h) for c, e in (zip(C, C[1:]) if q.get('t') != 'ent' else [(s, s + b)])]
        C = cu(1); [skin(R.w(c, e), c, y + h, wave, top) for c, e in zip(C, C[1:])]; signs(w, y, .3, q.get('bd', [])); signs(w, y, .26, q.get('sg', [])); [w.sg(kk, w.L * a_, w.L * b_, -.44, y + u, y + v_, False) for kk, a_, b_, u, v_ in q.get('win', [])]; s += b
def swest():
    ys_, tp = Y(FS), Y(TP); top = lambda s: tp + .9; bd = lambda k, a=.02, b=.98, u=3.3, v=4.35: [(k, a, b, u, v)]
    PART[0] = '남서 상가 127동 밑(왕십리로)'; R = Run(*SF127); Q = fitw(R.L, [('ent', 8.5, dict(t='ent', sg=[('centlas', .06, .94, 6.6, 8.2), ('jeju', .04, .5, 5.7, 6.35), ('yangs', .54, .96, 5.7, 6.3), ('jeong', .04, .5, 5.0, 5.55), ('dg', .54, .96, 5.0, 5.55), ('hansol', .04, .5, 4.3, 4.85), ('naill', .54, .96, 4.3, 4.85)])), ('jackson', 8, dict(im='shop3', bd=bd('jackson'), win=[('jackw', .05, .3, .5, 2.6)], fr='#c8303a')), ('tak', 6, dict(im='shop0', sg=bd('tak', .08, .92, 3.4, 4.3))), ('subway', 6.5, dict(im='shop1', bd=bd('subway'), fr='#2f6a3a')), ('dak', 10, dict(im='shop3', bd=bd('dak'), aw='#23262a')), ('oil', 7, dict(im='shop3', bd=bd('oil')))])
    wv = lambda s: ys_ + (4.5 + 1.9 * exp(-((s - 13) / 5.5) ** 2) if s > 6 else 3.35) + .5 * exp(-((s - 30) / 9) ** 2); south(R, ys_, Q, wv, top)
    w = R.w(0, 8); [cyl('paint', *w.P(s, .7, 0)[::2], ys_ - .4, ys_ + 3.3, .38, n=10, col='#3a3d40', cap=False) for s in (.6, 4.2, 7.6)]
    PART[0] = '남서 상가 128동 밑(왕십리로)'; R = Run(*SF128[:3]); Q = fitw(R.L, [('hyun', 14, dict(im='shop2', bd=[('hyun', .02, .98, 3.3, 5.0)], fr='#3a302b')), ('lease', 5, dict(im='shop4', win=[('lease', .1, .9, 1.0, 2.6)])), ('toro', 6, dict(im='shop1', bd=bd('toro'), aw='#b84038')), ('slow', 5, dict(im='shop3', bd=bd('slow'), aw='#2a5aa8')), ('mong', 5, dict(im='shop3', bd=bd('mong'))), ('salady', 4.5, dict(im='shop2', sg=bd('salady', .04, .96, 3.4, 4.2))), ('masi', 6, dict(im='shop3', bd=bd('masi')))]); _k = Run(*SF128[2:]); south(_k, ys_, [('', _k.L, dict(im='shop4'))], lambda s: ys_ + 5.0, top); south(R, ys_, Q, lambda s: ys_ + 4.5 + 1.3 * sm(np.array((s - 13) / 6.)) * (1 - .25 * sm(np.array((s - 26) / 8.))), top)
    # 127·128동 사이: 남쪽 통로, 북쪽 주차장 입구와 어린이집 데크
    tl = Y(FN['127']) + 9.0; w = Wall(D(598, 2090), D(626, 2099)); w.face('beige', 0, w.L, -.6, ys_ + 3.2, tl); recess(w, 0, w.L, 5, ys_ - .3, ys_ + 3.2, 'beige', 'paver'); w.face('paint', 0, w.L, -5, ys_ - .3, ys_ + 3.2, None, '#17191b')
    PART[0] = '남서 상가 북쪽(연결도로)'; yn = Y(FN['127']); w = Wall(D(632, 1834), D(592, 1834)); w.face('beige', 0, w.L, 0, yn + 3.1, yn + 4.2); recess(w, .3, w.L - .5, 7, yn - .3, yn + 3.1, 'beige', 'ramp'); w.face('paint', .3, w.L - .5, -7, yn - .3, yn + 3.1, None, '#101112'); w.box('beige', -.1, .3, -.3, .05, yn - .4, yn + 4.2, None, 'frl'); w.box('beige', w.L - .5, w.L, -.3, .05, yn - .4, yn + 4.2, None, 'frl')
    p, r = w.P(.4, .1, 0), w.P(w.L - .5, .1, 0); _sign0('parkin', (p[0], p[2]), (r[0], r[2]), yn + 3.3, yn + 4.05, 0); p, r = w.P(1.6, .1, 0), w.P(w.L - 1.8, .1, 0); _sign0('resid', (p[0], p[2]), (r[0], r[2]), yn + 2.75, yn + 3.08, 0); w.top('paver', -.1, w.L, -2.6, 0, yn + 4.2); w.pic('signglass', -.1, w.L, -.05, yn + 4.2, yn + 5.3, 3); w.back('signglass', -.1, w.L, -.07, yn + 4.2, yn + 5.3); w.face('beige', -.1, w.L, -2.6, yn + 4.2, tl); w.pic('bwin', 1.2, w.L - 1.2, -2.55, yn + 4.4, yn + 6.6, .6)
    flat(BX(597, 633, 1850, 2094), tl - .5, 'grass'); lw = Wall(D(598, 2090), D(626, 2099)); lw.back('beige', 0, lw.L, -.9, tl - .5, tl)
    # 북면
    def north(R, y, Q, wave, top, y2=(4.4, 7.7)):
        s = 0
        for k, b, q in Q:
            w = R.w(s, s + b); n = max(1, round(b / 6.5)) if q.get('t') not in ('ent', 'park') else 1; t = q.get('t')
            if t == 'pil':                              # 검은 돌 기둥이 있는 필로티
                recess(w, 0, w.L, 2.2, y - .3, y + 3.5, 'black', 'paver'); w.pic('bwin', 0, w.L, -2.18, y, y + 3.4, w.L / 9); [w.box('black', a, min(w.L, a + 1.3), -.5, .02, y - .5, y + 3.5, None, 'frl') for a in np.arange(0, w.L - .5, 4.4)]
            elif t == 'park': recess(w, .4, w.L - .4, 7, y - .3, y + 3.0, 'beige', 'ramp'); w.face('paint', .4, w.L - .4, -7, y - .3, y + 3.0, None, '#101112'); [w.box('gran2', a, a + .4, -.3, .1, y - .5, y + 3.5, None, 'frl') for a in (0, w.L - .4)]; w.face('gran2', .4, w.L - .4, .05, y + 3.0, y + 3.5)
            elif t == 'solid': w.face('black' if q.get('bk') else 'beige', 0, w.L, 0, y - 2.4, y + 3.5); [w.face('louvb', a, a + 2.2, .04, y + 1.2, y + 2.6) for a in np.arange(1.5, w.L - 2.5, 4.5)]
            else: [front(R.w(s + b * j / n, s + b * (j + 1) / n), y, q, h=3.5) for j in range(n)]
            w.face('beige', 0, w.L, 0, y + 3.5, y + y2[0])
            if q.get('blank'): w.face('beige', 0, w.L, 0, y + y2[0], y + y2[1])
            else: w.rt('beige', 0, -.3, 0, y + y2[0], y + y2[1]); w.lt('beige', w.L, -.3, 0, y + y2[0], y + y2[1]); w.pic(q.get('g', 'bwin'), 0, w.L, -.3, y + y2[0], y + y2[1], max(.5, w.L / 11)); w.top('beige', 0, w.L, -.3, 0, y + y2[0])
            skin(w, s, y + y2[1], wave, top); signs(w, y, .16, q.get('bd', [])); signs(w, y, .12, q.get('sg', [])); [w.sg(kk, w.L * a_, w.L * b_, -.24, y + u, y + v_, False) for kk, a_, b_, u, v_ in q.get('win', [])]; [(lambda p, r: _sign0(kk, (p[0], p[2]), (r[0], r[2]), y + u, y + v_, 0))(w.P(w.L * a_, .12, 0), w.P(w.L * b_, .12, 0)) for kk, a_, b_, u, v_ in q.get('fx', [])]; s += b
    PART[0] = '남서 상가 127동 밑(연결도로)'; R = Run(*NF127[:3]); Q = fitw(R.L, [('fit', 11, dict(t='pil', bd=[('cafeg', .01, .13, 7.2, 9.0)], sg=[('fitoff', .2, .9, 3.6, 4.2), ('aulyn', .3, .98, 8.2, 9.1)])), ('bike', 12, dict(t='pil', sg=[('genev', .1, .7, 8.2, 9.0)])), ('ent', 6, dict(t='ent', fx=[('n127', .7, .95, 3.6, 4.2)], bd=[('dan', .02, .98, 8.0, 9.0)])), ('barabom', 6, dict(im='shop2', bd=[('barabom', .02, .98, 3.35, 4.3)], sg=[('arum', .02, .98, 8.0, 8.9)])), ('mifen', 6, dict(im='shop3', aw='#3a2a22', fr='#a8703a', bd=[('mifen', .1, .9, 3.3, 4.4)])), ('tower', 5, dict(im='shop3', bd=[('tower', .02, .98, 3.4, 4.3)], sg=[('bottle', -.6, .98, 8.0, 9.2)]))]); north(R, yn, Q, lambda s: yn + 8.0 + .9 * sm(np.array((s - 18) / 16.)) + .5 * sin(s / 9), lambda s: tp + .9)
    PART[0] = '남서 상가 128동 밑(연결도로)'; y8 = Y(FN['128']); R = Run(*NF128[:7]); Q = fitw(R.L, [('ovr', 9, dict(im='shop1', bd=[('ovr', .1, .5, 3.3, 4.2)], sg=[('aug8', .1, .95, 8.0, 9.5)], win=[('dakb', .02, .16, 5.2, 6.6)])), ('', 5, dict(im='shop4')), ('jewon', 7, dict(im='shop1', aw='#2f5fae', sg=[('jewon', .02, .98, 3.55, 4.4), ('senten', .02, .98, 8.2, 9.4)])), ('ent', 8, dict(t='ent', fx=[('n128', .75, .95, 3.6, 4.2)], bd=[('fromme', .1, .8, 8.1, 9.0)], win=[('frommew', .1, .85, 4.6, 6.4)])), ('', 6, dict(im='shop2', fr='#a8c84a')), ('', 5, dict(im='shop4'))]); north(R, y8, Q, lambda s: y8 + 7.75, lambda s: tp + .9 + .9 * cos(s / 11.) ** 2)
    R = Run(NF128[6], NF128[7], NF128[8]); w = R.w(0, 15 * M[2][1] / S); w.face('beige', 0, w.L, 0, y8 - .6, tp + .9); w = Wall(D(*NF128[7]), D(*NF128[8])); front(w, y8, dict(im='shop1'), h=3.3); w.box('beige', -.0, w.L, -.4, 0, y8 + 3.3, tp + .9, None, 'fltk'); w.sg('topb', .2, w.L - .2, .3, y8 + 3.2, y8 + 4.7); w.pic('bwin', 2.0, w.L - 1.6, .05, y8 + 4.9, y8 + 7.2, .7); w.sg('nursery', .8, w.L - .6, .12, y8 + 7.4, y8 + 8.6); flight((700, 1845), (740, 1868), 1.8, y8, y8 + 3.3)
    v = Wall(D(632, 1850), D(632, 2100)); v.face('beige', 0, v.L, 0, y8 - .5, tp + .9); v = Wall(D(598, 2090), D(598, 1802)); v.face('beige', 0, v.L, 0, y8 - .5, tp + .9); v = Wall(D(*NF127[0]), D(592.5, 1802)); v = Wall(D(598, 1836), D(598, 1802)); v.face('beige', 0, v.L, .02, y8 - .5, tp + .9); v = Wall(D(598, 1802), D(592, 1802)); v.face('beige', 0, v.L, 0, yn - .5, tp + .9); w.top('paint', 0, w.L, -.5, .1, tp + .9, '#8d887f')
    PART[0] = '남서 상가 128동 동쪽(큰 계단)'; w = Wall(D(890, 2080), D(890, 1900)); w.face('beige', 0, w.L, 0, y8 - .6, tp + .9); w.pic('bwin', 14, w.L - .4, .05, y8 + 5.4, y8 + 7.7, 1.2); w.pic('bwin', 3, 12, .05, ys_ + .1, ys_ + 3.0, .8); w.box('paint', 0, w.L, -.5, .1, tp + .74, tp + .9, '#7b766e', 'ft')
    # 난계로 쪽: 검은 돌 기단 위 1층
    PART[0] = '남서 상가 127동 밑(난계로)'; R = Run(*NF127[2:], *WF127[1:]); L = R.L; Q = fitw(L, [('', 5, dict(im='shop4')), ('bshop', 6, dict(im='shop3', bd=bd('bshop', .1, .9, 3.3, 4.8))), ('', 5, dict(im='shop4')), ('deohan', 6, dict(im='shop3', bd=bd('deohan'))), ('laundry', 7, dict(im='shop2', bd=bd('laundry'), fr='#cfe04a')), ('', 3, dict(im='shop4'))]); _c = LineString(D_(*WF127[1:])).length / S; Q = fitw(L - _c, [q for q in Q]) + [('', _c, dict(im='shop4'))]; wv = lambda s: ys_ + 4.4 + 1.6 * abs(((s / 9.) % 2) - 1); south(R, ys_, Q, wv, top); s = 0
    vx = [R.l.project(Point(p)) / S for p in R.l.coords[1:-1]]
    for k, b, q in Q:
        C = sorted([s, s + b] + [v for v in vx if s + .3 < v < s + b - .3])
        for c, e in zip(C, C[1:]): w = R.w(c, e); w.box('black', -.1, w.L + .1, -.1, .35, yn - 1.2, ys_ - .02, None, 'ft'); w.L > 4.5 and w.face('louvb', .8, w.L - .8, .38, yn + 1.1, ys_ - .7)
        s += b
    for g in (PODS['127'].difference(BX(598, 700, 1700, 2300)), PODS['128'].difference(BX(500, 632, 1700, 2300))): [(flat(q, tp - .02, 'paint', '#a3a199'), [flat(e, tp + .05, 'grass') for e in geoms(q.buffer(-1.4).difference(unary_union([foot(k, 'base').buffer(1.2) for k in ('127', '128')])), 6)]) for q in geoms(g, 5)]
    # 131동 밑
    PART[0] = '남서 상가 131동 밑(왕십리로)'; y3 = Y(FS131); t3 = Y(TP131); R = Run(*SF131); Q = fitw(R.L, [('metro', 8, dict(im='shop1', bd=bd('metro'), win=[('metrow', .1, .6, .5, 3.0)])), ('marajs', 5.2, dict(im='shop3', bd=bd('marajs'), aw='#e8b82a')), ('bagel', 5, dict(im='shop1', bd=bd('bagel'), aw='#c8383a')), ('', 5, dict(im='shop4')), ('clean', 5.5, dict(im='shop2', bd=bd('clean'), aw='#2f7fc0')), ('garden', 5, dict(im='shop3', bd=bd('garden'))), ('gs25', 6.5, dict(im='shop2', bd=bd('gs25'), aw='#2f6ab0'))]); south(R, y3, Q, lambda s: y3 + 5.0 + .5 * sm(np.array((s - 6) / 10.)), lambda s: t3 + .8); w = R.w(0, R.L); w.sg('urbant', 14, 24, .14, y3 + 5.9, y3 + 6.9)
    PART[0] = '남서 상가 131동 밑(연결도로)'; yb = Y(FN['131']); R = Run(*NF131); Q = fitw(R.L, [('', 10, dict(t='solid', blank=1, sg=[('obyun', .45, .98, 7.0, 7.9)])), ('', 8, dict(t='solid', win=[('mising', .3, .5, 5.4, 7.0)], sg=[('coinw', .1, .9, 7.75, 8.4)])), ('ent', 7, dict(t='ent', sg=[('biz131', .1, .9, 3.55, 4.2), ('urbant', -.4, 1.2, 9.4, 10.2)])), ('', 7, dict(t='solid', bk=1)), ('jdong', 10, dict(t='park', fx=[], bd=[('jdong', .03, .97, 3.9, 4.75), ('jpark', .03, .97, 3.05, 3.85)], win=[('udog', .3, .55, 4.7, 7.3)])), ('', 2, dict(t='solid', blank=1))]); north(R, yb, Q, lambda s: yb + 7.75 + (1.5 - .035 * s), lambda s: t3 + .8 + .4 * (1 - s / R.L))
    for p, r, base in (((932, 1911), (932, 2096), yb), ((1166, 2096), (1166, 1969), yb)): w = Wall(D(*p), D(*r)); w.face('beige', 0, w.L, 0, base - 1, t3 + .8); w.box('paint', 0, w.L, -.5, .1, t3 + .64, t3 + .8, '#7b766e', 'ft'); w.face('teal', 2, w.L - .2, .04, y3 + 4.6, y3 + 5.5)
    [flat(q, t3 - .02, 'paint', '#a3a199') for q in geoms(PODS['131'], 5)]; g = Wall(D(1060, 1946), D(932, 1912)); g.box('louvb', .4, g.L - .4, -1.4, -.9, t3, t3 + 2.6, None, 'frltk')
boxp_ = boxp; nwall(); emalls(); swest()
save(os.path.join(OUTD, 'shops.glb'), 'CentrasShops'); G.clear()
