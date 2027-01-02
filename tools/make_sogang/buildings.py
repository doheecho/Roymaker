# 서강대 건물. 겉모습은 카카오 로드뷰(2024~2026)와 스카이뷰, 윤곽은 layout.B. python3 buildings.py 출력폴더 [이름…]
from kit3 import *; import layout as Y
from layout import B, tf, TF, ll, kk
LIST = []                                                    # (이름, 표시 이름, 층수, 함수)
def reg(n, title, fl): return lambda f: LIST.append((n, title, fl, f)) or f
def emin(w): u = np.linspace(.02, .98, 9); return float(TF(w.a[0] + (w.b - w.a)[0] * u, w.a[1] + (w.b - w.a)[1] * u).min())
def emax(w): u = np.linspace(.02, .98, 9); return float(TF(w.a[0] + (w.b - w.a)[0] * u, w.a[1] + (w.b - w.a)[1] * u).max())
def body(g, lv, n, fh, style, m='stone_w', base='conc_g', bc='#ffffff', top=0, r='roof_c', ph=1.1, pc='#dcdad4', un=4, seed=1, down=True):
    """층마다 창이 있는 몸통. lv = 입구 층 바닥. 비탈 아래쪽 벽은 층을 더 내리고 그 밑은 받침벽"""
    for w in edges(g):
        e = emin(w); k = max(0, int((lv - e + .4) / fh)) if down else 0; y0 = lv - k * fh; wq(base, w, 0, w.L, e - 1.5, y0, 0, bc); (style(w) if w.L > 2.4 else None) and style(w)(w, y0, n + k) or (w.L <= 2.4 and wq(m, w, 0, w.L, y0, lv + n * fh, 0))
        if top: wq(m, w, 0, w.L, lv + n * fh, lv + n * fh + top, 0)
    yt = lv + n * fh + top; roof(g, yt, r, ph, pc); un and units(g, yt, un, seed); return yt
def door(w, u, y, ww=4., h=2.8, m='cw_dark', fr='#3b4044', can=None, cd=2.2, cc='#d8dadb', st=0):   # 유리문 + 차양
    wq(m, w, u - ww / 2, u + ww / 2, y, y + h, .05); k = max(2, round(ww / 1.1))
    for i in range(k + 1): a = u - ww / 2 + ww * i / k; wbox('paint', w, a - .05, a + .05, y, y + h, .04, .12, fr, 'flr')
    wbox('paint', w, u - ww / 2, u + ww / 2, y + 2.15, y + 2.25, .04, .12, fr, 'fud'); wbox('paint', w, u - ww / 2, u + ww / 2, y + h - .1, y + h, .04, .12, fr, 'fud')
    if can: wbox('paint', w, u - ww / 2 - can, u + ww / 2 + can, y + h, y + h + .3, 0, cd, cc, 'fudlr')
def near(g, p): return min(edges(g), key=lambda w: LineString([w.a, w.b]).distance(Point(p)))
def along(w, p): return float((np.array(p) - w.a) @ w.t)
G_ = lambda *a, **k: (lambda w, y, n: (grid_wall(*([a[0], w, y, n, a[1]] + list(a[2:])), **k), 1)[1])
R_ = lambda *a, **k: (lambda w, y, n: (ribbon(*([a[0], w, y, n, a[1]] + list(a[2:])), **k), 1)[1])
C_ = lambda m, fh, **k: (lambda w, y, n: (curtain(m, w, y, y + n * fh, **k), 1)[1])
P_ = lambda m, fh, col='#ffffff': (lambda w, y, n: (wq(m, w, 0, w.L, y, y + n * fh, 0, col), 1)[1])

@reg('본관', '서강대 본관', 4)
def f():                                                     # 김중업 설계: 긴 세 층 동(띠창 + 흰 기둥 + 깊은 처마) + 남쪽 네 층 동(세로 차양살)
    g = B['본관']; lv = tf(*ll(40, 1230)) + .25; P = pts_(Y.O.B['본관']); S_ = Polygon([P[1], P[2], P[3], P[4], P[5], P[6], P[7]] + [ll(160, 955)]).buffer(0); fh = 3.7
    slab = Polygon([P[0], ll(140, 847), ll(26, 859), ll(19, 1000), P[7], P[8], P[9]]).buffer(0); so = Polygon([ll(140, 847), ll(6, 733), ll(-205, 754), ll(-171, 961), ll(-24, 946), ll(-10, 1040), ll(168, 1010)]).buffer(0).difference(slab)
    so = max(geoms(Polygon([ll(26, 859), ll(6, 733), ll(-205, 754), ll(-171, 961), ll(-24, 946), ll(38, 940)]).buffer(.1)), key=lambda q: q.area); slab = slab.difference(so).buffer(-.05).buffer(.05); slab = max(geoms(slab), key=lambda q: q.area)
    def st(w):
        if w.L > 20: return R_('tile_c', fh, 2., .85, 1.55, rec=.35, fr='#e9ebea', pier=6.2, pc='#efece4', pd=.55)
        return P_('tile_c', fh)
    yt = body(slab, lv, 3, fh, st, 'tile_c', ph=0, un=0, r='roof_c'); ov = slab.buffer(1.7, join_style=2); prism(ov, yt, yt + .55, '#efece4', 'paint', 'roof_c', '#ffffff', True); units(slab, yt + .55, 5, 3)
    def fins(w, y, n):                                       # 세로 차양살 + 층마다 수평판
        for r in range(n): yb = y + r * fh; wq('tile_c', w, 0, w.L, yb, yb + 1.05, 0); wq('tile_c', w, 0, w.L, yb + fh - .35, yb + fh, 0); window(w, .15, w.L - .15, yb + 1.05, yb + fh - .35, .3, max(2, round(w.L / 1.4)), 0, '#3f4548', '#c9c6bd'); wq('tile_c', w, 0, .15, yb + 1.05, yb + fh - .35); wq('tile_c', w, w.L - .15, w.L, yb + 1.05, yb + fh - .35)
        k = max(2, round(w.L / 1.25))
        for r in range(n + 1): wbox('paint', w, 0, w.L, y + r * fh - .1, y + r * fh + .1, 0, .95, '#efece4', 'fudlr')
        for i in range(k + 1): u = min(max(w.L * i / k, .06), w.L - .06); [wbox('paint', w, u - .06, u + .06, y + r * fh + .1, y + (r + 1) * fh - .1, 0, .85, '#e6e2d8', 'flr') for r in range(n)]
        return 1
    y2 = body(so, lv - .2, 4, fh, lambda w: fins if w.L > 6 else P_('tile_c', fh), 'tile_c', un=3, seed=5, pc='#efece4')
    for w in edges(so):                                      # 모퉁이 발코니
        if side(w) in 'ew' and w.L > 6: [wbox('paint', w, w.L - 3.4, w.L - .2, lv + r * fh - .1, lv + r * fh + 1., 0, 1.7, '#f1efe9', 'fudlr') for r in (1, 2, 3)]
    w = near(slab, ll(30, 1300)); u = along(w, ll(38, 1290)); door(w, u, lv, 9., 3.)                                                   # 현관과 굽은 처마
    A_ = np.linspace(0, pi, 15); C2 = Polygon([w(u - 9 * cos(a), 0, .2 + 7.2 * sin(a) ** .8)[::2] for a in A_]); prism(C2, lv + 3.15, lv + 3.75, '#f3f1ec', 'paint', None, None, True); [prism(obox(*w(u + s, 0, 5.2)[::2], .9, .9, -.26), lv - 1, lv + 3.15, '#efece4') for s in (-4.2, 4.2)]
    prism(Polygon([w(u - 7, 0, .0)[::2], w(u - 7, 0, 5.8)[::2], w(u + 7, 0, 5.8)[::2], w(u + 7, 0, 0)[::2]]), lv - 1.2, lv, '#c9c2b5', 'paint', 'pv_g', '#ffffff')
pts_ = Y.pts

@reg('예수회공동체', '예수회공동체', 3)
def f():                                                     # 황토색 벽 + 흰 세로 살, 본관 쪽은 갈색 벽돌 경당과 십자가
    g = B['공동체']; lv = tf(*ll(130, 1690)) + .2; fh = 3.3; xc = ll(255, 0)[0]; ch = max(geoms(g.intersection(Y.sbox(-500, -500, xc, 500))), key=lambda q: q.area); g2 = max(geoms(g.intersection(Y.sbox(xc, -500, 500, 500))), key=lambda q: q.area)
    def st(w):
        if w.L > 9: return G_('cream', fh, 3.2, 1.9, 1.5, col='#d8b887', rv='#efe6d2', nv=2)
        return P_('cream', fh, '#d8b887')
    yt = body(g2, lv, 3, fh, st, 'cream', un=3, r='roof_g', pc='#f2efe8')
    for w in edges(g2):
        if w.L > 9 and side(w) in 'wsn': [wbox('paint', w, u, u + .12, yt - 2.6, yt + 1.1, .1, .5, '#f4f2ec', 'flr') for u in np.arange(.5, w.L - .4, .75)]; wbox('paint', w, .3, w.L - .3, yt + .95, yt + 1.2, 0, .6, '#f4f2ec')
    y2 = body(ch, lv, 2, 3.6, lambda w: P_('brick_b', 3.6), 'brick_b', un=0, r='roof_c', pc='#6b4a3e', top=.8)
    w = max([w for w in edges(ch) if side(w) == 'w'], key=lambda w: w.L); u = w.L / 2; wbox('paint', w, u - .1, u + .1, y2 - 4, y2 - .6, .05, .25, '#f6f6f4'); wbox('paint', w, u - .9, u + .9, y2 - 1.9, y2 - 1.7, .05, .25, '#f6f6f4'); door(w, min(w.L - 2.4, u + 2), lv, 3.4, 2.6, can=.6)
    [window(W_(*(np.array(w.a) + w.n * .02, np.array(w.b) + w.n * .02)), .5, 1.3, lv + 1 + i * 1.05, lv + 1.7 + i * 1.05, .0, 1, 0, '#f2f2f0') for i in range(6)]

@reg('베르크만스우정원', '베르크만스 우정원', 7)
def f():                                                     # 밝은 돌판에 네모 창이 흩어진 벽. 북쪽은 기둥 위에 떠 있다
    g = B['우정원']; lv = tf(*ll(-900, 800)) + .2; fh = 3.6; r = random.Random(4)
    def st(w):
        if w.L > 14:
            def a(w, y, n): grid_wall('stone_w', w, y, n, fh, 2.9, 1.5, 1.75, 1., skip=lambda q, i: r.random() < .2, pick=lambda q, i: (r.choice((.62, 1, 1, 1.1)), r.choice((.72, 1, 1)), r.uniform(-.35, .35)), rv='#e9eae8', fr='#dfe3e5', rec=.3, gc='#4c86ae'); return 1
            return a
        return G_('stone_w', fh, 3.1, 1.3, 1.6, 1., gc='#4c86ae', rec=.3)
    yt = body(g, lv, 7, fh, st, 'stone_w', r='roof_gr', un=0, pc='#e3e4e2', top=.3); q = g.buffer(-3.2); b = q.centroid
    so = q.intersection(obox(*ll(-900, 490), 17, 14, -.27)); flat('solar', so, yt + .9); [prism(obox(b.x + dx, b.y + dz, 5.5, 4, -.27), yt, yt + 2.6, '#cfd1cf', 'conc_g', 'roof_c', '#ffffff') for dx, dz in ((1, -9), (-1, -2))]
    w = near(g, ll(-1000, 790)); door(w, w.L / 2, lv, 8, 3., can=1.5)

@reg('게페르트남덕우경제관', '게페르트남덕우경제관', 7)
def f():                                                     # 짙은 돌 기단(동쪽 끝이 둥글다) + 가로 살 띠 + 흰 상부
    g = B['남덕우']; lv = tf(*ll(-60, 340)) + .15; fh = 3.6; base = g; P = ll(-60, 325), ll(-88, 500); up = Polygon([ll(-497, 236), ll(95, 352), ll(60, 528), ll(-555, 405)])
    def bs(w, y, n):
        rows = n; k = int((w.L - .8) // 2.5); wq('stone_g', w, 0, w.L, y + rows * 4.4, y + rows * 4.4 + .01)
        grid_wall('stone_g', w, y, rows, 4.4, 2.5, 1.05, 3.3, .55, .5, rec=.45, rv='#5d5c56', fr='#33383b', gc='#3d5663', nh=1); return 1
    for w in edges(base):
        e = emin(w); wq('stone_g', w, 0, w.L, e - 1.5, lv); (bs(w, lv, 2) if w.L > 3 else wq('stone_g', w, 0, w.L, lv, lv + 8.8)); wbox('louv', w, 0, w.L, lv + 8.8, lv + 10.4, -.3, .25); wq('stone_g', w, 0, w.L, lv + 10.4, lv + 12.4)
    yb = lv + 11.4; roof(base, yb, 'roof_gr', 1., '#8a8982', .3, 'paint'); e2 = Point(ll(165, 455)).buffer(7.); flat('pv_r', e2.intersection(base.buffer(-1)), yb + .05)
    P2 = [p for p in np.array(base.exterior.coords)]; rail([(x, yb + 1, z) for x, z in list(base.buffer(-.15).exterior.coords)[::1]], .6, '#c9cfd2', 3, 1)
    r = random.Random(8)
    def st(w, y, n): grid_wall('conc', w, y, n, fh, 2.6, 1.15, 1.9, .85, .9, rec=.5, rv='#f0f0ee', fr='#3c4a52', gc='#4b7088', pick=lambda q, i: (1, 1, ((q * 7 + i * 3) % 5 - 2) * .22), skip=lambda q, i: (q * 5 + i * 11) % 13 == 0); return 1
    for w in edges(up): st(w, yb, 5)
    yt = yb + 5 * fh; roof(up, yt, 'roof_gr', 1.1, '#eeeeec'); c = up.buffer(-2); flat('solar', c.intersection(Polygon([ll(-540, 300), ll(-60, 395), ll(-88, 500), ll(-600, 400)])), yt + 1.); prism(obox(*ll(-160, 385), 9, 5, -.26), yt, yt + 2.8, '#d9dad7', 'conc_g', 'roof_c', '#ffffff')
    w = near(base, ll(-100, 308)); door(w, w.L * .55, lv, 7, 3.2)

@reg('체육관', '서강대 체육관', 4)
def f():                                                     # 북쪽(학교 안) 얼굴은 흰 벽 세 줄 창 + 필로티, 큰 갈색 지붕
    g = B['체육관']; lv = tf(*ll(-900, 260)) + .15; fh = 3.9
    def st(w):
        if side(w) == 'n' and w.L > 8:
            def a(w, y, n):
                n0 = n - 4; wq('stone_g', w, 0, w.L, y, y + (n0 + 1) * fh - .2, -3.5); [wbox('conc', w, u - .4, u + .4, y, y + (n0 + 1) * fh, -1.2, 0) for u in np.linspace(1.2, w.L - 1.2, max(3, round(w.L / 7)))]; yy = y + (n0 + 1) * fh; quad('paint', w(0, yy, -3.5), w(w.L, yy, -3.5), w(w.L, yy, 0), w(0, yy, 0), '#d8d6d0')
                grid_wall('conc', w, yy, 3, fh, 2.5, 1.5, 1.5, 1.2, rec=.35, rv='#f4f3ef', gc='#35576b'); return 1
            return a
        return G_('brick_b', fh, 5., 2.2, 1.2, 2.1, skip=lambda q, i: q % 2 == 0) if w.L > 10 else P_('brick_b', fh)
    yt = body(g, lv, 4, fh, st, 'brick_b', r='roof_d', ph=1.2, pc='#8d7a6d', un=0); [cyl(*q, yt, yt + .7, .7, .7, 8, '#57504a') for q in [(-170 + i * 9 + j * 2.4, 95 + j * 9 - i * 2.4) for i in range(-2, 3) for j in range(4)] if g.buffer(-3).contains(Point(q))]

@reg('아루페관', '아루페관', 11)
def f():                                                     # 백범로 쪽: 아래 세 층 유리벽(1층 은행), 위는 붉은 벽돌
    g = B['아루페']; lv = tf(*ll(-1330, 20)) + .1; fh = 3.5; r = []
    def st(w):
        def a(w, y, n):
            k = n - 8; (curtain('cw_teal', w, y, y + k * fh, 2.2, hb=1.75) if w.L > 5 else wq('stone_w', w, 0, w.L, y, y + k * fh))
            if w.L > 20: u = w.L * .5; wq('brick_r', w, 0, 0, 0, 0); a2, b2 = W_(w.a, w.a + w.t * (u - 3)), W_(w.a + w.t * (u + 3), w.b); [grid_wall('brick_r', q, y + k * fh, 8, fh, 2.9, 1.7, 1.7, .95, sillbar='#d8cfc4', rv='#c9b5a8', gc='#3f5d6c') for q in (a2, b2)]; curtain('cw_blue', W_(w.a + w.t * (u - 3), w.a + w.t * (u + 3)), y + k * fh, y + n * fh + 2, 1.5)
            else: grid_wall('brick_r', w, y + k * fh, 8, fh, 3., 1.5, 1.6, .95, sillbar='#d8cfc4', rv='#c9b5a8')
            return 1
        return a
    yt = body(g, lv, 11, fh, st, 'brick_r', ph=1.3, pc='#a5523c', un=5); w = max([w for w in edges(g) if side(w) == 'w'], key=lambda w: w.L)
    door(w, w.L * .62, lv, 5, 3., can=1.); SIGNS.append(('은행', w, w.L * .62, lv + 3.1, 11, .9)); wbox('paint', w, w.L * .62 - 6, w.L * .62 + 6, lv + 3.05, lv + 4.2, .1, .5, '#1f5fa8')

@reg('김대건관', '김대건관', 5)
def f():                                                     # 분홍빛 벽돌, 둥근 계단탑, 초록 지붕
    g = B['김대건']; lv = tf(*ll(-60, 200)) + .2; fh = 3.5
    yt = body(g, lv, 5, fh, lambda w: G_('brick_p', fh, 3.1, 1.9, 1.5, 1., sillbar='#d9cdbf', rv='#cbb5a8', fr='#eceae4') if w.L > 6 else P_('brick_p', fh), 'brick_p', r='roof_g', pc='#d8c8ba', un=4, seed=9)
    prism(obox(*ll(-200, 70), 30, 1.2, -.24), yt, yt + 1.1, '#8fc2ad'); prism(obox(*ll(-150, 90), 3.4, 3.4, -.24), yt, yt + 3.2, '#d8c8ba', 'brick_p', 'roof_g', '#ffffff'); w = near(g, ll(-250, 115)); door(w, w.L * .5, lv, 6, 2.8, can=1.2)
    wl = LineString([ll(-470, 92), ll(-60, 172)]).buffer(.15, cap_style=2); walls('brick_p', wl.buffer(0), lv - 1, lv + .1)

@reg('리치과학관', '리치과학관', 9)
def f():                                                     # 청록 유리벽 몸통, 동·서 끝과 옥상은 분홍 갈색
    g = B['리치과학']; lv = tf(*ll(1150, -20)) + .3; fh = 3.7
    def st(w):
        if w.L > 20 and side(w) == 'n': return C_('cw_teal', fh, fin=3.6, hb=fh, fc='#dfe5e6')
        if w.L > 20: return R_('stone_w', fh, 1.9, .95, 1.5, pier=7.2, pc='#d9dad8')
        return G_('brick_p', fh, 3.2, 1.5, 1.5, 1.) if w.L > 7 else P_('brick_p', fh)
    yt = body(g, lv, 9, fh, st, 'brick_p', un=8, seed=12, pc='#c9a594'); c = g.centroid; up = obox(c.x - 2, c.y, 26, 9, -.24); block(up, yt, 4.2, 'brick_p'); units(up, yt + 4.2, 3, 2)
    w = max([w for w in edges(g) if side(w) == 'n'], key=lambda w: w.L); u = w.L * .3; wq('brick_p', W_(w(u - 4, 0, .3)[::2], w(u + 4, 0, .3)[::2]), 0, 8, lv, yt + 1.2); [wbox('brick_p', w, u + s * 4 - .01, u + s * 4 + .01, lv, yt + 1.2, 0, .3) for s in (-1, 1)]; door(W_(w(u - 4, 0, .3)[::2], w(u + 4, 0, .3)[::2]), 4, lv, 6, 3., can=.5)

@reg('아담샬관', '아담샬관', 7)
def f():                                                     # 갈색 벽돌 여섯 줄 창, 높은 계단 입구, 분홍 기둥
    g = B['아담샬']; lv = tf(*ll(1690, 90)) + 1.6; fh = 3.5
    yt = body(g, lv, 7, fh, lambda w: G_('brick_b', fh, 3.5, 2.5, 1.55, 1.05, sillbar='#d3c9bd', rv='#b39a8b', fr='#eff0ee', nv=3, gc='#3f7f9c') if w.L > 6 else P_('brick_b', fh), 'brick_b', un=6, seed=21, pc='#b98a72')
    w = near(g, ll(1690, 66)); u = along(w, ll(1700, 66)); [wbox('brick_p', w, a, a + 1.6, lv, yt + .8, 0, .7) for a in (w.L - 2.2, .4)]; door(w, u, lv, 6.5, 2.9, can=.8); wbox('paint', w, u - 3.4, u + 3.4, lv + 3.2, lv + 4., 0, 2.3, '#f2f2f0'); SIGNS.append(('AS', w, u, lv + 3.3, 6, .5))
    p0, p1 = w(u, 0, 5.2)[::2], w(u, 0, 2.4)[::2]; gr = tf(*p0); T = Polygon([w(u - 5, 0, 0)[::2], w(u - 5, 0, 5.2)[::2], w(u + 5, 0, 5.2)[::2], w(u + 5, 0, 0)[::2]]); steps(T, p0, p1, gr, lv, 'conc_g')

@reg('리치별관', '리치별관', 5)
def f():                                                     # 흰 판과 적갈색 띠가 번갈아, 초록 옥상
    g = B['리치별']; lv = tf(*ll(2150, 290)) + .2; fh = 3.6
    def st(w):
        if w.L < 5: return P_('terra', fh)
        def a(w, y, n):
            for q in range(n):
                yb = y + q * fh; wq('terra', w, 0, w.L, yb, yb + .95); wq('terra', w, 0, w.L, yb + 2.75, yb + fh); k = max(2, round(w.L / 7)); s = w.L / k
                for i in range(k): u = i * s; wq('paint', w, u, u + s * .55, yb + .95, yb + 2.75, 0, '#f1f0ec'); window(w, u + s * .55, u + s, yb + .95, yb + 2.75, .25, 3, 1, '#d9dcdc', '#d8d5cf')
            return 1
        return a
    yt = body(g, lv, 5, fh, st, 'terra', r='roof_g', pc='#b5654a', un=3, seed=4); [bar(A(*ll(1930 + i * 8, 215)[:1], yt, ll(1930, 215)[1]), A(ll(1930 + i * 8, 215)[0], yt + 5, ll(1930, 215)[1]), .1, '#8e9396') for i in range(4)]
    w = near(g, ll(1960, 255)); door(w, w.L * .5, lv, 4, 2.7, can=.6)

@reg('포스코프란치스코관', '포스코프란치스코관', 7)
def f():                                                     # 은빛 판 + 세로 파란 창, 가운데 검은 가로 살 띠, 옥상 나무
    g = B['포스코']; lv = tf(*ll(2630, 385)) + .2; fh = 3.8
    def st(w):
        if w.L < 3.5: return P_('panel_w', fh)
        def a(w, y, n):
            e = n - 7
            for lo, hi in ((0, e + 3), (e + 4, n)): grid_wall('panel_w', w, y + lo * fh, hi - lo, fh, 2.3, .85, 2.9, .45, .6, rec=.3, rv='#b9c0c5', fr='#5b666d', gc='#3b7199', nh=1)
            wbox('louv', w, 0, w.L, y + (e + 3) * fh, y + (e + 4) * fh, -.01, .2); return 1
        return a
    yt = body(g, lv, 7, fh, st, 'panel_w', r='roof_gr', pc='#cfd4d8', un=2); q = g.buffer(-3); r = random.Random(5); b = q.bounds; k = 0
    for _ in range(90):
        x, z = r.uniform(b[0], b[2]), r.uniform(b[1], b[3])
        if k < 5 and q.contains(Point(x, z)): tree5(x, z, 'round', .5, yt); k += 1
    w = near(g, ll(2660, 378)); door(w, w.L * .5, lv, 5, 3., can=.8)

@reg('정하상관', '정하상관', 9)
def f():                                                     # 파란 유리벽, 1층은 안으로 들어간 현관과 넓은 돌마당
    g = B['정하상']; lv = tf(*ll(2960, 440)) + .15; fh = 3.9; q = g.buffer(-3.2, join_style=2); yb = lv + 4.2
    for w in edges(q): wq('stone_g', w, 0, w.L, emin(w) - 2, lv); (curtain('cw_dark', w, lv, yb, 2.2) if side(w) in 'nw' else wq('stone_w', w, 0, w.L, lv, yb))
    flat('paint', g, yb, '#5a5d5e', False)
    for w in edges(g):
        if side(w) == 'n': curtain('cw_blue', w, yb + .9, yb + 8 * fh, 4.2, hb=fh, fc='#54646e', fd=.3)
        elif side(w) == 's': ribbon('panel_w', w, yb + .9, 8, fh - .11, 2., .9, 1.5, pier=6, pc='#cfd4d8')
        else: grid_wall('panel_w', w, yb + .9, 8, fh - .11, 3.2, 1.2, 2.3, .8, rec=.25, gc='#3b7199')
        wbox('stone_w', w, 0, w.L, yb - .1, yb + .9, 0, .25); k = max(2, round(w.L / 9)); [prism(obox(*w(u, 0, -.6)[::2], .9, .9, -.26), min(lv, emin(w)) - 1.5, yb, '#3a3d3f', 'stone_g') for u in np.linspace(.8, w.L - .8, k)]
    yt = yb + 8 * fh + .05; roof(g, yt, 'roof_c', 1.2, '#dfe2e4'); [wbox('paint', w, .0, w.L, yt + 3.2, yt + 3.7, -.5, 0, '#dfe2e4') for w in edges(g)]; [prism(obox(x, z, .5, .5, -.26), yt, yt + 3.2, '#dfe2e4') for w in edges(g) for u in np.linspace(.4, w.L - .4, max(2, round(w.L / 6))) for x, z in [w(u, 0, -.3)[::2]]]; units(g, yt, 6, 31)
    w = [w for w in edges(q) if side(w) == 'n'][0]; door(w, w.L * .5, lv, 9, 3.2)

@reg('떼이야르관', '떼이야르관', 9)
def f():                                                     # 갈색·회색 돌판과 좁은 창, 가운데 유리, 동남쪽은 둥근 가로 살 유리
    g = B['떼이야르']; lv = tf(*ll(3330, 716)) + .15; fh = 3.9; r = random.Random(14)
    def rnd(w, y, n):
        grid_wall('stone_n', w, y, n, fh, 1.6, .5, 2.2, .7, .6, rec=.2, rv='#7d756b', fr='#4b5358', gc='#3b7199', skip=lambda q, i: r.random() < .55); [wq('conc_g', w, u, u + .5, y + q * fh + s, y + q * fh + s + 2., .02, '#d9d6cf') for q in range(n) for u in np.arange(.4, w.L - 1, 1.6) for s in [r.uniform(0, 1.6)] if r.random() < .3]; return 1
    def st(w):
        c = (w.a + w.b) / 2; x, z = c
        if side(w) == 'n' and w.L > 14:
            def a(w, y, n): a_, b_ = w.L * .32, w.L * .78; rnd(W_(w.a, w.a + w.t * a_), y, n); rnd(W_(w.a + w.t * b_, w.b), y, n); curtain('cw_blue', W_(w.a + w.t * a_, w.a + w.t * b_), y, y + n * fh, 3, hb=fh, fc='#39454c', d=-.4); return 1
            return a
        if side(w) == 'w' and w.L > 14:
            def a(w, y, n): curtain('cw_blue', w, y, y + n * fh, 3., hb=fh, fc='#39454c'); wbox('louv', w, w.L * .1, w.L * .35, y + (n - 3) * fh, y + (n - 2) * fh, 0, .1); return 1
            return a
        if side(w) in 'es' and x > ll(3480, 0)[0]:
            def a(w, y, n): wq('cw_blue', w, 0, w.L, y, y + n * fh); [wbox('steel', w, 0, w.L, yy, yy + .09, 0, .28, '#aebcc6', 'fu') for yy in np.arange(y + 4.2, y + n * fh, 1.05)]; return 1
            return a
        return rnd if w.L > 3 else P_('stone_n', fh)
    yt = body(g, lv, 9, fh, st, 'stone_n', un=8, seed=17, pc='#8d857a', top=.4); w = near(g, ll(3470, 742)); door(w, w.L * .5, lv, 7, 3.1, can=1, cc='#4a4f52')

def dorm(g, lv, n, face, name):                              # 곤자가 국제학사: 흰·아이보리 벽 + 가운데 파란 유리, 아래 두 층은 유리
    fh = 3.15
    def st(w):
        def a(w, y, k):
            e = k - n
            if side(w) in 'es' and w.L > 6: curtain('cw_blue', w, y, y + (e + 2) * fh, 1.8, d=-.6, hb=fh); wbox('conc_g', w, 0, .5, y, y + (e + 2) * fh, -.6, 0, '#b59a80'); wbox('conc_g', w, w.L - .5, w.L, y, y + (e + 2) * fh, -.6, 0, '#b59a80'); wbox('conc_g', w, 0, w.L, y + (e + 2) * fh - .4, y + (e + 2) * fh, -.6, .1, '#b59a80')
            else: grid_wall('stone_g', w, y, e + 2, fh, 3.4, 1.6, 1.5, .9, rv='#99978f')
            yy = y + (e + 2) * fh; m = w.L * .5; c = '#ffffff'
            if w.L > 20: [grid_wall('cream', q, yy, n - 2, fh, 2.9, 1.5, 1.35, 1., rv='#f4efe0', gc='#3c7fa6', col=c, sillbar='#f6f2e6') for q in (W_(w.a, w.a + w.t * (m - 2.6)), W_(w.a + w.t * (m + 2.6), w.b))]; curtain('cw_blue', W_(w.a + w.t * (m - 2.6), w.a + w.t * (m + 2.6)), yy, yy + (n - 2) * fh + 1, 1.3, hb=fh)
            else: grid_wall('cream', w, yy, n - 2, fh, 2.9, 1.5, 1.35, 1., rv='#f4efe0', gc='#3c7fa6', sillbar='#f6f2e6')
            return 1
        return a
    yt = body(g, lv, n, fh, st, 'cream', un=3, pc='#efe7d2', top=.2); ov = g.buffer(.9, join_style=2).difference(g.buffer(-1.4, join_style=2)); flat('paint', ov, yt + 2.7, '#e8ecee'); flat('paint', ov, yt + 2.4, '#cfd4d6', False); walls('paint', ov, yt + 2.4, yt + 2.7, '#e8ecee')
    [prism(obox(*w(u, 0, -.5)[::2], .25, .25), yt, yt + 2.5, '#d5dadc') for w in edges(g) for u in np.linspace(.5, w.L - .5, max(2, round(w.L / 4)))]; return yt
@reg('곤자가국제학사A동', '곤자가 국제학사 A동', 12)
def f(): g = B['기숙사A']; lv = tf(*ll(3800, 860)) + .2; dorm(g, lv, 12, 's', ''); w = near(g, ll(3790, 876)); door(w, w.L * .5, lv, 4, 2.7)
@reg('곤자가국제학사B동', '곤자가 국제학사', 12)
def f():
    g = B['곤자가']; lv = tf(*ll(4080, 1330)) + .2; yt = dorm(g, lv, 12, 'e', ''); w = max([w for w in edges(g) if side(w) == 'e'], key=lambda w: w.L); label(w, '곤자가 국제학사', w.L * .5, yt - 2.2, 1.5, '#b3282d', .1, .12, side='#7c1b1f', m='red'); w = near(g, ll(3900, 1120)); door(w, w.L / 2, lv, 4, 2.7)

@reg('하비에르관', '하비에르관', 5)
def f():                                                     # 흰 틀 안에 적갈색 판과 창이 번갈아(동쪽), 서쪽은 적갈색 판 + 짙은 금속 지붕층
    g = B['하비에르']; lv = tf(*ll(3200, 1400)) + .3; fh = 3.6; cut = Polygon([ll(3120, 1000), ll(3200, 1700), ll(3800, 1700), ll(3800, 1000)]); e_ = max(geoms(g.intersection(cut)), key=lambda q: q.area); w_ = max(geoms(g.difference(cut)), key=lambda q: q.area)
    def frame(w, y, n):
        k0 = n - 5; wq('conc', w, 0, w.L, y, y + k0 * fh); y += k0 * fh; (curtain('cw_dark', w, y, y + fh - .5, 2.4) if side(w) == 's' else grid_wall('conc', w, y, 1, fh - .5, 3., 1.5, 1.5, .9)); wq('terra', w, 0, w.L, y + fh - .5, y + fh); k = max(1, round(w.L / 1.75)); s = w.L / k
        for r in range(4):
            yb = y + (r + 1) * fh; wq('conc', w, 0, w.L, yb, yb + .65); wq('conc', w, 0, w.L, yb + 2.95, yb + fh); u = 0
            for i in range(k):
                a, b = i * s + .2, (i + 1) * s - .2; wq('conc', w, u, a, yb + .65, yb + 2.95); u = b
                if (i + r) % 2: window(w, a, b, yb + .65, yb + 2.95, .4, 1, 1, '#5b6468', '#f1efe9')
                else: window(w, a, b, yb + .65, yb + 2.95, .18, 1, 0, '#a4583f', '#f1efe9', gm='terra', fw=0)
            wq('conc', w, u, w.L, yb + .65, yb + 2.95)
        return 1
    yt = body(e_, lv, 5, fh, lambda w: frame if w.L > 5 else P_('conc', fh), 'conc', un=3, pc='#efece5')
    lw = tf(*ll(2700, 1300)) + .3; lw = min(lw, lv)
    def rb(w, y, n): grid_wall('terra', w, y, n - 1, fh, 4.4, 2.3, 1.5, 1., rv='#8f4d38', fr='#2e3336', gc='#3d5663'); wbox('zinc', w, 0, w.L, y + (n - 1) * fh, y + n * fh + .8, -.01, .35); return 1
    y2 = body(w_, lw, 5, fh, lambda w: rb if w.L > 5 else P_('terra', fh), 'terra', un=2, r='roof_d', pc='#5a6065', top=.8); w = near(e_, ll(3300, 1478)); door(w, w.L * .35, lv, 5, 2.8, can=1.2)

@reg('다산관', '다산관', 6)
def f():                                                     # 갈색 벽돌 여섯 층, 서쪽 끝 흰 굽이 계단, 뾰족 아치가 뚫린 현관탑
    g = B['다산']; lv = tf(*ll(2960, 1880)) + .3; fh = 3.5; P = pts_(Y.O.B['다산']); main = Polygon([P[0], P[1], P[2], P[13], P[14]]) if 0 else None
    tw = Polygon([ll(3245, 1842), ll(3319, 1752), ll(3526, 1846), ll(3445, 1959)]); m_ = max(geoms(g.difference(tw.buffer(.02))), key=lambda q: q.area); lv2 = max(lv, tf(*ll(3240, 1900)) + 1.5)
    yt = body(m_, lv2, 6, fh, lambda w: G_('brick_b', fh, 3.1, 1.9, 1.5, 1., sillbar='#a6735f', rv='#93614f', fr='#e9ebea', gc='#45606d') if w.L > 6 else P_('brick_b', fh), 'brick_b', base='brick_b', un=8, seed=7, pc='#935f4c')
    for w in edges(tw):                                      # 현관탑: 창 적은 벽 + 뾰족 아치
        e = emin(w); H_ = lv2 + 7 * fh + 1.5; u = w.L / 2; aw, ay, at = 2.5, lv2 + 3.6, lv2 + 7.6; wq('brick_b', w, 0, w.L, e - 1.5, lv2)
        wq('brick_b', w, 0, u - aw, lv2, H_); wq('brick_b', w, u + aw, w.L, lv2, H_); wq('brick_b', w, u - aw, u + aw, at, H_); uv = lambda q: [(a / 2., -b / 2.) for a, b in q]
        for s in (-1, 1): q = [(u + s * aw, ay), (u, at), (u + s * aw, at)]; q = q if s > 0 else q[::-1]; tri('brick_b', *[w(a, b) for a, b in q], uv=uv(q))
        q = [(u - aw, lv2), (u + aw, lv2), (u + aw, ay), (u, at), (u - aw, ay)]
        for a, b in zip(q, q[1:] + q[:1]): quad('brick_b', w(*a), w(*b), w(*b, -1.4), w(*a, -1.4), '#b08a7a')
        wq('cw_dark', w, u - aw, u + aw, lv2, at, -1.4)
        if side(w) in 'es': [window(w, u + s - .9, u + s + .9, lv2 + 8.6 + r * fh, lv2 + 10.1 + r * fh, .2, 2, 0) for r in range(4) for s in (-3.6, 0, 3.6)] if w.L > 13 else None
        if side(w) in 'ws' and w.L > 8: C = [(u + .0, H_ - 7.2), (u + 1.9, H_ - 5.6), (u + 1.9, H_ - 3.2), (u - 1.9, H_ - 3.2), (u - 1.9, H_ - 5.6)]; [bar(A(*w(*a, .05)), A(*w(*b, .05)), .16, '#6d4438') for a, b in zip(C, C[1:] + C[:1])]
    roof(tw, lv2 + 7 * fh + 1.5, 'roof_c', .8, '#935f4c')
    w = min([w for w in edges(m_) if w.L > 8], key=lambda w: w.a[0] + w.b[0]); u = w.L * .5           # 흰 굽이 계단
    for k in range(13): y = lv2 - .2 + k * 1.75; s = 1 if k % 2 else -1; wb = W_(w(u - 4, 0, .0)[::2], w(u + 4, 0, .0)[::2]); [quad('paint', A(*wb(4 - s * 4, y, d)), A(*wb(4 + s * 4, y, d)), A(*wb(4 + s * 4, y + 1.1, d)), A(*wb(4 - s * 4, y + 1.1, d)), '#f2f0eb') if s > 0 else quad('paint', A(*wb(0, y, d)), A(*wb(8, y, d)), A(*wb(8, y + 1.1, d)), A(*wb(0, y + 1.1, d)), '#f2f0eb') for d in (3.2,)]; prism(Polygon([wb(4 + s * 4, 0, .1)[::2], wb(4 + s * 4, 0, 3.2)[::2]] + [wb(4 + s * (4 + 1.9 * sin(a)), 0, 1.65 + 1.55 * cos(a))[::2] for a in np.linspace(0, pi, 7)]).buffer(0), y, y + 1.1, '#f4f2ed'); prism(Polygon([wb(0, 0, .1)[::2], wb(8, 0, .1)[::2], wb(8, 0, 3.15)[::2], wb(0, 0, 3.15)[::2]]), y - .12, y + .05, '#dedbd3', 'paint', None, None, True)
    w = near(m_, ll(3000, 1875)); door(w, max(3, w.L - 5), lv2, 4.4, 2.8, can=.6)
    o = max(geoms(tw.buffer(4.5, join_style=2).difference(g.buffer(.02)).intersection(Y.DPLZ.buffer(6))), key=lambda q: q.area); a, b_ = np.array(ll(3150, 1925)), np.array(tw.centroid.coords[0]); t = (b_ - a) / np.hypot(*(b_ - a)); p1 = b_ - t * 10.3; p0 = p1 - t * 4.4; gr = tf(*p0)      # 현관 앞 벽돌 계단과 단
    cut = lambda s0, s1: Polygon([tuple(b_ + t * s + np.array((-t[1], t[0])) * k) for s, k in ((s0, -8), (s1, -8), (s1, 8), (s0, 8))]); pf = cut(-10.3, 0).difference(g); flat('pv_r', pf, lv2); walls('brick_b', pf, gr - 2, lv2); steps(cut(-14.7, -10.3).difference(g), p0, p1, gr, lv2, 'brick_b')

def lib_wall(fh, up=2, lo='tile_c'):                         # 로욜라도서관: 튀어나온 윗층 + 세로살 창, 아래는 낮은 창
    def a(w, y, n):
        k = n - up; (ribbon(lo, w, y, k, fh, 1.3, 1.3, 1.2, rec=.3, fr='#4a4f52') if w.L > 5 else wq(lo, w, 0, w.L, y, y + k * fh)); yy = y + k * fh; d = 1.5; s = max(1, round(w.L / 7.))
        w2 = W_(w.a + w.n * d, w.b + w.n * d); wbox('conc', w, 0, w.L, yy - .4, yy + 1.2, 0, d, faces='fdlr'); wq('conc', w2, 0, w2.L, yy + up * fh - .9, yy + up * fh + .8); [wbox('conc', w, q, q + .01, yy, yy + up * fh + .8, 0, d) for q in (0, w.L - .01)]
        for i in range(s):
            u0, u1 = w2.L * i / s, w2.L * (i + 1) / s; wq('conc', w2, u0, u0 + 1.1, yy + 1.2, yy + up * fh - .9); wq('conc', w2, u1 - 1.1, u1, yy + 1.2, yy + up * fh - .9); window(w2, u0 + 1.1, u1 - 1.1, yy + 1.2, yy + up * fh - .9, .6, 3, 1, '#30363a', '#efede7'); wbox('conc', w2, u0 - .0, u0 + .3, yy - .4, yy + up * fh + .8, 0, .45)
        return 1
    return a
@reg('로욜라도서관1관', '로욜라도서관', 3)
def f():
    g = B['도서관1']; lv = tf(*ll(1500, 1350)) + .6; fh = 3.9; yt = body(g, lv, 3, fh, lambda w: lib_wall(fh), 'conc', un=0, r='roof_d', ph=0); ov = g.buffer(1.9, join_style=2); prism(ov, yt + .7, yt + 1.3, '#f1f0ec', 'paint', 'roof_d', '#ffffff', True); c = g.centroid; prism(obox(c.x - 2, c.y, 5, 4), yt + 1.3, yt + 3.6, '#8fc2ad', 'conc_g', 'roof_g', '#ffffff')
    w = near(g, ll(1235, 1480)); wd = near(g, ll(1240, 1522)); door(near(g, ll(1420, 1440)), near(g, ll(1420, 1440)).L * .3, lv, 5, 2.7)
@reg('로욜라도서관2관', '로욜라도서관 2관', 3)
def f():
    g = B['도서관2']; lv = tf(*ll(2500, 1640)) + .3; fh = 3.9; yt = body(g, lv, 3, fh, lambda w: lib_wall(fh), 'conc', un=0, r='roof_d', ph=0); prism(g.buffer(1.9, join_style=2), yt + .7, yt + 1.2, '#f1f0ec', 'paint', 'roof_d', '#ffffff', True); c = g.centroid; prism(obox(c.x, c.y, 8, 13, .55), yt + 1.2, yt + 3.6, '#a9c9ba', 'conc_g', 'roof_g', '#ffffff')
    w = near(g, ll(2440, 1626)); [wbox('red', w, u, u + 3.4, lv + 2.75, lv + 2.95, 0, 1.6, '#c8453f') for u in np.arange(2, w.L - 5, 5.2)]; door(w, w.L * .5, lv, 4, 2.6)
@reg('로욜라도서관3관', '로욜라도서관 3관', 6)
def f():                                                     # 밝은 돌타일 벽, 초록 지붕
    g = B['도서관3']; lv = tf(*ll(2640, 2100)) + .3; fh = 3.6; yt = body(g, lv, 6, fh, lambda w: R_('stone_b', fh, 1.5, 1.1, 1.3, rec=.25) if w.L > 14 else (G_('stone_b', fh, 2.4, .9, 1.2, 1.2) if w.L > 7 else P_('stone_b', fh)), 'stone_b', un=0, r='roof_g', pc='#d9d3c7'); c = g.centroid; flat('solar', obox(c.x - 5, c.y, 7, 16, .2), yt + .8); cyl(c.x + 4, c.y - 13, yt, yt + 2.5, 3, 3, 14, '#e6dfd2'); w = near(g, ll(2640, 2130)); door(near(g, ll(2590, 2170)), 6, lv, 5, 2.8)

@reg('최양업관', '최양업관', 5)
def f():                                                     # 회백색 격자 틀 + 유리, 초록 옥상
    g = B['최양업']; lv = tf(*ll(2400, 1040)) + .3; fh = 3.5; yt = body(g, lv, 5, fh, lambda w: R_('conc', fh, 2.3, .6, 1.5, rec=.55, fr='#dfe3e4', pier=3.2, pc='#eeeeec', pd=.35) if w.L > 8 else G_('conc', fh, 3, 1.6, 1.9, .8), 'conc', un=0, r='roof_g', pc='#eef0ef'); c = g.centroid; prism(obox(c.x + 8, c.y - 3, 7, 5, -.25), yt, yt + 2.8, '#d9dedb', 'conc', 'roof_g', '#ffffff'); w = near(g, ll(2330, 1020)); door(w, w.L * .5, lv, 4.5, 2.8, can=.8)

@reg('엠마오관', '엠마오관', 2)
def f():                                                     # 잔디 지붕 건물: 북쪽은 길과 같은 높이 잔디, 남쪽은 굽은 흰 벽
    g = B['엠마오']; yt = tf(*ll(880, 1470)) + .1; flat('lawn', g.buffer(-.5), yt); roof(g, yt - .05, 'lawn', .45, '#efeeea', .5)
    for w in edges(g): e = emin(w); wq('conc', w, 0, w.L, e - 1.5, yt); (e < yt - 3.4 and w.L > 1.5) and wq('cw_dark', w, .2, w.L - .2, yt - 3.1, yt - .9, .03)
    h = obox(*ll(1110, 1395), 7, 6, .5); prism(h, yt - .1, yt + 3.1, '#dfe2e1', 'conc_g', 'roof_c', '#ffffff'); w = near(h, ll(1200, 1480)); door(w, w.L / 2, yt, 1.4, 2.1); iv = near(h, ll(1000, 1380)); wq('ivy', iv, 0, iv.L, yt, yt + 3.1, .05)
    for p, q in ((ll(690, 1335), ll(775, 1349)), (ll(1215, 1420), ll(1135, 1405))): c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); flat('clear', obox(*c, 7, 5, -.3), yt + 2.6, '#bfe0e8'); [bar(A(c[0] + a, yt - 3, c[1] + b), A(c[0] + a, yt + 2.6, c[1] + b), .12, '#cdd3d5') for a, b in ((-3, -2), (3, -2), (3, 2), (-3, 2))]

@reg('성이냐시오관', '성이냐시오관', 3)
def f():                                                     # 붉은 벽돌 팔각 지붕 두 채, 담쟁이, 흰 철골 지붕, 벽돌 종탑
    for k, (g, c, r, y) in enumerate(((Y.CH1, (-101, -145.5), 12.5, Y.CHY), (Y.CH2, (-71.5, -106.5), 13., Y.YDY + 2.6))):
        fh = 3.5; m = 'brick_r' if k == 0 else 'brick_b'; n = 2 if k == 0 else 3; h = y + n * fh + .6
        for w in edges(g):
            e = emin(w); wq(m, w, 0, w.L, min(e, y) - 1.5, y)
            if w.L > 6: grid_wall(m, w, y, n, fh, 3.4, 1.5, 1.5, 1.1, rv='#a86d58', top=.6)
            else: wq(m, w, 0, w.L, y, h)
            if k and side(w) in 'sw': wq('ivy', w, 0, w.L, h - 3.4, h + .7, .12); wq('ivy', w, w.L * .55, w.L, y, h - 3.3, .1)
        roof(g, h, 'roof_g', .7, '#8a5c4c' if k == 0 else '#6b4a3e', .3); O_ = [(c[0] + r * cos(a), c[1] + r * sin(a)) for a in np.arange(8) * pi / 4 + pi / 8]; O_ = Polygon(O_).intersection(g.buffer(1.2)); q = list(shapely.geometry.polygon.orient(O_).exterior.coords); prism(O_, h, h + 1.5, '#8a5c4c', m)
        for a, b in zip(q, q[1:]): A1, B1, T = A(a[0], h + 1.5, a[1]), A(b[0], h + 1.5, b[1]), A(c[0], h + 5., c[1]); tri('tile_br', B1, A1, T, uv=((0, 0), (dist(a, b) / 3.2, 0), (dist(a, b) / 6.4, -r / 3.2)))
    t = Y.BELL; g = obox(*t, 4.4, 4.4, -.2); y0 = tf(*t) - 1; y1 = Y.YDY + 15; walls('brick_r', g, y0, y1 - 5.5); walls('ivy', g.buffer(.15, join_style=2), y1 - 5.6, y1); flat('ivy', g.buffer(.15, join_style=2), y1)             # 종탑 + 십자가
    bar(A(t[0], y1, t[1]), A(t[0], y1 + 2.6, t[1]), .22, '#7d7468'); bar(A(t[0] - .8, y1 + 1.8, t[1]), A(t[0] + .8, y1 + 1.8, t[1]), .2, '#7d7468'); w = [w for w in edges(g) if side(w) == 's'][0]; wbox('paint', w, .7, w.L - .7, y1 - 11, y1 - 1.2, .05, .18, '#f1f3ee'); SIGNS.append(('종탑 걸개', w, w.L / 2, y1 - 11, 3, 9.8))
    e = Y.CH2.centroid; b0, b1 = (t[0] + 1.5, t[1] - 1.8), (t[0] + 6.5, t[1] - 5.5); q = LineString([b0, b1]).buffer(1.1, cap_style=2); yy = y1 - 6.2; walls('clear', q, yy, yy + 2.6, '#cfe3e8'); flat('paint', q, yy, '#cfd3d4'); flat('paint', q, yy, '#b9bdbe', False); flat('paint', q, yy + 2.6, '#e9ecec'); [bar(A(x, yy, z), A(x, yy + 2.6, z), .1, '#f0f2f2') for x, z in list(q.exterior.coords)[:-1]]
    c0 = np.array(Y.CPLZ.centroid.coords[0]); yy = Y.CHY + 4.6; n, s = 5, 2.6                       # 흰 철골 지붕(입체 트러스)
    gp = lambda i, j, k: A(c0[0] - 9 + i * s + (s / 2 if k else 0) + j * .5, yy + k * 1.1 + i * .25, c0[1] - 8 + j * s + (s / 2 if k else 0) - i * .6)
    for i in range(n + 1):
        for j in range(n):
            bar(gp(i, j, 0), gp(i, j + 1, 0), .09, '#f4f5f5')
            if i < n: bar(gp(i, j, 0), gp(i + 1, j, 0), .09, '#f4f5f5'); [bar(gp(i, j, 1), gp(i + a, j + b, 0), .07, '#eceeee', n=3) for a in (0, 1) for b in (0, 1)]; i < n - 1 and bar(gp(i, j, 1), gp(i + 1, j, 1), .08, '#f4f5f5'); j < n - 1 and bar(gp(i, j, 1), gp(i, j + 1, 1), .08, '#f4f5f5')
    [bar(A(p[0], Y.CHY - .5, p[2]), p, .28, '#eef0f0', n=8) for p in (gp(0, 0, 0), gp(n, 0, 0), gp(0, n, 0), gp(n, n, 0))]

@reg('메리홀', '메리홀', 3)
def f():                                                     # 짙은 벽돌 극장, 남쪽 현관은 아이보리 기둥과 처마
    g = B['메리홀']; lv = tf(*ll(-450, 1905)) + .3; c = Polygon([ll(-560, 1890), ll(-335, 1932), ll(-352, 1990), ll(-578, 1950)]); po = max(geoms(g.intersection(c)), key=lambda q: q.area); m_ = max(geoms(g.difference(c)), key=lambda q: q.area); h = 11.5
    for w in edges(m_):
        e = emin(w); wq('brick_d', w, 0, w.L, e - 1.5, lv + h)
        if w.L > 15 and side(w) == 'e': [wbox('paint', w, u, u + .6, e - 1, lv + h, 0, .55, '#e8d4a4', 'flr') for u in np.arange(.5, w.L * .62, 2.9)]; [window(W_(w(0, 0, .03)[::2], w(w.L, 0, .03)[::2]), u + .9, u + 2.6, lv + a, lv + b, .0, 2, 1, '#50463c') for u in np.arange(.5, w.L * .6, 2.9) for a, b in ((1, 3.2), (6.2, 8.6))]
        elif w.L > 15: wbox('paint', w, 0, w.L, lv + 6.2, lv + 7.3, 0, .08, '#dcc893', 'fud')
        wbox('paint', w, 0, w.L, lv + h - .8, lv + h, 0, .15, '#e8d4a4', 'fud')
    roof(m_, lv + h, 'roof_g', .6, '#e8d4a4'); units(m_, lv + h, 5, 3); rail([(x, lv + h + .6, z) for x, z in m_.buffer(-.3).exterior.coords], .9, '#b9bdbe', 4, 2, .04)
    flat('pv_g', po, lv); walls('conc_g', po, emin(edges(po)[0]) - 3, lv); prism(po.buffer(.9, join_style=2), lv + 8.2, lv + 9.3, '#ead7a8', 'paint', 'roof_g', '#ffffff', True)
    for w in edges(po):
        if side(w) in 'swe' and w.L > 4: [prism(obox(*w(u, 0, .2)[::2], .55, .55, -.2), lv, lv + 8.2, '#ead7a8') for u in np.linspace(.3, w.L - .3, max(2, round(w.L / 4.4)))]
    w = near(m_, ll(-460, 1975)); curtain('cw_dark', W_(w(1, 0, .06)[::2], w(w.L - 1, 0, .06)[::2]), lv, lv + 3.4, 1.5); SIGNS.append(('메리홀', w, w.L / 2, lv + 4, 8, 1.2)); p0, p1 = ll(-440, 1880), ll(-447, 1912)

@reg('가브리엘관', '삼성가브리엘관', 7)
def f():                                                     # 적갈색 벽돌, 남쪽은 큰 청록 유리벽
    g = B['가브리엘']; lv = tf(*ll(-950, 1800)) + .8; fh = 3.7
    def st(w):
        if side(w) == 's' and w.L > 8: return C_('cw_teal', fh, fin=3.6, hb=fh, fc='#3c4a50')
        if w.L > 12:
            def a(w, y, n): a_ = 5.; grid_wall('brick_r', W_(w.a + w.t * a_, w.b), y, n, fh, 3.6, 2.2, 1.6, 1., rv='#a86d58', fr='#3a4145', gc='#3a7c98'); curtain('cw_blue', W_(w.a, w.a + w.t * a_), y, y + n * fh, 2.5, hb=fh, fc='#3c4a50'); return 1
            return a
        return P_('brick_r', fh)
    yt = body(g, lv, 7, fh, st, 'brick_r', un=5, seed=6, pc='#9b4a36', r='roof_g'); w = near(g, ll(-1085, 2195)); door(w, w.L * .5, lv + fh, 5, 2.8, can=.8)
@reg('바오로경영관', '금호아시아나바오로경영관', 8)
def f():                                                     # 밝은 돌벽, 북쪽에 키 큰 청록 유리 계단실
    g = B['바오로']; lv = tf(*ll(-1080, 2375)) + .3; fh = 3.6
    def st(w):
        if side(w) == 'n' and w.L > 12:
            def a(w, y, n): q = w.L; k = n - 8; wq('stone_b', w, 0, w.L, y, y + k * fh); y += k * fh; n = 8; grid_wall('stone_b', W_(w.a, w.a + w.t * (q * .5)), y, n, fh, 3.4, 1.5, 1.7, 1., gc='#3f8c98'); s = W_(w.a + w.t * q * .5, w.b); wq('stone_b', s, 0, .8, y, y + n * fh); wq('stone_b', s, s.L * .45, s.L * .62, y, y + n * fh); wq('stone_b', s, s.L - .8, s.L, y, y + n * fh); wq('stone_b', s, 0, s.L, y, y + 2.6, .01); wq('stone_b', s, 0, s.L, y + n * fh - 1.2, y + n * fh, .01); [window(s, a2, b2, y + 2.6, y + n * fh - 1.2, .25, 3, 11, '#4b5b60', '#bdb4a6', gm='cw_teal') for a2, b2 in ((.8, s.L * .45), (s.L * .62, s.L - .8))]; return 1
            return a
        return G_('stone_b', fh, 3.3, 1.7, 1.6, 1., gc='#3f8c98', rv='#bdb4a6') if w.L > 5 else C_('cw_teal', fh)
    yt = body(g, lv, 8, fh, st, 'stone_b', un=4, seed=8, pc='#cfc6b8'); w = near(g, ll(-1050, 2360)); door(w, 4, lv, 3.2, 2.7, can=.6)
@reg('마태오관', '마태오관', 8)
def f():                                                     # 회백색 돌벽 격자창, 동쪽은 청록 띠창
    g = B['마태오']; lv = tf(*ll(-950, 2590)) + .3; fh = 3.5; x0 = ll(-740, 0)[0]
    st = lambda w: (R_('stone_w', fh, 1.9, .95, 1.3, gc='#3f8c98', fr='#50666c') if (w.a[0] + w.b[0]) / 2 > x0 else G_('stone_w', fh, 2.9, 1.6, 1.75, .95, rv='#c2c3c1', gc='#466b73', fr='#3f4a4e')) if w.L > 6 else P_('stone_w', fh)
    yt = body(g, lv, 8, fh, st, 'stone_w', un=5, seed=10, pc='#d4d5d3'); w = near(g, ll(-970, 2610)); u = w.L * .5; door(w, u, lv, 6, 2.8); wbox('paint', w, u - 7, u + 7, lv + 3.1, lv + 4., 0, 2.2, '#3b3f42'); label(W_(w(0, 0, 2.2)[::2], w(w.L, 0, 2.2)[::2]), 'SOGANG BUSINESS SCHOOL', u, lv + 3.35, .42, '#e9e4d6', .03, .05)
@reg('토마스모어관', '토마스모어관', 6)
def f(): g = B['토마스모어']; lv = tf(*ll(-1740, 2010)) + .2; fh = 3.4; yt = body(g, lv, 6, fh, lambda w: G_('stone_b', fh, 3.1, 1.8, 1.6, .95, gc='#466b73') if w.L > 5 else P_('stone_b', fh), 'stone_b', r='wood', un=2, pc='#e5e1d8'); w = near(g, ll(-1700, 2050)); door(w, w.L * .5, lv, 3, 2.6, can=.5)
@reg('곤자가플라자', '곤자가플라자', 1)
def f():                                                     # 지하 상가: 땅 위에는 타원 난간과 지하로 내려가는 입구만 보인다
    a = Y.Ar['타원']; c = a.centroid; o = [(c.x + 17.2 * cos(t) * cos(-.1) - 9.6 * sin(t) * sin(-.1), c.y + 17.2 * cos(t) * sin(-.1) + 9.6 * sin(t) * cos(-.1)) for t in np.linspace(0, 2 * pi, 41)]; E = Polygon(o); yt = max(TF(*np.array(o).T)) + .9; r_ = E.difference(E.buffer(-4.2)); flat('conc', r_, yt); walls('conc', E, yt - 3.5, yt); walls('conc', E.buffer(-4.2), yt - 4.5, yt, out=False); flat('lawn', E.buffer(-4.2), yt - 3.9)
    rail([(x, yt, z) for x, z in E.buffer(-4.1).exterior.coords[::4]] + [(*(lambda p: (p[0], yt, p[1]))(E.buffer(-4.1).exterior.coords[0]),)], 1., '#dfe3e4', 3, 2); q = E.buffer(-4.2); [tree5(q.centroid.x + d, q.centroid.y, 'maple', .6, yt - 3.9) for d in (-4, 4)]
@reg('예수회센터', '예수회센터', 5)
def f():                                                     # 밝은 돌, 둥근 천장 탑
    g = B['예수회센터']; lv = tf(*g.centroid.coords[0]) + .6; fh = 3.5; yt = body(g, lv, 3, fh, lambda w: G_('stone_b', fh, 3.4, 1.3, 1.9, .8) if w.L > 5 else P_('stone_b', fh), 'stone_b', un=2, pc='#d9d3c7'); t = obox(*ll(430, -310), 15, 15, -.2).intersection(g.buffer(4)); block(t, lv - 3, 4 * fh + 4, 'stone_b'); c = t.centroid; y = lv + 4 * fh + 1
    for i, (r0, r1, a, b) in enumerate(((6.2, 5.6, 0, 1.2), (5.6, 4.2, 1.2, 2.4), (4.2, 2.2, 2.4, 3.2), (2.2, .01, 3.2, 3.6))): cyl(c.x, c.y, y + a, y + b, r0, r1, 20, '#b9bfc2', 'steel', i == 3)
@reg('정문', '서강대 정문', 1)
def f():                                                     # 살구빛 돌 정문: 비스듬한 담, 네모 구멍, 경비실, 초록 철문
    g = B['경비초소']; c = np.array(g.centroid.coords[0]); d = np.array(ll(-2155, 1514)) - np.array(ll(-2092, 1436)); d = np.array(ll(-2264, 1640)) - np.array(ll(-2130, 1455)); d /= np.hypot(*d); n = np.array((d[1], -d[0])); y = tf(*c) + .05; b0 = c - d * 4.6
    F = lambda a, h, o: A(b0[0] + d[0] * a - n[0] * o, y + h, b0[1] + d[1] * a - n[1] * o); f2 = lambda a, o: (b0[0] + d[0] * a - n[0] * o, b0[1] + d[1] * a - n[1] * o)
    hut = Polygon([f2(-3.2, -2.1), f2(4.6, -2.1), f2(4.6, 2.1), f2(-3.2, 2.1)]); walls('gate', hut, y - 1, y + 2.9); ov = hut.buffer(.9, join_style=2); prism(ov, y + 2.9, y + 3.2, '#f4f2ec', 'paint', None, None, True)
    q = list(shapely.geometry.polygon.orient(hut.buffer(.5, join_style=2)).exterior.coords)[:-1]; r1, r2 = f2(-.6, 0), f2(2., 0); R1, R2 = A(r1[0], y + 4.5, r1[1]), A(r2[0], y + 4.5, r2[1]); Q = [A(x, y + 3.2, z) for x, z in q]
    for i in range(4):
        a, b = Q[i], Q[(i + 1) % 4]; da, db = [min((R1, R2), key=lambda r: np.hypot(*(r - v)[[0, 2]])) for v in (a, b)]; (tri('tile_br', a, b, da), tri('tile_br', b, a, da)) if da is db else both('tile_br', a, b, db, da)
    for w in edges(hut): w.L > 5 and (wq('cw_dark', w, 1.4, w.L - 1.6, y + 1., y + 2.4, .03), [wbox('paint', w, u, u + .1, y + 1., y + 2.4, .03, .09, '#23282b') for u in np.linspace(1.4, w.L - 1.7, 4)])
    th = 1.1                                                 # 문 담: 낮은 쪽(경비실)에서 높은 쪽(찻길)으로 비스듬히 오른다
    def slab(P2):
        for o, fl in ((-th, 1), (th, 0)):
            V = [F(a, h, o) for a, h in P2]; I = earcut.triangulate_float64(np.array(P2, float), np.array([len(P2)], np.uint32)).reshape(-1, 3)
            for i in I: p = [V[k] for k in i]; uv = [(P2[k][0] / 4.8, -P2[k][1] / 4.8) for k in i]; nn = np.cross(p[1] - p[0], p[2] - p[0]); w_ = nn @ A(-n[0] * o, 0, -n[1] * o) > 0; tri('gate', *(p if w_ else [p[0], p[2], p[1]]), uv=(uv if w_ else [uv[0], uv[2], uv[1]]))
        for (a, h), (b, k) in zip(P2, P2[1:] + P2[:1]): both('gate', F(a, h, -th), F(b, k, -th), F(b, k, th), F(a, h, th), '#efe3d2')
    slab([(4.6, 0), (6.3, 0), (6.3, 2.9), (9.2, 4.4), (9.2, 6.2), (4.6, 3.6)])                      # 사람 다니는 문 위 비스듬한 보
    for a0, a1 in ((9.2, 10.4), (11.7, 12.9), (14.2, 15.2)): slab([(a0, 0), (a1, 0), (a1, 6.2 + (a1 - 9.2) * .22), (a0, 6.2 + (a0 - 9.2) * .22)])
    for a0, a1 in ((10.4, 11.7), (12.9, 14.2)): slab([(a0, 3.1), (a1, 3.1), (a1, 3.9), (a0, 3.9)]); slab([(a0, 5.3), (a1, 5.3), (a1, 6.2 + (a1 - 9.2) * .22), (a0, 6.2 + (a0 - 9.2) * .22)]); slab([(a0, 0), (a1, 0), (a1, .5), (a0, .5)])
    def gatef(a, h, L, ang):                                 # 열어 둔 초록 철문
        p = F(a, 0, th); dd = A(-n[0] * cos(ang) + d[0] * sin(ang), 0, -n[1] * cos(ang) + d[1] * sin(ang)); [bar(p + A(0, k, 0), p + dd * L + A(0, k, 0), .12, '#4fa08b') for k in (.25, h * .5, h)]; [bar(p + dd * t + A(0, .1, 0), p + dd * t + A(0, h, 0), .07, '#4fa08b') for t in np.linspace(0, L, max(3, int(L / .35)))]
    gatef(6.3, 2., 1.6, 0); gatef(15.2, 2.9, 4.5, .15); SIGNS.append(('정문 현판', W_(F(15.3, 0, -th)[[0, 2]], F(9.2, 0, -th)[[0, 2]]), 3, y + 4, 5, 1.))
SIGNS = []
if __name__ == '__main__':
    out = sys.argv[1]; pick = sys.argv[2:]; mats(); tx('roof_gr', leafy('#6f8b4a', ['#7b9953', '#62803f', '#86a45c', '#8f8a5a']), (5, 5)); J = {}; jp = os.path.join(Y.HERE, 'places.json'); J = json.load(open(jp, encoding='utf8')) if pick and os.path.exists(jp) else {}; tot = 0
    for n, t, fl, f in LIST:
        if pick and n not in pick: continue
        rq.seed(7); f(); P = np.concatenate([p for s in M_.values() for p in s[0]]); c = [round(float((P[:, k].min() + P[:, k].max()) / 2), 2) for k in (0, 2)]; J[n] = dict(title=t, fl=fl, c=c, y=[round(float(P[:, 1].min()), 2), round(float(P[:, 1].max()), 2)]); k = fin(f'{out}/{n}.glb', n, (c[0], 0, c[1])); J[n]['tri'] = k; tot += k
    json.dump(J, open(jp, 'w', encoding='utf8'), ensure_ascii=False, indent=0); print('삼각형', tot)
    if not pick: json.dump([(n, [*w.a, *w.b], u, y, a, h) for n, w, u, y, a, h in SIGNS], open(os.path.join(Y.HERE, 'signs.json'), 'w', encoding='utf8'), ensure_ascii=False, default=float)
