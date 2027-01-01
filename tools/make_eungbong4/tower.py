# 아파트 동(동마다 GLB 하나). 모델 좌표 = m, 원점 = 동 가운데, y 0 = 1층 바닥, -z 북쪽. build.py가 읽어 들인다
FH, PAR = 2.7, 1.25                                     # 층 높이, 옥상 난간벽
class LW(Wall):                                         # 모델 m 좌표 벽
    def __init__(w, p, r): w.a, b = np.array(p, float), np.array(r, float); w.L = float(np.hypot(*(b - w.a))); w.u = (b - w.a) / w.L; w.n = np.array((-w.u[1], w.u[0]))
COL = {  # 세대 사이 세로 띠(앞), 복도 난간 띠, 옆벽
 'A': dict(pil=['#d9d3c6', '#cfc8ba'], band=['#f1efe9'], end='#efece4', wall='#edebe4', acc='#cfc8ba', roof='roofA', cap='#f2f0ea', base='#c9c3b7'),
 'H': dict(pil=['#dcd9d0', '#a9c4de', '#dcd9d0', '#dcd9d0'], band=['#f0eee8', '#f0eee8', '#a9c4de'], end='#f0eee7', wall='#e9e7e1', acc='#a9c4de', roof='roofH', cap='#f4f3ee', base='#cfc9bd'),
 'D': dict(pil=['#a8503c', '#d9d9d6'], band=['#f2f1ee'], end='#4a5360', wall='#eceae6', acc='#a8503c', roof='roofD', cap='#e6e4df', base='#c4c0b8'),
 'B': dict(pil=['#77727e', '#d6d2ca', '#b9b2a8'], band=['#555a6c', '#948b84', '#eef1ef', '#eef1ef'], end='#8c8a90', wall='#dedbd4', acc='#77727e', roof='roofA', cap='#e9e6df', base='#b9b2a8')}
CELLN = btex.NC * btex.NR
def cell(i, u0=0, u1=1): c, r = i % btex.NC, (i // btex.NC) % btex.NR; e = .0012; return ((c + u0) / btex.NC + e, r / btex.NR + e, (c + u1) / btex.NC - e, (r + 1) / btex.NR - e)
def pane(w, m, s0, s1, o, y0, y1, c): u0, v0, u1, v1 = c; quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
def acbox(w, s, y, o): w.box('paint', s, s + .82, o, o + .34, y, y + .62, '#eceeec', 'frltb'); w.face('paint', s + .08, s + .56, o + .345, y + .08, y + .54, None, '#8b9294')
def zig(w, s0, s1, o, nf, H, c):                        # 옆벽 바깥 계단: 층마다 평평한 난간 + 비스듬한 난간
    d, m = 1.5, (s0 + s1) / 2; w.face('paint', s0, s1, .02, -4, H, None, '#55544f')
    for x in (s0, s1): w.box('paint', x - .1, x + .1, 0, d, -4, H + .4, c, 'frl')
    for i in range(nf):
        y = i * FH; h = 1.05; f = lambda a, ya, b, yb: (quad('paint', w.P(a, d, ya), w.P(b, d, yb), w.P(b, d, yb + h), w.P(a, d, ya + h), None, c), quad('paint', w.P(a, d - .14, ya + h), w.P(a, d, ya + h), w.P(b, d, yb + h), w.P(b, d - .14, yb + h), None, c), quad('paint', w.P(a, 0, ya), w.P(b, 0, yb), w.P(b, d, yb), w.P(a, d, ya), None, '#b9b5ab'))
        f(s0, y, s0 + .8, y); f(s0 + .8, y, m + .5, y + FH / 2); f(m + .5, y + FH / 2, s1, y + FH / 2); w.face('paint', s0 + .2, s1 - .2, d - .25, y + FH / 2 - .1, y + FH / 2, None, '#cfcbc2')
    w.top('paint', s0 - .1, s1 + .1, 0, d, H + .4, c)
def pent(w, s, o0, o1, wd, H, h, c, roof, win=True):    # 옥상 계단실·엘리베이터실
    w.box('paint', s - wd / 2, s + wd / 2, o0, o1, H, H + h, c, 'frlk'); w.top(roof, s - wd / 2, s + wd / 2, o0, o1, H + h); w.box('paint', s - wd / 2 - .12, s + wd / 2 + .12, o0 - .12, o1 + .12, H + h, H + h + .3, '#d9d6ce', 'frlk'); win and w.face('paint', s - .7, s + .7, o1 + .02, H + 1.2, H + 2, None, '#4a575c')
def tower(k, t):
    K = t['c']; C = COL[K]; R = random.Random(k); q = 0
    for bi, b in enumerate(t['B']):
        A, B, W, nf, nu = b['a'], b['b'], b['w'], b['nf'], b['nu']; u = (B - A) / np.hypot(*(B - A)); n = np.array((-u[1], u[0])); H = nf * FH; L = np.hypot(*(B - A)); uw = L / nu; first, last = bi == 0, bi == len(t['B']) - 1
        fw, bw = LW(A + n * W / 2, B + n * W / 2), LW(B - n * W / 2, A - n * W / 2); ea, eb = LW(A - n * W / 2, A + n * W / 2), LW(B + n * W / 2, B - n * W / 2); corr = t['kind'] == 'corr'; off = R.randrange(CELLN)
        # 앞: 거실 쪽 .56은 .55m 튀어나온 발코니 기둥
        for i in range(nu):
            fl = i % 2 == 1; s0 = i * uw; bs = (s0 + uw * .44, s0 + uw) if fl else (s0, s0 + uw * .56); rs = (s0, s0 + uw * .44) if fl else (s0 + uw * .56, s0 + uw); o = .55
            for j in range(nf):
                c = (off + i * 7 + j * 5 + R.randrange(3) * 11) % CELLN; y = j * FH; ub, ur = cell(c, 0, .56), cell(c, .56, 1); ub, ur = (((ub[2], ub[1], ub[0], ub[3]), (ur[2], ur[1], ur[0], ur[3])) if fl else (ub, ur))
                pane(fw, 'front' + K, *bs, o, y, y + FH, ub); pane(fw, 'front' + K, *rs, 0, y, y + FH, ur); fw.box('paint', bs[0] - .05, bs[1] + .05, o, o + .1, y - .1, y + .12, C['cap'], 'ftb')
                if R.random() < .42: acbox(fw, (rs[0] + .25 if fl else rs[1] - 1.07), y + .25, .02)
                if R.random() < .16: acbox(fw, bs[0] + R.uniform(.3, max(.4, bs[1] - bs[0] - 1.3)), y + .22, o + .02)
            fw.lt('paint', bs[0], 0, o, 0, H, C['wall']); fw.rt('paint', bs[1], 0, o, 0, H, C['wall']); fw.top('paint', *bs, 0, o, H, C['cap']); fw.bot('paint', *bs, 0, o, 0, '#8f8b82')
            if i: x = s0; fw.box('paint', x - .32, x + .32, 0, .78, -.1, H + .5, C['pil'][(i - 1) % len(C['pil'])], 'frlt')
        for x in (0, L): fw.box('paint', max(0, x - .3), min(L, x + .3), 0, .62, -.1, H + .4, C['acc'] if K != 'D' else '#d9d9d6', 'frlt')
        # 뒤: 복도형이면 층마다 난간 띠 + 안쪽 벽, 계단실형이면 창 + 계단실 세로 창
        if corr:
            dp = 1.35; bw.top('paint', 0, L, -dp, 0, 0, '#a9a69d')
            for j in range(nf):
                y = j * FH; c = C['band'][0]
                for i in range(nu): pane(bw, 'corr' + K, i * uw, (i + 1) * uw, -dp, y, y + FH, cell((off + i * 3 + j * 7) % CELLN))
                ns = max(1, round(L / 11)); z = L / ns
                for i in range(ns): bw.face('paint', i * z, (i + 1) * z, 0, y - .12, y + 1.08, None, C['band'][(i + bi) % len(C['band'])] if K == 'B' else C['band'][0] if j % 3 or K != 'H' else '#a9c4de'); bw.face('paint', i * z, (i + 1) * z, 0, y + FH - .5, y + FH - .12, None, C['wall'])
                bw.top('paint', 0, L, -.14, 0, y + 1.08, '#cfccc4'); bw.back('paint', 0, L, -.14, y, y + 1.08, '#c4c1b8'); bw.top('paint', 0, L, -dp, -.14, y + .01, '#9f9c94'); bw.bot('paint', 0, L, -dp, 0, y + FH - .5, '#b5b2a9')
            for i in range(nu + 1): x = min(max(i * uw, .2), L - .2); bw.box('paint', x - .2, x + .2, -.3, .04, 0, H, C['wall'] if K != 'B' else '#a39c95', 'frlk')
        else:
            for j in range(nf):
                for i in range(nu): c = cell((off + i * 5 + j * 3 + 4) % CELLN); pane(bw, 'back' + K, i * uw, (i + 1) * uw, 0, j * FH, (j + 1) * FH, c if i % 2 == 0 else (c[2], c[1], c[0], c[3]))
            for i in range(0, nu, 2):                      # 두 세대마다 계단실 + 현관
                x = (i + 1) * uw if i + 1 < nu else i * uw + uw / 2; w2 = 1.5; bw.box('paint', x - w2, x + w2, 0, .7, 0, H + 1.6, C['cap'] if K != 'H' else '#e2dccb', 'frlt')
                for j in range(1, nf): bw.pic('stairw', x - w2 + .2, x + w2 - .2, .72, j * FH - .6, j * FH + .95)
                bw.box('paint', x - 2.4, x + 2.4, .7, 2.7, 2.5, 2.85, C['cap'], 'frltb'); [bw.box('paint', x + e - .14, x + e + .14, 2.3, 2.58, -1.2, 2.5, C['cap'], 'frl') for e in (-2.1, 2.1)]; bw.pic('door', x - 1.3, x + 1.3, .74, 0, 2.4); bw.box('conc', x - 2.3, x + 2.3, .7, 3.2, -.9, -.02, None, 'frlt'); bw.box('conc', x - 1.6, x + 1.6, 3.2, 3.6, -1.1, -.3, None, 'frlt')
                [acbox(bw, x + e, R.randrange(1, nf) * FH + .3, .02) for e in (-3.6, 2.6) if R.random() < .5]
            bw.face('paint', 0, L, .03, H - .15, H + .1, None, C['acc'])
        # 옆벽
        for w, side, ok in ((ea, 'a', first), (eb, 'b', last)):
            w.face('paint', 0, w.L, 0, 0, H + PAR, None, C['end'])
            if not ok: continue
            [w.box('paint', 0, w.L, 0, .025, j * FH * 3, j * FH * 3 + .05, mixc_(C['end']), 'f') for j in range(1, nf // 3 + 1)]; z = None
            if side in t['stairs']: z = (w.L - 4.9, w.L - .3) if side == 'b' else (.3, 4.9); zig(w, *z, 0, nf, H, '#f3f1ea' if K != 'D' else '#e9e8e4')      # 계단은 뒤쪽 모서리에
            c = w.L / 2 if z is None else ((w.L + 4.9) / 2 if side == 'a' else (w.L - 4.9) / 2); no = t['no']; key = {'A': 'A' + no, 'H': 'H' + no, 'D': 'D' + no, 'B': 'B' + no}[K]; v = btex.SG[key]; h = {'A': 6.6, 'H': 5.4, 'D': 8.5, 'B': 6.8}[K]; sw = h * v[0] / v[1]; SIGNQ.append((key, k, w.P(c, .06, H - 2.2 - h), w.n, sw, h))
            if K == 'D' and z is None: vv = btex.SG['Dv' + no]; SIGNQ.append(('Dv' + no, k, w.P(c, .06, H - 24), w.n, 11 * vv[0] / vv[1], 11))
        # 밑동: 땅이 기울어도 뜨지 않게 아래로 내린다
        for w in (fw, bw, ea, eb): w.face('paint', 0, w.L, .04, -7, 0, None, C['base'])
        fw.face('paint', 0, L, .06, -1.2, 0, None, '#a8a297')
        # 옥상
        for w in (fw, bw): w.face('paint', 0, L, 0, H, H + PAR, None, C['cap']); w.back('paint', 0, L, -.22, H, H + PAR, '#c9c6be'); w.top('paint', 0, L, -.22, 0, H + PAR, '#dcd9d1')
        for w, ok in ((ea, first), (eb, last)): ok and (w.back('paint', 0, w.L, -.22, H, H + PAR, '#c9c6be'), w.top('paint', 0, w.L, -.22, 0, H + PAR, '#dcd9d1'))
        fw.top(C['roof'], 0, L, -W, 0, H + .02); xs = [x * L for x in ((.25, .75) if L > 45 else (.5,))] if corr else [(i + 1) * uw for i in range(0, nu - 1, 2)]
        for x in xs: pent(fw, x, -W + .6, -W + 5.2, 4.6 if corr else 3.4, H, 3.4, C['cap'] if K != 'D' else '#d8d3c8', C['roof'])
        for x in np.arange(3, L - 2, 9.5): fw.box('paint', x - .35, x + .35, -W * .42 - .35, -W * .42 + .35, H, H + .8, '#e5e3dd', 'frlkt'); fw.box('paint', x - .45, x + .45, -W * .42 - .45, -W * .42 + .45, H + .8, H + .95, '#9aa0a2', 'frlkt')
        p = fw.P(xs[0] + 1, -W + 3, 0); cyl('paint', p[0], p[2], H + 3.4, H + 8, .05, n=4, col='#9aa0a2', cap=False); [bar('paint', (p[0] - e, H + y, p[2]), (p[0] + e, H + y, p[2]), .05, '#9aa0a2') for e, y in ((.9, 7.6), (.7, 7.0), (.5, 6.4))]
        for pos, wd in t.get('towers', ()):               # 대림: 뒤로 튀어나온 승강기 탑
            x = L * (1 - pos); bw.box('paint', x - wd / 2, x + wd / 2, 0, 3.2, -6, H + 6, '#e4e0d6', 'frl'); bw.box('paint', x - wd / 2, x + wd / 2, -3, 3.2, H + PAR, H + 6, '#e4e0d6', 'k'); bw.top('roofD', x - wd / 2, x + wd / 2, -3, 3.2, H + 6); [bw.box('paint', x + e, x + e, -3, 0, H, H + 6, '#e4e0d6', 'rl') for e in (-wd / 2, wd / 2)]
            [bw.pic('stairw', x - 1.3, x + 1.3, 3.22, j * FH + .6, j * FH + 2.1) for j in range(1, nf + 1)]; bw.box('paint', x - wd / 2 + .1, x - wd / 2 + .8, 3.2, 3.26, -1, H + 6, '#a8503c', 'f'); bw.pic('door', x - 1.3, x + 1.3, 3.24, 0, 2.4); bw.box('paint', x - 2.2, x + 2.2, 3.2, 5.2, 2.5, 2.85, '#f0eee8', 'frltb')
    # 꺾인 자리 메우기
    for g in geoms(t['core'].difference(unary_union([b['poly'].buffer(.01) for b in t['B']])), .02):
        H = min(b['nf'] for b in t['B']) * FH; P = list(g.exterior.coords)[:-1]; area = sum(a[0] * b_[1] - b_[0] * a[1] for a, b_ in zip(P, P[1:] + P[:1])); P = P if area < 0 else P[::-1]
        for a, b_ in zip(P, P[1:] + P[:1]):
            if dist(a, b_) > .05: w = LW(a, b_); w.face('paint', 0, w.L, 0, -7, H + PAR, None, C['wall'])
        V, T_ = earcut(Polygon(P)); [(lambda Q: tri('paint', *Q, ((0, 0),) * 3, '#cfccc4'))([(V[i][0], H + PAR, V[i][1]) for i in ((a, b_, c) if (V[b_][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b_][1] - V[a][1]) * (V[c][0] - V[a][0]) < 0 else (a, c, b_))]) for a, b_, c in T_]
mixc_ = lambda c: '#%02x%02x%02x' % btex.mixc(c, '#000000', .1)
