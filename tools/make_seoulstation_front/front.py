# 사진(2026-09 로드뷰, 굽은 상가는 2025-03)대로 만든 것: 세브란스빌딩, 환승센터 승강장, 세종대로 서쪽 건물들 — build.py에서 exec
def unit(a, b): d = np.array(b, float) - a; return d / np.hypot(*d)
def rails(pts, hs=(.35, .7, 1.05), step=2.6, col='#55585a', pcol='#3f4244', r=.06, h=1.1, band_=None, gaps=(), dy=0):      # 가로봉 울타리. pts raw
    L = LineString(pts); n = max(1, round(L.length / S / step)); Q = [np.array(L.interpolate(L.length * i / n).coords[0]) for i in range(n + 1)]; H = [YG(*q) + dy for q in Q]
    for i, (q, y) in enumerate(zip(Q, H)):
        c = V3(q, 0); bar('paint', (c[0], y - .1, c[2]), (c[0], y + h, c[2]), r * 1.8, pcol)
        if band_: bar('paint', (c[0], y + h * .55, c[2]), (c[0], y + h * .68, c[2]), r * 2.3, band_); bar('paint', (c[0], y + h * .85, c[2]), (c[0], y + h * .95, c[2]), r * 2.3, band_)
        if i < n and not any(a < i / n < b for a, b in gaps): [bar('paint', V3(q, y + e), V3(Q[i + 1], H[i + 1] + e), r, col) for e in hs]
def gate_open(q, ang, n, col='#c9c8c2', L=10):            # 지붕 없는 지하철 출입구: 돌담 세 면 + 계단 + 남색 안내판
    p = D(*q); f = Fr(p[0], p[1], ang); y = YG(*p); box3('paint', f, -L / 2, L / 2, -1.75, 1.75, y - .5, y + .02, '#4a4c4e', 't'); [box3('conc', f, L / 2 - 1.2 - i * .9, L / 2 - .3 - i * .9, -1.7, 1.7, y + .03, y + .05 - 0, None, 't') for i in range(3)]
    box3('paint', f, -L / 2 - .3, -L / 2, -2.1, 2.1, y - .5, y + 1.15, col, 'nsewt'); [box3('paint', f, -L / 2, L / 2, s * 1.95 - .17, s * 1.95 + .17, y - .5, y + 1.15, col, 'nsewt') for s in (1, -1)]; [box3('paint', f, L / 2 - 1.5, L / 2 - .2, s * 2.13 - .02, s * 2.13 + .02, y + .15, y + 1.05, '#27406e', 'nsewt') for s in (1, -1)]
    for s in (1, -1): a, b = (f(L / 2 - 1.3, 2.17, 0), f(L / 2 - .4, 2.17, 0)) if s > 0 else (f(L / 2 - .4, -2.17, 0), f(L / 2 - 1.3, -2.17, 0)); sign(f'x{n}', (a[0], a[2]), (b[0], b[2]), y + .15, y + 1.05, 0)
    c = f(L / 2 + .5, 1.9, 0); box3('paint', f, L / 2 + .3, L / 2 + .6, 1.6, 2.1, y, y + 3.2, '#4c5258'); a, b = f(L / 2 + .2, 2.13, 0), f(L / 2 + .7, 2.13, 0); sign(f'x{n}', (a[0], a[2]), (b[0], b[2]), y + 2.6, y + 3.1, 0)
def facade(P, y, h, tex, skirt=3, roof='#b4b7b9', cap='#d5d6d4', par=.8, lob=0, lobt='f_lob', mech=True):
    top = y + h
    for w in walls(P):
        t = tex(w) if callable(tex) else tex
        if lob: w.face(lobt, 0, w.L, 0, y - skirt, y + lob)
        w.face(t, 0, w.L, 0, y + (lob or -skirt), top); w.box('paint', 0, w.L, -.25, .08, top, top + par, cap, 'ftk')
    poly('paint', P, top + .02, True, roof); mech and mech_(P, top, .3, 2.6); return top
def front(k, dx=.75, dy=.65): return long_(k, dx, dy)     # 세종대로(남동쪽)를 보는 벽
def draw_severance():
    y = Y(BY['sev']); loc = lambda u, v: D(*svp(u, v)); pol = lambda g: Polygon([loc(*p) for p in g.exterior.coords[:-1]])
    M = pol(box(-40, -21, 40, 23).buffer(9, quad_segs=4)); Wg = pol(box(-57, -20, 57, 21)); H = 100
    for w in walls(Wg): w.face('f_lob', 0, w.L, 0, y - 4, y + 9); w.face('f_svw', 0, w.L, 0, y + 9, y + 92); w.box('paint', 0, w.L, -.3, .05, y + 92, y + 94.5, '#eef1f3', 'ftk')
    poly('paint', Wg, y + 92, True, '#b9bcbe')
    for w in walls(M): w.face('f_lob', 0, w.L, 0, y - 4, y + 9); w.face('f_svb', 0, w.L, 0, y + 9, y + H - 3.4); w.face('paint', 0, w.L, .06, y + H - 3.4, y + H, None, '#eef1f3'); w.box('paint', 0, w.L, -.3, .06, y + H, y + H + .5, '#e6eaec', 'ftk')
    poly('paint', M, y + H, True, '#b4b7b9'); mech_(M, y + H)
    w = long_(M, -LV[0], -LV[1]); mid(w, 'sevy', y + H - 3, 2.6, .16); w2 = long_(M, LV[0], LV[1]); mid(w2, 'sevy', y + H - 3, 2.6, .16)
    F = Wall(loc(-34, -30), loc(34, -30)); F = F if F.n @ np.array((-LV[0], -LV[1])) > 0 else Wall(loc(34, -30), loc(-34, -30)); n = 7
    F.box('paint', 0, F.L, 0, 4.6, y + 5.6, y + 8.4, '#e9ecec', 'frltb'); F.box('paint', .3, F.L - .3, 0, 4.2, y + 8.4, y + 12, '#dfe4e6', 'frlt'); F.face('f_lob', .8, F.L - .8, 4.25, y + 8.9, y + 11.6)
    for i in range(n + 1): s = .9 + (F.L - 1.8) * i / n; c = F.P(s, 4, 0); cyl('paint', c[0], c[2], y - 1, y + 5.6, .55, n=12, col='#e6e8e6', cap=False)
    F.face('f_lob', .4, F.L - .4, .3, y - .3, y + 5.6); F.box('paint', F.L * .36, F.L * .64, .3, 1.6, y - .2, y + 4, '#9fb0b4', 'frlt'); F.sg('atm', 1.5, 11, 4.7, y + 6.3, y + 7.6)
    for i, (u, v) in enumerate([(a, b) for b in (-41, -49) for a in (-34, -20, -6, 8, 22, 36)]):      # 둥근 화분·돌 의자
        p = loc(u + (3 if b_odd(i) else 0), v); c = V3(p, 0); yy = YG(*p)
        if i % 3: cyl('paint', c[0], c[2], yy - .2, yy + .7, 1.5, 1.5, 12, '#b9a79c'); i % 3 == 1 and blob(c[0], yy + 1, c[2], 1.2, .6, 1.2, '#6d9a43')
        else: cyl('conc', c[0], c[2], yy - .2, yy + .55, 1, 1, 10)
b_odd = lambda i: (i // 6) % 2 == 1
# ── 환승센터 승강장: 짙은 회색 평지붕 + 뒤 유리벽 ──
DK = '#4a4b4c'
def shelter(L, s0, s1, num, hw=1.25, side=1):
    p = L.interpolate((s0 + s1) / 2 * S); a_, b_ = L.interpolate(s0 * S), L.interpolate(s1 * S); f = Fr(p.x, p.y, atan2(-(b_.y - a_.y), b_.x - a_.x)); y = YG(p.x, p.y); h = (s1 - s0) / 2; H = 2.75; g = -side * (hw - .25)
    box3('paint', f, -h, h, -hw, hw, y + H, y + H + .5, DK, 'nsewtb'); n = max(2, round(h * 2 / 3.5))
    for i in range(n + 1): x = -h + .35 + (2 * h - .7) * i / n; box3('paint', f, x - .07, x + .07, g - .07, g + .07, y - .1, y + H, '#3e4042', 'nsew')
    box3('paint', f, h - .45, h - .3, -g - .1, -g + .1, y - .1, y + H, '#3e4042', 'nsew'); e = 2 * h / 7
    for s in (1, -1): A_, B_ = (f(-h + .4, g, y + .2), f(h - .4, g, y + .2)) if s > 0 else (f(h - .4, g, y + .2), f(-h + .4, g, y + .2)); quad('shg', A_, B_, (B_[0], y + H, B_[2]), (A_[0], y + H, A_[2]), ((0, 1), (e, 1), (e, 0), (0, 0)))
    box3('paint', f, -h, -h + 1.5, -hw + .1, hw - .1, y, y + H, '#434546', 'nsew')      # 끝 광고판(GO BUS 자리)
    for s in (1, -1):
        q = lambda a, b, k, y0, y1: (lambda A_, B_: sign(k, (A_[0], A_[2]), (B_[0], B_[2]), y + y0, y + y1, 0))(*((f(a, s * (hw + .02), 0), f(b, s * (hw + .02), 0)) if s > 0 else (f(b, s * (hw + .02), 0), f(a, s * (hw + .02), 0)))); t = min(h, 5.2); q(-t + .1 if h < 5.6 else 0, t - .1 if h < 5.6 else h - .3, 'shh', H + .02, H + .48)
        A_, B_ = (f(-h + .1, s * (hw - .07), 0), f(-h + 1.4, s * (hw - .07), 0)); A_, B_ = (A_, B_) if s > 0 else (B_, A_); sign('gob', (A_[0], A_[2]), (B_[0], B_[2]), y + 2.25, y + 2.65, 0); sign('ad1', (A_[0], A_[2]), (B_[0], B_[2]), y + .35, y + 2.2, 0)
    for x in np.arange(-h + 3.4, h - 1.5, 4.4): box3('wood', f, x - 1.1, x + 1.1, g + side * .25, g + side * .65, y + .4, y + .47, None, 'nsewt'); [box3('paint', f, x + b - .05, x + b + .05, g + side * .3, g + side * .6, y, y + .4, '#3e4042', 'nsew') for b in (-.9, .9)]
def pylon(L, d, num):
    p = L.interpolate(d * S); q = L.interpolate(d * S + 1); f = Fr(p.x, p.y, atan2(-(q.y - p.y), q.x - p.x)); y = YG(p.x, p.y); box3('paint', f, -.3, .3, -.42, .42, y - .1, y + 4.3, DK)
    for s in (1, -1): a, b = (f(.32, .42, 0), f(.32, -.42, 0)) if s > 0 else (f(-.32, -.42, 0), f(-.32, .42, 0)); sign(f'n{num}', (a[0], a[2]), (b[0], b[2]), y + .04, y + 4.28, 0)
def ribbon(L, off, w, col, dy, s0=0, s1=None):            # 바닥 띠(점자블록)
    s1 = L.length if s1 is None else s1; n = max(1, round((s1 - s0) / 9)); P = []
    for i in range(n + 1): d = s0 + (s1 - s0) * i / n; p = np.array(L.interpolate(d).coords[0]); u = unit(L.interpolate(max(0, d - 1)).coords[0], L.interpolate(min(L.length, d + 1)).coords[0]); m = np.array((-u[1], u[0])); P.append((p + m * (off - w / 2) * S, p + m * (off + w / 2) * S))
    for a, b in zip(P, P[1:]): q = [V3(v, Y(float(ISLH(*v)[0])) + dy) for v in (a[0], b[0], b[1], a[1])]; c = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); quad('paint', *(q if c[1] > 0 else q[::-1]), None, col)
def draw_platforms(lines):
    sp = dict(P1=[(4, 13), (16, 31), (35, 50)], P2=[(5, 22), (27, 44), (56, 73), (80, 95)], P3=[(5, 20), (30, 46), (70, 86)], P4=[(5, 20), (27, 44), (54, 66), (91, 106)], P5=[(5, 20), (25, 34), (62, 79), (84, 94)]); side = dict(P1=1, P2=1, P3=-1, P4=1, P5=-1)
    for i, (k, v) in enumerate(lines.items()):
        L = LineString(D_(*v)); T = L.length / S; hw = dict(P1=1.35, P2=1.3, P3=1.1, P4=1.3, P5=1.35)[k]; W_ = dict(P1=2.8, P2=2.7, P3=2.15, P4=2.55, P5=2.7)[k]
        [shelter(L, a, b, i + 1, hw, side[k]) for a, b in sp[k] if b < T - 1]; pylon(L, 1.2, i + 1); pylon(L, T - 1.2, i + 1); [ribbon(L, s * (W_ - .55), .34, '#dd9a52', .012, 3 * S, L.length - 3 * S) for s in (1, -1)]
        q = [L.interpolate(d * S) for d in np.arange(3, T - 3, 1.)]; s_ = -side[k]; E = []      # 승강장 뒤쪽 난간
        for d in np.arange(3, T - 3, 4.): p = np.array(L.interpolate(d * S).coords[0]); u = unit(L.interpolate(d * S - 1).coords[0], L.interpolate(d * S + 1).coords[0]); E.append(p + np.array((-u[1], u[0])) * -s_ * -1 * (W_ - .15) * S)
        len(E) > 2 and rails(E, col='#4c4e50', dy=.1, gaps=((.45, .5),))
    R_ = [tuple(p) for p in WEED.buffer(-1).exterior.coords]; rails(R_, col='#4c4e50'); p = D(558, 196); f = Fr(*p, .1); yy = YG(*p); box3('paint', f, -.8, .8, -.7, .7, yy, yy + 1.9, '#9aa3ad'); box3('paint', f, -.95, .95, -.85, .85, yy + 1.9, yy + 2.1, '#aab2ba')
# ── 세종대로 서쪽 ──
def arcs(ws, pitch):                                       # 이어진 벽들을 일정 간격으로 나눈 칸: [(벽, 시작, 길이) ...]
    ws = sorted(ws, key=lambda w: w.P(0, 0, 0)[0]); T = sum(w.L for w in ws); n = max(1, round(T / pitch)); O_ = []; cum = np.cumsum([0] + [w.L for w in ws])
    for i in range(n): a, b = T * i / n, T * (i + 1) / n; O_.append(([(w, max(a, c) - c, min(b, c + w.L) - c) for w, c in zip(ws, cum) if min(b, c + w.L) - max(a, c) > .05], a, b - a))
    return O_
def cwin(ws, a, L_, y0, h, m=.17):
    d = 0
    for w, s0, s1 in ws:
        u0, u1 = max(s0, s0 + L_ * m - d), min(s1, s0 + L_ * (1 - m) - d); d += s1 - s0
        if u1 - u0 < .05: continue
        _gl(w, u0, u1, y0, y0 + h, .03, '#3f7cc0', 1.25); [w.box('paint', u0, u1, .02, .12, v, v + .07, '#d5dade', 'ftb') for v in (y0 - .03, y0 + h * .3, y0 + h - .03)]; [w.box('paint', v - .03, v + .03, .02, .12, y0, y0 + h, '#d5dade', 'frl') for v in (u0, u1)]
def cshop(ws, a, L_, y, a0, i):
    w, s0, s1 = max(ws, key=lambda q: q[2] - q[1]); [v.pic('shop%d' % ((i * 2 + 1) % 5), u0 + .05, u1 - .05, .06, y - .3, y + a0 - 1.15) for v, u0, u1 in ws if u1 - u0 > .8]; [v.box('paint', u0, u1, 0, .3, y + a0 - 1.15, y + a0 + .1, ['#2e2622', '#4a4a4c', '#2f9ad8', '#4fc0bc', '#f0c81e', '#3a3c40'][i % 6], 'frltb') for v, u0, u1 in ws]
def draw_sejong_west():
    # 굽은 상가(2025년 3월 모습. 지금은 공사 가림천)
    P = B['cur']; y = Y(BY['cur']); ws = walls(P); a0 = 4.0; fr = [w for w in ws if w.n[1] > .1 or (w.n[0] > .55 and w.n[1] > -.2)]; BIG = fr
    for w in ws:
        w.face('f_blk', 0, w.L, 0, y - 2.5, y + a0 - 1.1); w.face('f_lob', 0, w.L, 0, y + a0 - 1.1, y + a0 + 2.5); w.face('paint', 0, w.L, 0, y + a0 + 2.5, y + a0 + 3.5, None, '#3a3c40'); w.box('paint', 0, w.L, 0, .22, y + a0 + 3.4, y + a0 + 3.55, '#c9c8c4', 'ftb')
        _face0(w, 'rv_pan', 0, w.L, 0, y + a0 + 3.5, y + a0 + 10.5, None, '#b4b2ae'); _face0(w, 'rv_stone', 0, w.L, .1, y + a0 + 10.5, y + a0 + 16, None, '#e9eae9'); w.box('paint', 0, w.L, -.3, .15, y + a0 + 16, y + a0 + 16.5, '#d0d1cf', 'ftbk')
    for (wa, sa, L_) in arcs(fr, 5.6):                    # 굽은 벽을 따라 넓은 창
        for f in (0, 1): cwin(wa, sa, L_, y + a0 + 4.35 + f * 3.5, 1.95)
    for i, (wa, sa, L_) in enumerate(arcs(fr, 4.4)): cshop(wa, sa, L_, y, a0, i)
    poly('paint', P, y + a0 + 16, True, '#a9aaa6'); [cyl('paint', X(p[0]), Z(p[1]), y + a0 + 16, y + a0 + 20, .09, n=5, col='#c9ccce') for p in D_((520, -106), (524, -104), (530, -105), (542, -104))]
    def chord(a, b_):                                      # 굽은 벽 위의 두 자리(0~1)를 잇는 반듯한 간판 자리
        W_ = sorted(fr, key=lambda w: w.P(0, 0, 0)[0]); T = sum(w.L for w in W_); O_ = []
        for t in (a, b_):
            d = t * T
            for w in W_:
                if d <= w.L + 1e-6: break
                d -= w.L
            q = w.P(min(d, w.L), 0, 0); O_.append((q[0] * S + OX, q[2] * S + OZ))
        C_ = Wall(*O_); C_.sag = max(float((np.array(w.P(s, 0, 0))[[0, 2]] - C_.a) @ C_.n) for w in W_ for s in np.linspace(0, w.L, 5) if 0 <= (np.array(w.P(s, 0, 0))[[0, 2]] - C_.a) @ C_.u <= C_.L); return C_
    for k, a, b_, yy, h in (('smy', .01, .3, 2.95, 1.1), ('ysg', .31, .41, 2.95, 1.1), ('hjb', .42, .57, 2.8, 1.3), ('hjt2', .58, .78, 2.95, 1.1), ('dgj', .8, .97, 2.95, 1.1), ('msj', .12, .4, 6.55, .95), ('kkr', .44, .82, 6.55, .95)): w = chord(a, b_); o = .42 + w.sag; w.box('paint', 0, w.L, -.4, o, y + yy - .05, y + yy + h + .05, '#35363a', 'frltb'); w.sg(k, .05, w.L - .05, o + .02, y + yy, y + yy + h)
    for k, t, n, keys, up in (('r1', 'f_wh4', 4, ('nrb', 'a28'), ()), ('r2', 'f_wh4', 4, ('sds', 'cgn'), ()), ('r3', 'f_wh5', 4, ('hol', 'mzz'), ())):
        y = Y(BY[k]); facade(B[k], y, 4 + 3.45 * (n - 1) + (1.4 if k == 'r1' else 0), t, lob=4, lobt='f_blk', cap='#c9c8c2', par=.6); w = front(k); fronts(w, y, list(keys), h=2.7, sh=1.15, bay=w.L / 2 - .1)
    y = Y(BY['se7']); facade(B['se7'], y, 24.5, 'f_se7', lob=4.4, lobt='f_blk', cap='#b5ab9e'); w = front('se7'); fronts(w, y, ['svn'], h=2.9, sh=1.3, bay=w.L * .7, s1=w.L * .74, col='#3a3c40'); w.pic('shop2', w.L * .77, w.L - .3, .07, y, y + 3); w.sg('ent', w.L * .1, w.L * .9, .12, y + 11.1, y + 12.3); w.sg('psy', w.L * .16, w.L * .95, .1, y + 18.2, y + 19.2); w.sg('snl', w.L * .3, w.L * .95, .1, y + 14.8, y + 15.7); [blade(w, .5, y + 6 + i * 4, 'v4', 2.8, .8) for i in range(3)]
    y = Y(BY['ora']); facade(B['ora'], y, 21.5, 'f_ora', lob=4, lobt='f_blk', cap='#8a4a28', mech=False); w = front('ora'); fronts(w, y, ['phm'], h=2.8, sh=1.0, bay=9, col='#4fb8b8'); w.sg('yak', .5, w.L - .5, .15, y + 4.1, y + 6.3)
    y = Y(BY['grn']); facade(B['grn'], y, 23.5, 'f_grn', lob=4, lobt='f_lob', cap='#6a7a78'); w = front('grn'); fronts(w, y, ['hnb', 'slm', 'adi', 'bna'], h=2.8, sh=1.1, bay=w.L / 4 - .05); w.sg('chi', w.L * .6, w.L * .74, .1, y + 9.6, y + 11.4); w.sg('gwa', w.L * .82, w.L * .96, .1, y + 9.6, y + 11.4); w.sg('slh', w.L * .6, w.L * .95, .12, y + 7.4, y + 8.9); w.sg('pbg', w.L * .5, w.L * .95, .1, y + 17, y + 18.2); blade(w, .4, y + 6, 'v4', 3.4, .9)
    # 신한라이프: 짙은 유리 + 금빛 가로띠, 남서쪽은 베이지 돌벽, 1층은 높은 필로티
    P = B['shn']; y = Y(BY['shn']); H = 88; top = y + H
    for w in walls(P):
        sw = w.n[0] < -.3 and w.n[1] > 0; w.face('f_lob', 0, w.L, -1.5 if not sw else 0, y - 3, y + 9); w.face('f_bge' if sw else 'f_shn', 0, w.L, 0, y + 9, top); w.box('paint', 0, w.L, -.3, 1.2 if not sw else .1, top, top + .9, '#8a7f62', 'ftbk')
        if not sw: w.box('paint', 0, w.L, -1.5, 1.2, y + 8.6, y + 9.4, '#8f8258', 'ftb'); [w.box('paint', s - .8, s + .8, -1.6, .1, y - 2, y + 8.6, '#8f8258', 'frlk') for s in np.linspace(.9, w.L - .9, max(2, round(w.L / 10)))]
    poly('paint', P, top, True, '#a5a7a8'); mech_(P, top); w = front('shn'); mid(w, 'shl', top - 2.6, 2.4, .3); w.sg('ibk', 1.5, 9, -1.4, y + 4.6, y + 5.8); w = long_('shn', .6, -.7); mid(w, 'shl', top - 2.6, 2.4, .5); w = long_('shn', -.6, .7); mid(w, 'shl', top - 2.6, 2.4, .7)
    # 흰 띠 고층: 둥근 돌 계단탑 + 흰 유리띠
    P = B['bnd']; y = Y(BY['bnd']); top = facade(P, y, 50, 'f_bnd', lob=4.6, lobt='stn', cap='#e6ecea', par=1.2); c = V3(D(723, -333), 0); cyl('f_rst', c[0], c[2], y - 3, top + 4, 4.4, n=20); disc(D(723, -333), top + 4.01, 4.4, '#a5a19c'); w = front('bnd'); fronts(w, y, ['yuy', 'mam', 'slc', 'bil'], h=3, sh=1.9, bay=w.L / 4 - .05, col='#e4e6e8')
    for k, a, b, f_ in (('esh', .05, .62, 7.7), ('gst', .64, .98, 6.2), ('gdm', .25, .8, 11.6), ('pst', .25, .92, 15.5), ('mtg', .3, .9, 19.4)): w.sg(k, w.L * a, w.L * b, .12, y + f_, y + f_ + 1.3)
    y = Y(BY['hub']); facade(B['hub'], y, 30, 'f_hub', lob=4, lobt='f_blk', cap='#9a9284'); w = long_('hub', .3, 1); fronts(w, y, ['vnt', 'a25'], h=2.7, sh=1.1, awn=['#5a3a98'], bay=w.L / 2 - .1); blade(w, w.L - .6, y + 7, 'hbv', 6.5, 1.2); w = long_('hub', 1, .1); fronts(w, y, ['vnt'], h=2.7, sh=1.1, awn=['#5a3a98'], bay=9)
    def board(k, sgn, dirs, hh, ww, dp=2.2):              # 옥상 광고판
        c = B[k].centroid; top = Y(BY[k]) + hh
        for (dx, dz), q in zip(dirs, sgn): d = np.array((dx, dz)) / hypot(dx, dz); u = np.array((-d[1], d[0])) * -1; u = np.array((d[1], -d[0])); P0 = np.array((c.x, c.y)) + d * dp * S; w = Wall(P0 - u * ww / 2 * S, P0 + u * ww / 2 * S); w = w if w.n @ d > 0 else Wall(P0 + u * ww / 2 * S, P0 - u * ww / 2 * S); v = btex.b.SIGNS[q]; h = ww * v[1] / v[0]; w.box('paint', 0, w.L, -.5, 0, top, top + h + 1.6, '#dfe2e4', 'frltbk'); w.sg(q, .1, w.L - .1, .04, top + 1.2, top + h + 1.2)
    y = Y(BY['sjm']); facade(B['sjm'], y, 46, 'f_bnd', lob=4.6, cap='#dfe4e6'); board('sjm', ('sjw', 'sjb'), ((.6, .8), (.6, -.8)), 46, 15, 5)
    y = Y(BY['mrz']); top = facade(B['mrz'], y, 84, 'f_mrz', lob=6, cap='#6a7f90', par=1.6); mid(long_('mrz', .3, 1), 'mzs', top - 2.6, 2.4, .2); mid(long_('mrz', 1, 0), 'mzs', top - 2.6, 2.4, .8); w = long_('mrz', .3, 1); w.box('stn', w.L * .42, w.L * .62, 0, 1.2, y, top + 4, None, 'frlt')
    y = Y(BY['hjt']); top = facade(B['hjt'], y, 34, 'f_whb', lob=4, cap='#dfe1e2'); mid(long_('hjt', .2, 1), 'hjl', top - .2, 2.2, .5); mid(long_('hjt', 1, 0), 'hjl', top - .2, 2.2, .5); board('hjt', ('hja', 'hja'), ((.8, .6), (-.8, .6)), 36, 9, 3)
    k = min((q for q in B if q not in NAMED), key=lambda q: B[q].distance(Point(D(572, -245)))); hh = 24; c = B[k].centroid; y = float(outer(c.x, c.y)[0]) / S; BY['_dw'] = y * S; B['_dw'] = B[k]; board('_dw', ('dwb',), ((.55, .83),), 26, 15, 4); del B['_dw']
    gate_open((602, -125.5), .97, 3, '#3c3e40'); signpost((672, -200), 2.4, 'sj1', 3.6, 1.2, 4.6); signpost((862, -452), .6, 'chp', 4.2, 1.5)
    for q in ((842, -450), (852, -458), (862, -466), (872, -475), (881, -484), (890, -492), (858, -446), (868, -455)): tree(*D(*q), 'pine', 1.35)
def draw_roadfence():                                      # 세종대로 가운데 울타리(검정·노랑 기둥)와 길가 난간
    r = RD['세종대로 4']; rails(substring(r.line, r.L * .2, r.L * .8).coords, hs=(.4, .68, .96), step=3, col='#6e6a52', pcol='#3e4244', band_='#e0b82a')
    for n, sd, a, b in (('세종대로 4', 1, .2, .8), ('세종대로 3', 1, .15, .85), ('세종대로 3', -1, .15, .85), ('세종대로 1-2', 1, .15, .7)): r = RD[n]; l = r.line.parallel_offset(r.w / 2 + .9, 'right' if sd > 0 else 'left'); l = max(getattr(l, 'geoms', [l]), key=lambda g: g.length); rails(substring(l, l.length * a, l.length * b).coords, hs=(.45, .9), step=3.2, col='#dfe2e2', pcol='#8f9698', r=.07, h=.95, gaps=((.44, .56),))
