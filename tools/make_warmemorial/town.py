# 동네 건물 313채. 자리·층수·지붕색은 스카이뷰(houses.json), 이름난 건물 겉모습은 로드뷰를 보고 따로 만들었다
from mk import *
AL_U = unary_union([RB, AL_]); ALLG = [h['g'] for h in HS]; TREE_ = shapely.STRtree(ALLG); rt = random.Random(41)
BRK = ['#a0614e', '#a86a55', '#8f5646', '#96604c', '#b07a62', '#7f4f42']; TL = ['#d9cdb6', '#cfc2a9', '#e2d9c6', '#c9bda6', '#dcd6ca']; WH = ['#e9e7e1', '#dfe0dc', '#f0eee8', '#e4ded2']; GY = ['#a9acab', '#999d9e', '#b5b6b2', '#8d9092']
GLS = ['#6a8290', '#7a93a0', '#8ba5b0', '#5c7482', '#9cb4bd']; AWN = ['#8f2f2a', '#2f5a48', '#33415a', '#b8862f', '#5a3f30', '#3a6a8a']
hx3 = lambda c, k=1.: '#%02x%02x%02x' % tuple(int(max(0, min(255, v * k))) for v in c)
def scr(w, o=1.4):                                       # 벽 앞이 얼마나 길에 가까운가(작을수록 앞면)
    q = w.P(w.L / 2, o, 0); return AL_U.distance(Point(q[0] * S + OX, q[2] * S + OZ)) - min(w.L, 9) * .5
def tight(w, g):                                         # 옆집과 맞붙은 벽인가
    q = w.P(w.L / 2, .7, 0); q = Point(q[0] * S + OX, q[2] * S + OZ); return any(ALLG[i] is not g and ALLG[i].contains(q) for i in TREE_.query(q))
def setup(h, mn=.4):
    g = h['g'].simplify(1.0); g = g if g.geom_type == 'Polygon' and g.area > 8 else h['g']; W = Ws(g, mn); L_ = [w for w in W if w.L > 2.2] or W; fr = min(L_, key=scr); p = fr.P(fr.L / 2, .9, 0); y = YG(p[0] * S + OX, p[2] * S + OZ) + .06; return g, W, fr, max(y, low(g) + 1.05), low(g)
def wash(x, z, y, c='#3f6fb0', r=.85): cyl('paint', x, z, y, y + .5, .12, n=5, col='#8a8f92', cap=False); cyl('paint', x, z, y + .4, y + 1.7, r, n=12, col=c); cyl('paint', x, z, y + 1.7, y + 1.95, r, r * .3, 12, c)
def rooftop(g, y, h, r=rt, col='#c9c4b8', floor=None):   # 옥상: 난간벽·옥탑·물통·실외기·빨래줄
    fc = floor or hx3(h['c'], 1.35); parapet(g, y, 1.0, col, .22, fcol=fc); i = off(g, -1.0)
    if i.is_empty or g.area / S / S < 38: return
    m = i.minimum_rotated_rectangle; P = list(m.exterior.coords); a = -atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]); q = AF.scale(m, .42, .42); q = AF.translate(q, (P[2][0] - P[0][0]) * .24, (P[2][1] - P[0][1]) * .24).intersection(i)
    if q.area > 8 and r.random() < .8: hut(max(geoms(q, 0), key=lambda t: t.area), y, 2.5, r.choice(WH + BRK[:2]), (1.1, .55))
    for _ in range(6):
        b = i.bounds; p = Point(r.uniform(b[0], b[2]), r.uniform(b[1], b[3]))
        if i.buffer(-1.3 * S).contains(p) and not q.buffer(1.2 * S).contains(p):
            k = r.random(); x, z = X(p.x), Z(p.y)
            if k < .45: wash(x, z, y, r.choice(['#3f6fb0', '#e0b030', '#4f8ac0', '#c9cccb']))
            elif k < .8: f = Fr(p.x, p.y, a); box3('paint', f, -.45, .45, -.2, .2, y + .1, y + .8, '#dcdedd', 'nsewt'); box3('paint', f, -.3, .2, .2, .21, y + .2, y + .7, '#7d8285', 's')
            else: f = Fr(p.x, p.y, a); [box3('v_pl', f, j * .8, j * .8 + .6, -.3, .3, y, y + .35, L3('#8a5a44'), 'nsewt') for j in range(3)]; [blob(*(lambda c_: (c_[0], y + .55, c_[2]))(f(j * .8 + .3, 0, 0)), .35, .3, .35, '#5f8a3c') for j in range(3)]
            if r.random() < .6: break
def wall_(w, g, y, y0, nf, fh, mm, col, tile, fc, blind=.28, ww=1.6, wh=1.45, sill=.95, first=3.4, glass=GLS, sil='#d2cec4', rim=None):      # 위층 창이 뚫린 벽
    w.y0 = y + first; H = y + first + nf * fh
    if nf <= 0: return
    if w.L < 1.9 or tight(w, g): w.f(mm, 0, w.L, 0, y + first, H, col, tile); return
    n = max(1, round(w.L / 3.0)); q = min(ww, w.L / n - .55); punch(w, y + first, nf, fh, n, q, wh, sill, .16, col, tile, glass, fc, 2, silc=sil, blind=blind, m=mm, rim=rim) if q > .5 else w.f(mm, 0, w.L, 0, y + first, H, col, tile)
def ground_wall(w, y, y0, top, mm, col, tile): w.y0 = y0; w.f(mm, 0, w.L, 0, y0, top, col, tile)
def shopwall(w, y, y0, first, mm, col, tile, k, fr, aw=None):
    a, b = .22, w.L - .22; ground_wall(w, y, y0, y + .05, 'v_pl', '#8f8b83', tile); shopfront(w, a, b, y + .05, 2.5, k, fr); w.y0 = y0
    for s0, s1, z0, z1 in ((0, a, y, y + first), (b, w.L, y, y + first), (a, b, y + 2.55, y + first)): w.f(mm, s0, s1, 0, z0, z1, col, tile)
    if aw: awning(w, a, b, y + 2.55, aw, .95)
def sideground(w, g, y, y0, first, mm, col, tile, fc):
    ground_wall(w, y, y0, y + first, mm, col, tile)
    if tight(w, g) or w.L < 2.6: return
    if w.L > 4: w.reveal(.7, 1.9, 0, .02, y + .9, y + 2.2, col); w.gl(.7, 1.9, .02, y + .9, y + 2.2, pick(GLS)); frame(w, .7, 1.9, .02, y + .9, y + 2.2, fc, .06, 2); [w.box('paint', .7 + i * .2, .73 + i * .2, .05, .1, y + .85, y + 2.25, '#5a5f63', 'frl') for i in range(7)]
    rt.random() < .6 and aircon(w, w.L * .6, y + .3); x = w.L - .15; w.box('paint', x - .05, x + .05, .02, .13, y0, y + first, '#9a9d9e', 'frl')
def shop(h, j):
    g, W, fr, y, y0 = setup(h); nf = h['f'] - 1; fh = 3.1; first = 3.35; H = y + first + nf * fh; u = rt.random(); mm, pal = ('v_bk', BRK) if u < .38 else ('v_st', TL) if u < .68 else ('v_pl', WH) if u < .88 else ('v_st', GY); col = rt.choice(pal); tile = (1.0, .5); fc = rt.choice(['#3a3d40', '#e6e8e8', '#5a5f63', '#4a3a30']); n_ = h['n']
    for w in W:
        front = w is fr; road = scr(w) < scr(fr) + 2.5 and w.L > 2.6 and not tight(w, g)
        if front or (road and rt.random() < .7): shopwall(w, y, y0, first, mm, col, tile, j + int(w.L), rt.choice(['#2e3134', '#3a2a20', '#55585b', '#8d9194']), rt.choice(AWN) if not n_ or rt.random() < .25 else None)
        else: sideground(w, g, y, y0, first, mm, col, tile, fc)
        wall_(w, g, y, y0, nf, fh, mm, col, tile, fc); nf and w.box('v_pl', 0, w.L, 0, .08, y + first - .12, y + first + .05, '#bdb8ad', 'frltb')
        if nf and not front and not tight(w, g) and w.L > 3: [aircon(w, rt.uniform(.3, w.L - 1.3), y + first + .1 + k * fh) for k in range(nf) if rt.random() < .4]
    if n_:
        k = SG.shop(n_); hh = min(.82, max(.5, fr.L * .11)); board(k, fr, .5, y + 2.62, hh, n_); o_ = [w for w in W if w is not fr and w.L > 3.4 and scr(w) < scr(fr) + 2 and not tight(w, g)]; o_ and rt.random() < .6 and board(k, max(o_, key=lambda w: w.L), .5, y + 2.62, hh * .9, n_)
        if nf >= 2 and rt.random() < .55: board(k, fr, .32, y + first + fh - .5, .62, n_)
    if nf == 0 and rt.random() < .5 or h['g'].area / S / S < 45 and nf <= 1 and rt.random() < .45: tiled(g, H, h, mm, col)
    else: rooftop(g, H, h)
def tiled(g, y, h, mm='v_bk', col='#a0614e', rise=None, over=.45, rc=None):      # 기와지붕: 최소 사각형에 모임지붕(우진각)이나 맞배지붕
    m = g.minimum_rotated_rectangle; P = [np.array(p) for p in list(m.exterior.coords)[:4]]
    if dist(P[0], P[1]) < dist(P[1], P[2]): P = P[1:] + P[:1]
    a = -atan2(*(P[1] - P[0])[::-1]); c = np.mean(P, 0); L_, W_ = dist(P[0], P[1]) / S / 2 + over, dist(P[1], P[2]) / S / 2 + over; f = Fr(*c, a); rs = rise or min(2.1, W_ * .55); hip = rt.random() < .6; r_ = L_ - W_ * .85 if hip else L_; t = rc or rt.choice([hx3(h['c'], 1.15), '#4a4e54', '#5a4a44', '#8a4a36', '#3f5f7a'])
    E = [f(-L_, W_, y), f(L_, W_, y), f(L_, -W_, y), f(-L_, -W_, y)]; R_ = [f(-r_, 0, y + rs), f(r_, 0, y + rs)]; sl = hypot(W_, rs); uv = lambda w0, w1: ((0, 0), (w0 / 2, 0), ((w0 + w1) / 4, -sl / 2), ((w0 - w1) / 4, -sl / 2)); c_ = L3(t)
    quad('v_tile', E[0], E[1], R_[1], R_[0], uv(2 * L_, 2 * r_), c_); quad('v_tile', E[2], E[3], R_[0], R_[1], uv(2 * L_, 2 * r_), c_)
    if hip: tri('v_tile', E[1], E[2], R_[1], ((0, 0), (W_, 0), (W_ / 2, -sl / 2)), c_); tri('v_tile', E[3], E[0], R_[0], ((0, 0), (W_, 0), (W_ / 2, -sl / 2)), c_)
    else:
        for s, q in ((1, (E[1], E[2], R_[1])), (-1, (E[3], E[0], R_[0]))): tri('v_pl', *q, ((0, 0),) * 3, L3(col)); tri('v_pl', *q[::-1], ((0, 0),) * 3, L3(col, .7))
    bar('v_pl', R_[0], R_[1], .22, L3(t, .8)); hip and [bar('v_pl', e, r, .16, L3(t, .85)) for e, r in ((E[0], R_[0]), (E[3], R_[0]), (E[1], R_[1]), (E[2], R_[1]))]
    quad('paint', *[(p[0], y - .02, p[2]) for p in (E[3], E[2], E[1], E[0])], None, '#6f6558'); [quad('paint', *(lambda A_, B_: ((A_[0], y - .18, A_[2]), (B_[0], y - .18, B_[2]), B_, A_))(A_, B_), None, L3('#7a6a5a')) for A_, B_ in zip(E, E[1:] + E[:1])]
    flat(mm if mm != 'v_st' else 'v_pl', g, y - .03, L3(col, .9))
def house(h, j):                                         # 단층·2층 옛집
    g, W, fr, y, y0 = setup(h); f_ = h['f']; top = y + 2.75 * f_; col = rt.choice(BRK + TL[:2] + WH[:2]); mm = 'v_bk' if col in BRK else 'v_pl'; tile = (1, .5); fc = rt.choice(['#6a4a34', '#e6e8e8', '#4a4d50'])
    for w in W:
        ground_wall(w, y, y0, y + .35, 'v_pl', '#8f8a80', tile); w.y0 = y
        if w.L < 2.2 or tight(w, g): w.f(mm, 0, w.L, 0, y + .35, top, col, tile); continue
        for k in range(f_):
            a = y + k * 2.75 + (.35 if k == 0 else 0); b = y + (k + 1) * 2.75; n = max(1, int(w.L / 3.2)); door = w is fr and k == 0; z0, z1 = y + k * 2.75 + .95, y + k * 2.75 + 2.15; st = w.L / n; last = 0; w.f(mm, 0, w.L, 0, a, z0, col, tile); w.f(mm, 0, w.L, 0, z1, b, col, tile)
            for i in range(n): p = st * (i + .5) - .7; q = p + 1.4; w.f(mm, last, p, 0, z0, z1, col, tile); last = q; w.reveal(p, q, -.12, 0, z0, z1, col); w.gl(p, q, -.12, z0, z1, pick(GLS)); frame(w, p, q, -.12, z0, z1, fc, .07, 2); k == 0 and [w.box('paint', p + .1 + m * .24, p + .13 + m * .24, .02, .07, z0 - .05, z1 + .05, '#5f6468', 'frl') for m in range(6)]
            w.f(mm, last, w.L, 0, z0, z1, col, tile); door and doors(w, min(w.L - .6, max(.6, w.L * .5 + (st * .5 if n % 2 else 0))), y, .03, 2.1, 1, rt.choice(['#2f5f4a', '#5a3a2a', '#3a4f6a', '#7a7f82']), .9)
    tiled(g, top, h, mm, col) if g.area / max(1, g.minimum_rotated_rectangle.area) > .62 else rooftop(g, top, h)
def villa(h, j, white=False):                            # 빌라·다세대: 벽돌, 층마다 베란다, 필로티나 반지하
    g, W, fr, y, y0 = setup(h); nf = max(1, h['f']); fh = 2.85; first = .9 if rt.random() < .5 else 2.7; col = rt.choice(WH if white else BRK * 2 + TL); mm = 'v_pl' if white and rt.random() < .4 else 'v_st' if white else 'v_bk' if col in BRK else 'v_st'; tile = (.8, .4) if mm == 'v_st' else (1, .5); fc = rt.choice(['#e6e8e8', '#4a4d50', '#8d9194'])
    nf = nf if first < 2 else max(1, nf - 1); H = y + first + nf * fh; B_ = rt.choice(['#c9c4b8', '#b9a58c', '#8f6a58'])
    for w in W:
        ground_wall(w, y, y0, y + first, 'v_st' if first > 2 else mm, '#8d8a84' if first > 2 else col, tile); wall_(w, g, y, y0, nf, fh, mm, col, tile, fc, first=first, ww=1.5, wh=1.3, sill=.95)
        if w is fr and w.L > 2.6: doors(w, w.L * .5 if w.L < 5 else w.L * .32, y, .03, 2.1, 1 if w.L < 4 else 2, '#4a5054', .9); w.box('v_pl', w.L * .5 - 1.1 if w.L < 5 else w.L * .32 - 1.2, w.L * .5 + 1.1 if w.L < 5 else w.L * .32 + 1.2, 0, 1.0, y + 2.35, y + 2.5, '#b9b5ac', 'frltb')
        if first > 2 and w is not fr and w.L > 4 and not tight(w, g): w.f('paint', .6, w.L - .6, .02, y + .1, y + 2.3, '#55595c'); [w.box('v_st', c - .25, c + .25, 0, .25, y, y + 2.6, '#9a958c', 'frl') for c in (.9, w.L / 2, w.L - .9)]
        if w.L > 4.5 and not tight(w, g) and scr(w, 2) < 6:   # 베란다
            m = min(3.2, w.L * .42); c0 = w.L * .56
            for k in range(nf): z = y + first + k * fh; w.box('v_pl', c0, c0 + m, 0, .95, z - .12, z + .06, B_, 'frltb'); w.box('v_bk' if rt.random() < .0 else 'v_pl', c0, c0 + m, .85, .95, z + .06, z + .55, L3(col, 1.05), 'frltbk'); [w.box('paint', c0, c0 + m, .88, .92, z + v, z + v + .05, '#9a9fa2', 'frltb') for v in (.72, .9, 1.08)]
        rt.random() < .6 and w.L > 3 and not tight(w, g) and aircon(w, rt.uniform(.3, w.L - 1.3), y + first + .15 + rt.randrange(nf) * fh)
        [w.box('v_pl', 0, w.L, 0, .06, y + first + k * fh - .06, y + first + k * fh + .06, '#bdb5a6', 'frltb') for k in range(nf + 1)]
    h['n'] and board(SG.shop(h['n']), fr, .5, y + 2.6, .55, h['n']); rooftop(g, H, h)
def block(h, nf, fh, first, col, mm='v_st', tile=(1.2, .6), fc='#3a3d40', glass=GLS, ww=1.7, wh=1.6, sill=.9, shop_=True, fr='#2e3134', base=None, par='#c9c4b8', rim=None, roof=True):      # 이름난 건물 공통 몸통
    g, W, f0, y, y0 = setup(h); H = y + first + nf * fh
    for w in W:
        if shop_ and (w is f0 or (scr(w) < scr(f0) + 2 and w.L > 3 and not tight(w, g))): shopwall(w, y, y0, first, mm, base or col, tile, int(w.L * 3) + len(h['n']), fr)
        else: sideground(w, g, y, y0, first, mm, base or col, tile, fc)
        wall_(w, g, y, y0, nf, fh, mm, col, tile, fc, ww=ww, wh=wh, sill=sill, first=first, glass=glass, rim=rim)
    roof and rooftop(g, H, h, col=par); return g, W, f0, y, y0, H
toD = lambda W, d, mn=3: toward(W, d, mn)
def special(h, j):
    k, c = h['k'], h['g'].centroid; n_ = h['n']
    if k == 'namsan':                                    # 남산돈까스: 주황 2층
        g, W, f, y, y0, H = block(h, 1, 3.3, 3.3, '#e0562e', 'v_pl', par='#c94a26'); board('nam', f, .5, H - .2, 1.3, '남산돈까스'); board('nam2', f, .25, y + 2.6, .6, '남산돈까스')
    elif k == 'blue': g, W, f, y, y0, H = block(h, 2, 3.0, 3.1, '#3f6fb4', 'v_pl', par='#2f58a0'); board('teenB', f, .5, y + 2.5, .75, '텐티북스')
    elif k == 'bohun':                                   # 서울지방보훈청: 베이지 돌 5층, 초록 창
        g, W, f, y, y0, H = block(h, 4, 3.5, 4.2, '#d8ccb4', 'v_st', (1.4, .7), glass=['#4f8a80', '#5f9a8e', '#43776e'], ww=2.2, wh=1.9, shop_=False, par='#d8ccb4'); lobby(f, y, y + 3.4, .05, f.L * .3, f.L * .7, 2, (2.6,), door=(.5,)); f.box('v_st', f.L * .26, f.L * .74, 0, 2.6, y + 3.5, y + 4.2, '#c9bda4', 'frltb'); put('bohun', f, .5, H - 1.05, W=min(9, f.L * .6), shop='서울지방보훈청', deep=3); flagpole_(f.P(f.L * .1, 4, y - .2))
    elif k == 'dream':                                   # 드림디포: 초록 유리벽 + 회색 돌
        g, W, f, y, y0 = setup(h); H = y + 4.2 + 4 * 3.6
        for w in W:
            if w.L > 4 and scr(w) < scr(f) + 4 and not tight(w, g): w.y0 = y0; w.f('v_st', 0, 1.6, 0, y0, H, '#a9a9a4', (1.2, .6)); w.f('v_st', w.L - 1.6, w.L, 0, y0, H, '#a9a9a4', (1.2, .6)); curtain(w, y + 4.2, 4, 3.6, 1.5, [(1.0, ['#4f8a78', '#5a9684'], 0), (2.6, ['#6fb09c', '#7fbcaa', '#5f9f8c'], 1)], '#7f8a88', s0=1.6, s1=w.L - 1.6); shopfront(w, 1.6, w.L - 1.6, y + .05, 3.2, 0, '#3a3f44'); w.f('v_pl', 1.6, w.L - 1.6, 0, y + 3.2, y + 4.2, '#2f3f9a'); w.f('v_pl', 1.6, w.L - 1.6, 0, y0, y + .05, '#8a8a86'); put('dream', w, .5, y + 3.3, h=.85, o=.1, shop='드림디포 용산점')
            else: ground_wall(w, y, y0, y + 4.2, 'v_st', '#a9a9a4', (1.2, .6)); wall_(w, g, y, y0, 4, 3.6, 'v_st', '#a9a9a4', (1.2, .6), '#4a4d50', first=4.2)
        rooftop(g, H, h, col='#a9a9a4'); put('dreamL', f, .5, H - .1, W=5.5, o=.3, shop='드림디포 용산점', deep=3)
    elif k == 'flat':
        g, W, f, y, y0 = setup(h); [(ground_wall(w, y, y0, y + 3.4, 'v_lv' if w is not f else 'v_pl', '#b9bdb9', (1, 1))) for w in W]; shopfront(f, .4, f.L - .4, y + .05, 2.4, 0); parapet(g, y + 3.4, .3, '#8d9294', .2, fcol=hx3(h['c'], 1.3))
    elif k == 'church1':                                 # 이태원로4길 교회: 갈색 벽돌 4층 + 뾰족한 벽
        g, W, f, y, y0, H = block(h, 3, 3.5, 3.8, '#8a5a46', 'v_bk', (1, .5), ww=1.1, wh=2.2, sill=.7, shop_=False, par='#8a5a46'); doors(f, f.L * .5, y, .05, 2.7, 4, '#5a3a2a'); a = max(1.5, f.L * .18); P = f.P; A_ = [P(a - 1.4, .05, H - 1), P(a + 1.4, .05, H - 1), P(a + 1.4, .05, H + 3), P(a, .05, H + 9.5), P(a - 1.4, .05, H + 3)]
        for o, rev in ((.35, 0), (-.35, 1)): q = [P(t, o, yy) for t, yy in ((a - 1.4, y), (a + 1.4, y), (a + 1.4, H + 3), (a, H + 9.5), (a - 1.4, H + 3))]; q = q[::-1] if rev else q; [tri('v_pl', q[0], q[i], q[i + 1], ((0, 0),) * 3, L3('#9a6a54')) for i in (1, 2, 3)]
        E = [(a + 1.4, y), (a + 1.4, H + 3), (a, H + 9.5), (a - 1.4, H + 3), (a - 1.4, y)]; [quad('v_pl', P(p[0], .35, p[1]), P(p[0], -.35, p[1]), P(q[0], -.35, q[1]), P(q[0], .35, q[1]), None, L3('#8a5a46')) for p, q in zip(E, E[1:])]; bar('paint', P(a, 0, H + 9.3), P(a, 0, H + 12), .18, '#f0f0ec'); bar('paint', P(a - .7, 0, H + 11.1), P(a + .7, 0, H + 11.1), .18, '#f0f0ec'); put('church1', f, a / f.L, y + 5, h=5.5, o=.42, shop='삼각지교회')
    elif k == 'yellow': g, W, f, y, y0, H = block(h, 1, 3.0, 3.1, '#8f9aa6', 'v_pl', par='#7f8a96'); board('mam', f, .5, y + 2.5, .8, '맘맘분식')
    elif k == 'cu': g, W, f, y, y0, H = block(h, 2, 3.1, 3.5, '#d8cbb2', 'v_st', par='#d8cbb2'); board('cu', f, .5, y + 2.65, .8, 'CU 용산중앙점')
    elif k == 'cathedral':                               # 삼각지성당: 붉은 벽돌, 뾰족지붕 종탑
        g, W, f, y, y0, H = block(h, 2, 4.0, 4.2, '#a8654e', 'v_bk', (1, .5), ww=1.0, wh=2.6, sill=.8, shop_=False, roof=False, glass=['#6f86a8', '#8a6a8a', '#5f8f9a']); tiled(g, H, h, 'v_bk', '#a8654e', 3.2, rc='#4a4e52'); doors(f, f.L / 2, y, .05, 2.8, 4, '#5a3a2a'); q = Fr(c.x, c.y, -atan2(f.u[1], f.u[0])); p = f.P(1.9, -1.6, 0); q.o = (p[0], p[2]); box3('v_bk', q, -1.7, 1.7, -1.7, 1.7, y0, H + 5, L3('#a05e48'), 'nsew'); box3('v_pl', q, -1.95, 1.95, -1.95, 1.95, H + 5, H + 5.4, L3('#d9cfc0'), 'nsewtb'); [box3('v_lv', q, *z, H + 1.6, H + 4.2, L3('#7a5a4a'), 'nsew') for z in ((-.7, .7, -1.74, 1.74), (-1.74, 1.74, -.7, .7))]; A_ = [q(a, b, H + 5.4) for a, b in ((-1.8, 1.8), (1.8, 1.8), (1.8, -1.8), (-1.8, -1.8))]; [tri('paint', A_[i], A_[(i + 1) % 4], q(0, 0, H + 11), ((0, 0),) * 3, '#4a5a58') for i in range(4)]; bar('paint', q(0, 0, H + 11), q(0, 0, H + 13.2), .16, '#eef0f1'); bar('paint', q(-.6, 0, H + 12.5), q(.6, 0, H + 12.5), .16, '#eef0f1'); put('cath', f, .6, y + 4.3, W=min(5, f.L * .6), shop='삼각지성당', deep=2)
    elif k == 'restel': restel(h)
    elif k == 'church2': g, W, f, y, y0, H = block(h, 3, 3.5, 3.9, '#cfc4b0', 'v_st', (1.2, .6), ww=1.2, wh=2.1, shop_=False, par='#cfc4b0'); doors(f, f.L / 2, y, .05, 2.7, 4); q = f.P(f.L / 2, -1.5, 0); bar('paint', (q[0], H, q[2]), (q[0], H + 6, q[2]), .22, '#f0f0ec'); bar('paint', (q[0] - f.u[0] * 1.1, H + 4.5, q[2] - f.u[1] * 1.1), (q[0] + f.u[0] * 1.1, H + 4.5, q[2] + f.u[1] * 1.1), .22, '#f0f0ec'); put('church2', f, .5, H - 1.4, W=3.6, shop='용산교회', deep=2)
    elif k == 'woori':                                   # 우리은행: 흰 돌띠와 띠창 4층
        g, W, f, y, y0 = setup(h); H = y + 4.4 + 3 * 3.6; [(ground_wall(w, y, y0, y + 4.4, 'v_st', '#dcdcd6', (1.3, .65))) for w in W]; ribbon(g, y + 4.4, 3, 3.6, 1.5, .12, '#e4e3dd', (1.3, .75), ['#4a6478', '#5b7488', '#3d5668'], 1.5, '#55595c')
        for w in W:
            if w.L > 5 and scr(w) < scr(f) + 6 and not tight(w, g): shopfront(w, .8, w.L - .8, y + .05, 3.0, 4, '#4a5258'); board('woori', w, .5, y + 3.2, .95, '우리은행')
        rooftop(g, H, h, col='#e4e3dd'); put('wooriR', f, .5, H + 1.0, W=5, o=-.1, shop='우리은행', deep=3)
    elif k == 'brick': block(h, 1, 3.0, 3.1, '#9a5a46', 'v_bk', (1, .5))
    elif k == 'nasan': g, W, f, y, y0, H = block(h, 1, 3.2, 3.3, '#9fc9b8', 'v_pl', par='#8ab8a6'); awning(f, .3, f.L - .3, y + 2.55, '#b8322e', 1.1); board('nasan', f, .5, y + 3.25, .75, '나산아트')
    elif k == 'police':                                  # 삼각지파출소: 흰 3층, 파란 띠간판
        g, W, f, y, y0, H = block(h, 2, 3.2, 3.5, '#eceef0', 'v_pl', shop_=False, par='#dfe3e6'); lobby(f, y, y + 2.7, .04, f.L * .25, f.L * .75, 1.6, door=(.5,)); [w.box('paint', 0, w.L, 0, .2, y + 2.85, y + 3.45, '#2a55b8', 'frltb') for w in W if not tight(w, g)]; put('pol', f, .5, y + 2.82, h=.68, o=.24, shop='삼각지파출소'); put('polV', f, .93, y + 4.2, h=1.9, o=.4, shop='삼각지파출소'); [cyl('paint', *(lambda p: (p[0], p[2]))(f.P(s, 1.6, 0)), y - .1, y + .8, .08, n=8, col='#e0c02a') for s in np.arange(1, f.L, 1.6)]
    elif k == 'boy': g, W, f, y, y0, H = block(h, 4, 3.2, 3.6, '#cfc3b0', 'v_st', (1.2, .6), par='#cfc3b0'); put('boy', f, .5, H - 1.0, W=min(7, f.L * .7), shop='한국소년탐험대', deep=2)
    elif k == 'mosa': g, W, f, y, y0, H = block(h, 4, 3.3, 3.5, '#a6a8a8', 'v_st', (1.2, .6), par='#9a9c9c'); board(SG.shop(n_), f, .5, y + 2.62, .7, n_); put('mosa', f, .5, H - 1.1, W=3, shop='모사교육', deep=2); put('mosa2', f, .5, H - 4.4, W=min(6.5, f.L * .7), shop='모사교육', deep=2)
    elif k == 'mong':                                    # 몽탄: 검은 나무와 거친 벽
        g, W, f, y, y0, H = block(h, 1, 3.2, 3.6, '#4a4038', 'v_bk', (1, .5), fc='#2a2420', fr='#2a2018', par='#3a322c'); [f.box('paint', s, s + .12, .05, .18, y + 3.5, H - .2, '#6a4a32', 'frl') for s in np.arange(.3, f.L - .2, .42)]; board('mongD', f, .5, y + 4.3, 1.1, '몽탄', '#2a2018'); awning(f, .3, f.L - .3, y + 2.6, '#2f2a26', 1.3)
    elif k == 'taeyang':                                 # 태양: 회색 박공 + 초록 세로창
        g, W, f, y, y0, H = block(h, 4, 3.2, 3.6, '#9fa3a4', 'v_st', (1.4, .7), par='#8d9192', roof=False); f.box('v_gl', f.L * .42, f.L * .58, .05, .25, y + 3.6, H - .4, '#4f9a84', 'frl'); tiled(g, H, h, 'v_pl', '#9fa3a4', 2.6, .15, '#7d8284'); board(SG.shop(n_), f, .5, y + 2.65, .7, n_)
    elif k == 'arch':                                    # 창화돈: 노란 3층, 아치창
        g, W, f, y, y0, H = block(h, 2, 3.2, 3.5, '#e0b04a', 'v_pl', shop_=True, par='#c99a38', ww=1.2, wh=1.7)
        for w in (f,):
            m = max(1, round(w.L / 3.0))
            for kk in range(2):
                for i in range(m): s = w.L * (i + .5) / m; z = y + 3.5 + kk * 3.2 + 2.6; [bar('paint', w.P(s + .72 * cos(t), .1, z + .5 * sin(t)), w.P(s + .72 * cos(t + pi / 8), .1, z + .5 * sin(t + pi / 8)), .14, '#f4e8cc') for t in np.arange(0, pi - .01, pi / 8)]
        board('changhwa', f, .5, y + 2.65, .75, '창화돈')
    elif k == 'pb': g, W, f, y, y0, H = block(h, 1, 3.2, 3.6, '#e6e2d8', 'v_pl', fr='#16345f'); [board('pb', w, .5, y + 2.7, .8, '파리바게뜨', '#16345f') for w in W if w is f or (w.L > 4 and scr(w) < scr(f) + 1.5 and not tight(w, g))]
    elif k == 'pb2': g, W, f, y, y0, H = block(h, 1, 3.2, 3.4, '#b0705a', 'v_bk', (1, .5)); board(SG.shop(n_), f, .5, y + 2.62, .75, n_)
    elif k == 'black': g, W, f, y, y0, H = block(h, 3, 3.1, 3.4, '#34363a', 'v_pl', par='#2c2e32', rim='#4a4d52'); board(SG.shop(n_), f, .5, y + 2.62, .7, n_)
    elif k == 'beige': g, W, f, y, y0, H = block(h, 2, 3.1, 3.3, '#cdb99a', 'v_bk', (1, .5)); board(SG.shop(n_), f, .5, y + 2.6, .65, n_); q = f.P(f.L * .3, .9, 0); [blob(q[0] + i * .5 * f.u[0], y + .4, q[2] + i * .5 * f.u[1], .32, .35, .32, co) for i, co in enumerate(['#d86a8a', '#e8b83a', '#7aa84a', '#c84a5a'])]
    elif k == 'beige2': g, W, f, y, y0, H = block(h, 2, 3.1, 3.3, '#cbb696', 'v_bk', (1, .5)); awning(f, .3, f.L - .3, y + 2.55, '#e8b82a', 1.1); board(SG.shop(n_), f, .5, y + 3.2, .6, n_)
    elif k in ('school', 'school2'): school(h, k)
    elif k == 'pool': pool(h)
    elif k == 'verdA': return
    else: villa(h, j, True)
def flagpole_(p, h=8): import museum; museum.flagpole((p[0], p[2]), p[1], h, 0, big=.8)
def restel(h):                                           # 국방레스텔: 15층, 물결 모양 흰 판과 청록 유리
    g, W, f, y, y0 = setup(h); g = h['g'].simplify(1.5); W = Ws(g); f = toD(W, (.97, .2), 8); fh = 3.1; yb = y + 5.2; nf = 14; H = yb + nf * fh; TE = ['#5f9a9c', '#6fa8a8', '#4f8a8e', '#82b4b2']
    for w in W:
        w.y0 = y0; w.f('v_st', 0, w.L, 0, y0, yb, '#b9b4a8', (1.4, .7)); m = max(1, round(w.L / 4.4))
        for i in range(m):                               # 1층 아치
            s = w.L * (i + .5) / m; r = min(1.5, w.L / m * .36); w.f('v_lob', s - r, s + r, .03, y, y + 2.6, '#c9d2d2', None, ((.1 * i, 1), (.1 * i + .15, 1), (.1 * i + .15, .65), (.1 * i, .65))); T_ = [w.P(s + r * cos(t), .03, y + 2.6 + r * sin(t)) for t in np.linspace(0, pi, 9)]; [tri('v_gl', w.P(s, .03, y + 2.6), T_[q], T_[q + 1], ((0, 0),) * 3, L3('#4a6468')) for q in range(8)]; [bar('v_pl', T_[q], T_[q + 1], .22, L3('#d9d4c8')) for q in range(8)]
        n = max(1, round(w.L / 3.3)); punch(w, yb, nf, fh, n, 2.0, 1.55, .9, .14, '#e6e7e4', (1.5, .78), TE, '#8d9698', 2, blind=.3)
        for i in range(0, n + 1):
            c = w.L * i / n
            if i % 2 == 0: w.box('v_pl', max(0, c - .3), min(w.L, c + .3), 0, .35, yb, H, '#9aa0a2', 'frl')
        if w.L > 9:                                      # 층마다 물결 판
            for j in range(nf):
                P_ = [(s, .25 + .28 * sin(s * 2 * pi / 6.6 + j * .5)) for s in np.linspace(.4, w.L - .4, max(6, int(w.L / 1.1)))]; z = yb + j * fh
                for (s0, o0), (s1, o1) in zip(P_, P_[1:]): quad('v_pl', w.P(s0, o0, z), w.P(s1, o1, z), w.P(s1, o1, z + .55), w.P(s0, o0, z + .55), None, L3('#f2f3f0')); quad('v_pl', w.P(s0, o0, z + .55), w.P(s1, o1, z + .55), w.P(s1, 0, z + .55), w.P(s0, 0, z + .55), None, L3('#dfe0dc')); quad('v_pl', w.P(s0, 0, z), w.P(s1, 0, z), w.P(s1, o1, z), w.P(s0, o0, z), None, L3('#a9aaa6'))
        w.box('v_pl', -.1, w.L + .1, 0, .5, yb - .35, yb, '#8d9294', 'frltb')
    parapet(g, H, 1.3, '#dfe1de', .4); i = off(g, -3); hut(AF.scale(i, .45, .5), H, 4.2, '#c9cdcc'); c = g.centroid; mast(X(c.x), Z(c.y), H + 4.2, 7); [put('restel', w, .5, H - 1.9, W=min(10, w.L * .6), o=.55, shop='국방레스텔', deep=4) for w in (f, toD(W, (-.9, .1), 8))]
def school(h, k):                                        # 용산초·맹학교: 긴 교실동, 층마다 이어진 창
    g, W, f, y, y0 = setup(h); nf = h['f']; fh = 3.5; H = y + nf * fh + .3; col = '#d9c9a8' if k == 'school' else '#b06a52'; mm = 'v_pl' if k == 'school' else 'v_bk'; AC = ['#e8a83a', '#4f9ac8', '#7ab04a', '#d8604a']
    for w in W:
        w.y0 = y; ground_wall(w, y, y0, y + .3, 'v_pl', '#9a958a', (1, .5))
        if w.L < 4 or tight(w, g): w.f(mm, 0, w.L, 0, y + .3, H, col, (1, .5)); continue
        n = max(1, round(w.L / 4.4)); long_ = w.L > 14; punch(w, y + .3, nf, fh, n, min(3.6, w.L / n - .5) if long_ else 1.5, 1.9, .95, .2, col, (1, .5), ['#6f8a98', '#7f9aa6', '#8fa8b2'], '#eceeee', 4 if long_ else 2, (.68,), m=mm, blind=.1)
        if long_ and k == 'school': [w.f('v_pl', w.L * (i + .5) / n - 1.7, w.L * (i + .5) / n + 1.7, .02, y + .3 + j * fh + .25, y + .3 + j * fh + .9, AC[(i + j) % 4]) for j in range(nf) for i in range(n) if (i * 3 + j) % 4 == 0]
        long_ and [w.box('v_pl', w.L * i / n - .16, w.L * i / n + .16, 0, .25, y + .3, H, L3(col, 1.06), 'frlt') for i in range(n + 1)]
    l = max(W, key=lambda w: w.L); l = min([w for w in W if w.L > l.L * .7], key=lambda w: scr(w, 6) if 0 else -w.n[1]); doors(l, l.L / 2, y, .05, 2.5, 4, '#4a5054'); l.box('v_pl', l.L / 2 - 3, l.L / 2 + 3, 0, 2.4, y + 2.8, y + 3.1, '#c9c4b8', 'frltb'); [cyl('v_pl', *(lambda p: (p[0], p[2]))(l.P(l.L / 2 + s, 2.1, 0)), y, y + 2.8, .18, n=8, col='#d8d4ca', cap=False) for s in (-2.7, 2.7)]
    parapet(g, H, 1.1, '#cfc8b8', .25, fcol=hx3(h['c'], 1.3)); h['g'].area / S / S > 800 and k == 'school' and put('scSign', l, .5, H - .95, W=9, o=.2, shop='용산초등학교', deep=3)
def pool(h):                                             # 체육관·수영장: 둥근 지붕
    g, W, f, y, y0 = setup(h); m = g.minimum_rotated_rectangle; P = [np.array(p) for p in list(m.exterior.coords)[:4]]
    if dist(P[0], P[1]) < dist(P[1], P[2]): P = P[1:] + P[:1]
    a = -atan2(*(P[1] - P[0])[::-1]); c = np.mean(P, 0); L_, W_ = dist(P[0], P[1]) / S / 2, dist(P[1], P[2]) / S / 2; q = Fr(*c, a); H = y + 9
    for w in Ws(m):
        w.y0 = y0; w.f('v_st', 0, w.L, 0, y0, y + 3.2, '#c9c4b8', (1.2, .6)); w.f('v_lv', 0, w.L, 0, y + 6.6, H, '#aeb6ba'); n = max(2, round(w.L / 3)); [w.gl(w.L * i / n, w.L * (i + 1) / n, 0, y + 3.2, y + 6.6, pick(['#7fa0ac', '#8fb0ba', '#6f909c'])) for i in range(n)]; frame(w, 0, w.L, 0, y + 3.2, y + 6.6, '#e9ecec', .1, n, (y + 4.9,)); [w.box('v_pl', max(0, w.L * i / n - .18), min(w.L, w.L * i / n + .18), 0, .3, y, H, '#dfe2e0', 'frl') for i in range(0, n + 1, 2)]
    N = 12; A_ = lambda i, s: q(s * (L_ + .5), -(W_ + .5) * cos(pi * i / N), H + 3.4 * sin(pi * i / N))
    for i in range(N): e = [A_(i, -1), A_(i, 1), A_(i + 1, 1), A_(i + 1, -1)]; nn = np.cross(np.subtract(e[1], e[0]), np.subtract(e[2], e[0])); quad('v_pl', *(e if nn[1] > 0 else e[::-1]), None, L3('#a9c0c8' if i % 2 else '#9fb6be')); [tri('v_pl', *(t if s > 0 else t[::-1]), ((0, 0),) * 3, L3('#dfe3e2')) for s in (1, -1) for t in ([A_(i + 1, s), A_(i, s), q(s * (L_ + .5), 0, H)],)]; [tri('v_pl', *(t[::-1] if s > 0 else t), ((0, 0),) * 3, L3('#dfe3e2')) for s in (1, -1) for t in ([A_(i + 1, s), A_(i, s), q(s * (L_ + .5), 0, H)],)]
# ── 삼각맨션(삼각아파트) ──
def samgak():
    from landm import SAM
    for j, g in enumerate(SAM):
        y = ygm(Polygon(g.exterior), 60); y0 = low(Polygon(g.exterior)); nf = 6; fh = 2.9; H = y + .5 + nf * fh; OC = '#c9a04e'
        for w in Ws(Polygon(g.exterior)):
            w.y0 = y0; road = scr(w, 2) < 4 and w.L > 20; w.f('v_pl', 0, w.L, 0, y0, y + .5, '#8d8676')
            if w.L < 4: w.f('v_pl', 0, w.L, 0, y + .5, H, OC); continue
            n = max(1, round(w.L / 3.6)); z = y + .5
            if road: shopfront(w, .5, w.L - .5, y + .1, 2.5, j + 2, '#5a4a38'); w.f('v_pl', 0, .5, 0, y, y + 3.4, OC); w.f('v_pl', w.L - .5, w.L, 0, y, y + 3.4, OC); w.f('v_pl', .5, w.L - .5, 0, y + 2.6, y + 3.4, L3(OC, .9)); z += fh; [awning(w, .8 + i * 6, 5.6 + i * 6, y + 2.55, AWN[i % 6], .9) for i in range(int((w.L - 1) / 6)) if i % 2 == 0]
            k_ = nf - (1 if road else 0); punch(w, z, k_, fh, n, 2.1, 1.5, .85, .2, OC, (1, 1), GLS, '#e9e6dc', 3, (.66,), m='v_pl', blind=.35)
            for k in range(k_ + 1): w.box('v_pl', 0, w.L, 0, .12, z + k * fh - .1, z + k * fh + .08, '#b08a3e', 'frltb')
            for i in range(n):
                for k in range(k_):
                    if rt.random() < .35: aircon(w, w.L * (i + .5) / n - .4, z + k * fh + .05)
            [w.box('paint', w.L * i / n - .05, w.L * i / n + .05, .05, .16, y, H, '#8f8a7a', 'frl') for i in range(0, n + 1, 3)]
        for r in g.interiors:                            # 안마당 쪽 복도
            for w in Ws(Polygon(r)):
                w2 = Wall(w.b, w.a); w2.f('v_pl', 0, w2.L, 0, y0, H, L3(OC, .88)); [(w2.box('v_pl', 0, w2.L, 0, .9, y + .5 + k * fh - .12, y + .5 + k * fh, '#a89a78', 'ftb'), w2.box('v_pl', 0, w2.L, .8, .9, y + .5 + k * fh, y + 1.5 + k * fh, '#d0a955', 'ftk'), [w2.f('v_gl', w2.L * (i + .3) / 6, w2.L * (i + .6) / 6, .02, y + 1.3 + k * fh, y + 2.6 + k * fh, '#4a5a62') for i in range(6)]) for k in range(1, nf)]
        fl = '#6f8f7a' if j else '#7a8f80'; flat('v_pl', g, H, fl); [w.box('v_pl', 0, w.L, -.3, 0, H, H + .95, '#c09848', 'fkt') for w in Ws(Polygon(g.exterior))]; [[quad('v_pl', (a[0], H, a[1]), (b[0], H, b[1]), (b[0], H + .9, b[1]), (a[0], H + .9, a[1]), None, L3('#b08c44')) for a, b in ((w.b, w.a), (w.a, w.b))] for r in g.interiors for w in Ws(Polygon(r))]
        b = off(Polygon(g.exterior), -2.5).difference(unary_union([Polygon(r).buffer(3) for r in g.interiors])); m = 0; bb = b.bounds
        for _ in range(140):
            p = Point(rt.uniform(bb[0], bb[2]), rt.uniform(bb[1], bb[3]))
            if b.buffer(-2).contains(p) and m < g.area / S / S / 70: wash(X(p.x), Z(p.y), H, rt.choice(['#3f6fb0', '#e0b030', '#c9cccb', '#4f8ac0'])); m += 1
        for t in (.25, .7): q = Polygon(g.exterior).exterior.interpolate(t, True); q = shapely.ops.nearest_points(b.buffer(-2.2 * S), q)[0]; box3('v_pl', Fr(q.x, q.y, -radians(5)), -1.8, 1.8, -1.8, 1.8, H, H + 2.7, L3('#cda552'), 'nsewt')
    w = max(Ws(Polygon(SAM[0].exterior)), key=lambda w: w.L if w.n[1] < -.5 else 0); board('samS', w, .5, ygm(Polygon(SAM[0].exterior)) + 3.0, .8, '삼각맨션')
def run(sel):
    for j, h in enumerate(HS):
        x, y = PXY(h['g'].centroid.coords[0])
        if not sel(x, y): continue
        (shop if h['k'] == 's' else house if h['k'] == 'h' else villa if h['k'] == 'v' else (lambda a, b: villa(a, b, True)) if h['k'] == 'w' else special)(h, j)
def p_strip(): run(lambda x, y: x > 1870 and y < 1560)
def p_tri(): run(lambda x, y: y > 1560 and x > 1400 and not (x < 1500 and y < 1700)); samgak()
def p_mong(): run(lambda x, y: x < 1870 and y < 1800 and not (y > 1560 and x >= 1500) and not (x >= 1400 and y >= 1700) or (x < 1400 and y >= 1800))
PARTS = dict(strip=p_strip, tri=p_tri, mong=p_mong)
