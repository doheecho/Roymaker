# 아파트 17개 동 — 동마다 GLB 하나. 회백색 벽·짙은 회색 저층부, 발코니 쪽은 초록빛 창과 흰 난간, 계단실은 옥상 위로 솟고 옆벽에는 짙은 회색 사선 면과 동 번호
import skin
CW, F = skin.WD, skin.FH
KW = 2.8
OFFC = {'A': .0, 'B': .0, 'W': .25, 'w': .25, 'G': 0, 'K': .9, 'k': .35, 'C': .0, 'P': .45, 'p': .25, 'd': .25}
WALL = {'P': 'pw', 'p': 'pw', 'd': 'pd'}; SIDE = {'K': 'pm', 'k': 'pl'}
def fit(C, L):
    t = [(c, CW.get(c, .55) if c not in ('P',) else .5) for c in C]; k = L / sum(w for _, w in t); return [(a, w * k) for a, w in t]
def half(l, kind):                                       # 계단실 한쪽의 칸(바깥 → 계단실)
    if kind == 'front': return ['P', 'B', 'A', 'P', 'B', 'P'] if l > 11.4 else ['P', 'A', 'B', 'P'] if l > 7 else ['P', 'A', 'P']
    if kind == 'rear': return ['P', 'W', 'G', 'W', 'w', 'G'] if l > 11.4 else ['P', 'W', 'G', 'W'] if l > 7.4 else ['P', 'W', 'G']
    n = max(1, round(l / 3.5)); return ['P'] + [c for i in range(n) for c in (('B',) if kind == 'nf' else ('C',))]
def col(w, k, a, b, y0, yb, y1, par=1.0):                # 한 칸: 저층부 + 위층 + 옆면 + 파라펫
    o = OFFC[k]; H4 = F * skin.RW; yg = y0 - .8; uv = lambda y: -(y - y0) / H4; sd = SIDE.get(k, 'pw'); ht = y1 + par
    w.face('pd', a, b, o + .02, yg - .6, y0 + .12)
    for lo, hi, base in ((y0, yb, True), (yb, y1, False)):
        if k in WALL: w.face('pd' if base else WALL[k], a, b, o, lo, hi)
        else: m = 'f' + k + ('b' if base else ''); w.face(m, a, b, o, lo, hi, ((0, uv(lo)), (1, uv(lo)), (1, uv(hi)), (0, uv(hi))))
        if o > .05: s_ = 'pd' if base else sd; w.lt(s_, a, 0, o, lo, hi); w.rt(s_, b, 0, o, lo, hi)
    w.face(sd, a, b, o, y1, ht); w.lt(sd, a, 0, o, y1, ht) if o > .05 else 0; w.rt(sd, b, 0, o, y1, ht) if o > .05 else 0
    n = round((y1 - y0) / F); j0 = round((yb - y0) / F)
    for j in range(n):
        y_ = y0 + j * F; c1, c2 = ('#f3f4f5', '#dfe2e5') if j >= j0 else ('#8b9098', '#aeb3b9')
        if k in 'AB' and j: w.box('paint', a, b, o, o + .42, y_ - .17, y_ + .1, c1, 'ftb'); w.box('paint', a, b, o + .36, o + .42, y_ + 1.18, y_ + 1.25, c2, 'ftb'); w.pic('prail', a, b, o + .39, y_ + .1, y_ + 1.2, max(1, round((b - a) / 1.6)))
        elif k == 'C' and j: w.box('pw' if j >= j0 else 'pd', a, b, o, o + .22, y_ - .05, y_ + 1.16, None, 'ftb')
        elif k == 'W': c = (a + b) / 2; w.box('paint', c - .7, c + .7, o, o + .13, y_ + .82, y_ + .9, c2, 'ft')
def gable_end(w, name, y0, yb, y1, flip, rae):           # 옆벽: 밝은 벽 + 짙은 회색 사선 면, 동 번호
    L = w.L; o = .25; h = y1 - y0; t = lambda s: (1 - s) * L if flip else s * L
    w.face('pw', 0, L, o, y0 - .8, y1 + 1.0); w.face('pd', 0, L, o + .05, y0 - 1.4, y0 + .12); w.lt('pw', 0, 0, o, y0 - .8, y1 + 1.0); w.rt('pw', L, 0, o, y0 - .8, y1 + 1.0)
    def poly(m, P, o_):                                  # (벽 비율 s, 높이 비율)
        Q = [w.P(t(s), o_, y0 - .8 + (h + 1.8) * v) for s, v in P]; Q = Q[::-1] if flip else Q; q0 = w.a; tx = skins_sz[m]; uv = [(((p[0] - q0[0]) * w.u[0] + (p[2] - q0[1]) * w.u[1]) / tx[0], -p[1] / tx[1]) for p in Q]
        for i in range(1, len(Q) - 1): tri(m, Q[0], Q[i], Q[i + 1], (uv[0], uv[i], uv[i + 1]))
    if rae: poly('pd', [(.26, 0), (1, 0), (1, .60), (.70, .60)], o + .03); poly('pd', [(.26, 0), (.70, .60), (.26, .46)], o + .03); poly('pd', [(.70, .60), (1, .60), (1, 1), (.70, 1)], o + .03)
    else: poly('pl', [(0, 0), (1, 0), (1, .24), (0, .17)], o + .03); poly('pl', [(.80, .2), (1, .24), (1, 1), (.80, 1)], o + .03)
    c = t(.62); hh = min(2.2, L * .2); w.pic(f'signN{name}{"w" if rae else "d"}', c - hh, c + hh, o + .07, y0 + 2.2, y0 + 2.2 + hh)
    if rae: z = TX['signR'][1][0]; l = min(h * .30, 15.5); w.pic('signR', c - l * z / 2, c + l * z / 2, o + .07, y0 + 5.6, y0 + 5.6 + l); lab(w, 'logo', t(.37), y1 - 4.6, 2.2, o + .09)
    else: w.pic(f'signN{name}d', t(.4) - 1.3, t(.4) + 1.3, o + .07, y1 - 4, y1 - 2.7)
def house(f, a0, a1, b0, b1, y, h, sl, roof='rroof'):   # 옥상 계단실: 회백색 벽 + 붉은 박공지붕(용마루는 깊이 방향)
    box3('pl', f, a0, a1, b0, b1, y, y + h, None, 'nsew'); m = (a0 + a1) / 2; e = .3
    for p, q in ((a0 - e, m), (m, a1 + e)):
        yl = y + h - .1; A, B, C_, D_ = (f(p, b1 + e, yl if p < m else yl + sl), f(q, b1 + e, yl + sl if p < m else yl), f(q, b0 - e, yl + sl if p < m else yl), f(p, b0 - e, yl if p < m else yl + sl)); quad(roof, A, B, C_, D_)
    for b_, s in ((b1, 1), (b0, -1)): P = [f(a0, b_, y + h), f(a1, b_, y + h), f(m, b_, y + h + sl * .97)]; tri('pl', *(P if s > 0 else [P[1], P[0], P[2]]), ((0, 0), (1, 0), (.5, -.4)))
def entrance(w, c, g, k_off):                            # 공동 현관: 흰 박공 처마, 유리문
    o = k_off; O = o + 2.2
    w.pic('door', c - 1.15, c + 1.15, o + .05, g + .05, g + 2.5, 1)
    for s in (-1, 1): w.box('pl', c + s * 1.65 - .22, c + s * 1.65 + .22, o, O - .1, g - .6, g + 2.75, None, 'frlk')
    A = [w.P(c - 2.2, O + .15, g + 2.7), w.P(c + 2.2, O + .15, g + 2.7), w.P(c + 2.2, o, g + 2.7), w.P(c - 2.2, o, g + 2.7)]; R0_, R1_ = w.P(c, O + .15, g + 3.55), w.P(c, o, g + 3.55)
    quad('paint', *A[::-1], None, '#d9dbdd'); tri('paint', A[0], A[1], R0_, ((0, 0),) * 3, '#f1f2f3'); quad('paint', A[0], R0_, R1_, A[3], None, '#8e949b'); quad('paint', R0_, A[1], A[2], R1_, None, '#9aa0a7'); quad('paint', A[3], R1_, R0_, A[0], None, '#8e949b'); quad('paint', R1_, A[2], A[1], R0_, None, '#8e949b')
def walls_of(r):                                         # 덩어리 → 네 벽 [시작변, 끝쪽, 깊이끝변, 시작쪽] (모델 좌표, 바깥을 본다)
    q = [D(*p) for p in blds.rect(r)]; return [Wall(q[i + 1 if i < 3 else 0], q[i]) for i in range(4)]
skins_sz = {k: v[1] for k, v in TX.items()}
def tower_(name):
    kind, n, L_ = blds.B[name]; y0 = Y(BASE[name]); y1 = y0 + n * F; yb = y0 + 4 * F; rects = [Polygon(D_(*blds.rect(r))) for r in L_]; side = FRONT.get(name, 1); doors = [d for d in DOOR if d[0] == name]
    W4 = [walls_of(r) for r in L_]; n_ = lambda p: (p[0] * S + OX, p[2] * S + OZ)
    def hid(i, w, s, o=.9): p = Point(n_(w.P(s, o, 0))); return any(g.buffer(.15).contains(p) for j, g in enumerate(rects) if j != i) or (core_ is not None and core_.buffer(.1).contains(p))
    core_ = None; gab = []
    if kind == 'P':                                      # 타워 가운데 덩어리
        q0, q1, q2 = rects; _, _, p, nv = doors[0]; c = np.array(D(*p)); nv = np.array(nv); u = np.array((-nv[1], nv[0])); d1 = [min(abs((np.array(v) - c) @ u) for v in q.exterior.coords) for q in (q1, q2)]; dep = q0.distance(Point(c)) + 1.2; sg = [np.sign((np.array(q.centroid.coords[0]) - c) @ u) for q in (q1, q2)]; a, b = sorted((d1[0] * sg[0], d1[1] * sg[1])); a -= .8; b += .8; core_ = Polygon([c + u * a, c + u * b, c + u * b - nv * dep, c + u * a - nv * dep])
    for i, (r, W_) in enumerate(zip(L_, W4)):
        lenm, depm = W_[0].L, W_[1].L; bal = 1 if r[4] < 60 else -1      # 발코니 쪽: 남서향 판상은 깊이 끝, 세워진 동은 동쪽(시작변)
        for j, w in enumerate(W_):
            long_ = j in (0, 2)
            if kind == 'P':
                if i == 0:
                    outer_ = not hid(0, w, w.L * .5) if long_ else None
                    if long_ and outer_: cs = fit(['P', 'B', 'A', 'P', 'W', 'P', 'A', 'B', 'P'], w.L)
                    elif long_: cs = fit(['W'] * max(2, round(w.L / 2.9)), w.L)
                    else: gab.append((w, j == 3)); continue
                else:
                    mid = hid(i, w, w.L * .5, 1.5); cs = fit(['P', 'A', 'P'] if w.L > 5.4 and not mid and j == (0 if i == 1 and False else 2 if (rects[i].centroid.distance(rects[0].centroid) and not hid(i, W_[2], W_[2].L / 2, 1.5)) else 0) else ['W', 'G'] if w.L > 5 else ['p', 'W'], w.L)
            elif long_:
                s_ = 1 if j == 2 else -1; isb = s_ == bal; dr = [d for d in doors if d[1] == i]; t = CORE_T.get(name, (.5, .5))[min(i, 1)]; t = t if j == 0 else t      # Wall은 오른→왼으로 놓여 있다
                pc = (1 - t) * w.L if w is W_[0] else t * w.L; pc = {0: (1 - t) * w.L, 2: t * w.L}[j]; kw = KW; A_, B_ = pc - kw / 2, w.L - pc - kw / 2; isd = bool(dr) and s_ == side; kd = ('nf' if isb else 'nr') if kind == 'N' else ('front' if isb else 'rear')
                if name == '115' and i == 2: cs = fit(['P', 'W', 'W', 'P'], w.L)
                else: cs = fit(half(A_, kd), A_) + [('K' if isd else 'k', kw)] + fit(half(B_, kd), B_)[::-1]
            else:
                if hid(i, w, w.L * .5, .6) or name == '115' and i == 2: cs = fit(['p', 'w', 'p'], w.L) if name != '115' else [('p', w.L)]
                elif hid(i, w, w.L * .25, .6) or hid(i, w, w.L * .75, .6): cs = [('p', w.L)]
                else: gab.append((w, j == 3)); continue
            s = 0
            for k, d in cs:
                if not (hid(i, w, s + d * .25) and hid(i, w, s + d * .75)): col(w, k, s, s + d, y0, yb, y1)
                if k == 'K':                             # 솟은 계단탑 + 현관
                    a, b = s, s + d; ht = y1 + 5.2; w.box('pm', a, b, -3.2, .9, y1, ht, None, 'frlk'); m = (a + b) / 2; P = [w.P(a - .2, 1.1, ht), w.P(b + .2, 1.1, ht), w.P(m, 1.1, ht + 1.2), w.P(a - .2, -3.4, ht), w.P(b + .2, -3.4, ht), w.P(m, -3.4, ht + 1.2)]; tri('pm', P[0], P[1], P[2], ((0, 0), (1, 0), (.5, -.3))); tri('pm', P[4], P[3], P[5], ((0, 0), (1, 0), (.5, -.3))); quad('rroof', P[0], P[2], P[5], P[3]); quad('rroof', P[2], P[1], P[4], P[5]); w.box('paint', m - .55, m + .55, .9, .93, ht - 1.9, ht - .9, '#59616a', 'f'); entrance(w, m, y0, .9)
                s += d
    for gi, (w, flip) in enumerate(gab): gable_end(w, name, y0, yb, y1, flip, gi == (0 if name not in ('101', '113') else len(gab) - 1))
    if core_ is not None:
        ring_ = [Wall(a, b) for a, b in zip(list(core_.exterior.coords), list(core_.exterior.coords)[1:])]; cc = core_.centroid
        for w in ring_:
            m = w.P(w.L / 2, .2, 0)
            if Point(n_(m)).within(core_): w = Wall((w.P(w.L, 0, 0)[0] * S + OX, w.P(w.L, 0, 0)[2] * S + OZ), (w.P(0, 0, 0)[0] * S + OX, w.P(0, 0, 0)[2] * S + OZ))
            top_ = y1 + 4.6
            if w.n @ nv > .7:
                k0 = max(0, w.L / 2 - KW / 2); [col(w, 'd' if 0 else 'p', a, b, y0, yb, y1, 4.6) for a, b in ((0, k0), (w.L - k0, w.L)) if b - a > .1]; col(w, 'K', k0, w.L - k0, y0, yb, y1, 4.6); entrance(w, w.L / 2, y0, .9)
            else: w.face('pl', 0, w.L, 0, y1 - 2, top_)
        flat_('rroof', core_.buffer(.3), top_)
    # 옥상: 붉은 방수 바닥, 흰 난간벽, 계단실 지붕, 환기통
    for i, (r, g, W_) in enumerate(zip(L_, rects, W4)):
        flat_('rroof', g, y1 + .02 + i * .01)
        for w in W_:
            for s0 in np.linspace(0, w.L, max(2, round(w.L / 3)))[:-1]:
                s1 = s0 + w.L / (max(2, round(w.L / 3)) - 1)
                if not hid(i, w, (s0 + s1) / 2, .4): w.back('pw', s0, s1, -.2, y1, y1 + 1.0); w.top('paint', s0, s1, -.22, .03, y1 + 1.0, '#f1f2f3')
        q = [np.array(D(*p)) for p in blds.rect(r)]; u = (q[1] - q[0]); lu = np.hypot(*u); f = Fr(*((q[0] + q[2]) / 2), -atan2(u[1], u[0])); hl, hd = lu / S / 2, dist(q[1], q[2]) / S / 2; rr = random.Random(name + str(i))
        if kind != 'P' and not (name == '115' and i == 2):
            t = CORE_T.get(name, (.5, .5))[min(i, 1)]; a = (t - .5) * 2 * hl; house(f, a - 2.9, a + 2.9, -hd + .9, hd - .9, y1, 2.5, 1.1)
            if kind == 'N':
                for s in (-1, 1):
                    c = a + s * (2.9 + (hl - abs(a)) * .5 - .6); wd = min(3.2, (hl - 2.9) * .42)
                    for b0 in (-hd * .55, .2): A, B, C_, E_ = f(c - wd, b0 + hd * .55, y1 + .5), f(c + wd, b0 + hd * .55, y1 + .5), f(c + wd, b0, y1 + 1.5), f(c - wd, b0, y1 + 1.5); quad('solar', A, B, C_, E_); quad('paint', E_, C_, B, A, None, '#8d9296')
        for s in (-1, 1): p = f(s * hl * .72, rr.uniform(-.3, .3) * hd, 0); cyl('paint', p[0], p[2], y1, y1 + 1.3, .32, n=7, col='#e9ebec'); cyl('paint', p[0], p[2], y1 + 1.3, y1 + 1.6, .55, .2, 7, '#d3d6d9')
TORG = {k: tuple(round(v, 1) for v in (g.centroid.x, g.centroid.y)) for k, g in FP.items()}
def apts(only=None):
    for n in only or blds.B:
        PART[0] = f'{n}동'; tower_(n); ox, oz = TORG[n]; y0 = Y(BASE[n])
        for s_ in G.values(): s_[0][:] = [(p[0] + (OX - ox) / S, p[1] - y0, p[2] + (OZ - oz) / S) for p in s_[0]]
        save(os.path.join(OUTD, f't{n}.glb'), f'SindangSamsung{n}'); G.clear()
