# 둘레 공공시설·교회·상가 — 거리뷰 대조. 건물마다 GLB 하나
def slab(m, g, y0, H, roof='hsroof', cap='#8f8f8d'):       # 기운 지붕 벽체: H(x, z) = 꼭대기 높이(옛 좌표 raw → m)
    for w in sides(g):
        k = max(1, round(w.L / 4)); t = TX[m][1]
        for i in range(k):
            a, b = w.L * i / k, w.L * (i + 1) / k; ha, hb = [H(*(lambda p: (p[0] * S + OX, p[2] * S + OZ))(w.P(s, 0, 0))) for s in (a, b)]
            quad(m, w.P(a, 0, y0), w.P(b, 0, y0), w.P(b, 0, hb), w.P(a, 0, ha), ((a / t[0], -y0 / t[1]), (b / t[0], -y0 / t[1]), (b / t[0], -hb / t[1]), (a / t[0], -ha / t[1]))); quad('paint', w.P(a, .12, ha - .02), w.P(b, .12, hb - .02), w.P(b, .12, hb + .22), w.P(a, .12, ha + .22), None, cap); quad('paint', w.P(a, .12, ha + .22), w.P(b, .12, hb + .22), w.P(b, -.3, hb + .22), w.P(a, -.3, ha + .22), None, cap)
    for q_ in geoms(g, .5):
        V, T = earcut(q_)
        for a, b, c in T:
            if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
            Q = [(X(V[i][0]), H(*V[i]) + .02, Z(V[i][1])) for i in (a, b, c)]; tri(roof, *Q, [(v[0] / 9, v[2] / 9) for v in Q])
def winb(w, s, y, b, h, o=.0, fr='#2c3034', gl='#56697a', n=2, d=.06):      # 창: 창틀 + 유리 짝
    w.box('paint', s, s + b, o, o + d, y, y + h, fr, 'frltb'); k = b / n; [w.face('paint', s + k * i + .05, s + k * (i + 1) - .03, o + d + .01, y + .06, y + h - .06, None, gl if i % 2 else mulc(gl, .8)) for i in range(n)]
def fins(w, s0, s1, y0, y1, seed=3, d=.16, yf=None):       # 폭이 제각각인 짙은 돌판이 틈을 두고 나란히 선 벽. yf(s) = 기운 꼭대기
    R = random.Random(seed); s = s0; w.face('paint', s0, s1, .01, y0, min(yf(s0), yf(s1)) if yf else y1, None, '#26262a')
    while s < s1 - .05:
        b = min(R.choice([.55, .75, .9, 1.15, 1.4]), s1 - s); g = R.choice([.12, .12, .2, .42]); e = s + b - (g if s + b < s1 - .1 else 0); t = min(yf(s), yf(e)) if yf else y1; u = R.random() * 4
        w.face('dstone', s, e, d, y0, t, ((u, -y0 / 4), (u + b / 4, -y0 / 4), (u + b / 4, -t / 4), (u, -t / 4))); w.lt('dstone', s, 0, d, y0, t); w.rt('dstone', e, 0, d, y0, t); s += b
def glaz(w, s0, s1, y0, y1, m='cwblue', o=.05, nx=None, ny=2, c='#1f2a36', d=.1):      # 유리벽 + 튀어나온 창살
    w.face(m, s0, s1, o, y0, y1); nx = nx or max(1, round((s1 - s0) / 1.5)); [w.box('paint', q - .035, q + .035, o, o + d, y0, y1, c, 'frl') for q in np.linspace(s0, s1, nx + 1)]; [w.box('paint', s0, s1, o, o + d * .8, q - .035, q + .035, c, 'ftb') for q in np.linspace(y0, y1, ny + 1)]
def hedge(P, h=1.0, r=.55, every=1.3):
    L = LineString(P); [blob(X(p.x), YG(p.x, p.y) + h * .45, Z(p.y), r * 1.15, h * .6, r * 1.15, R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#7aa64c'])) for p in (L.interpolate(t) for t in np.arange(0, L.length, every * S)) if RK2.line.distance(Point(F1((p.x, p.y)))) > 17.5 and RH.line.distance(Point(F1((p.x, p.y)))) > 7]      # 차도·보도 안쪽에는 심지 않는다
def centre(g): c = g.centroid; return (c.x, c.y)
def civic():
    # ── 독서당인문아카데미센터: 오른쪽으로 들리는 지붕선, 떠 있는 2층 상자, 파란 유리 띠 ──
    PART[0] = '공공시설'; g = PUB['academy']; y = Y(PH_['academy']); C = list(g.exterior.coords); west_ = side(g, -1, -.3); a0 = np.array(west_.P(0, 0, 0))[::2]; H = lambda x, z: y + 10.6 + 1.9 * min(max((np.array((X(x), Z(z))) - a0) @ west_.u / west_.L, 0), 1) ** 1.5
    low = g.buffer(-1.9, join_style=2); walls('dstone', low, y - .6, y + 4.1); up = g; slab('dstone', up, y + 4.1, H)
    for w in sides(up): w.bot('paint', 0, w.L, -2.4, 0, y + 4.1, '#3a3a3c'); T0 = (lambda w: lambda q: H(*(lambda p: (p[0] * S + OX, p[2] * S + OZ))(w.P(q, 0, 0))) - .05)(w); abs(w.n @ west_.n - 1) > .05 and w.L > 3 and fins(w, 0, w.L, y + 4.1, 0, int(w.L * 7), yf=T0)
    w = west_; L = w.L; wl = side(low, -1, -.3); yt = lambda q: H(*(lambda p: (p[0] * S + OX, p[2] * S + OZ))(w.P(q, 0, 0))) - .05
    fins(w, 0, L * .17, y + 4.1, 0, 5, yf=yt, d=.34)
    fins(w, L * .17, L * .36, y + 4.1, y + 9.3, 7, d=.34); fins(w, L * .36, L * .93, y + 8.35, y + 9.3, 8, d=.34); fins(w, L * .36, L * .93, y + 4.1, y + 5.35, 9, d=.34); fins(w, L * .93, L, y + 4.1, 0, 10, yf=yt, d=.34); fins(w, L * .62, L * .93, y + 9.3, 0, 11, yf=yt, d=.34)
    glaz(w, L * .17, L * .62, y + 9.3, y + 10.6, ny=1); glaz(w, L * .36, L * .93, y + 5.4, y + 8.3, o=.02, ny=2); w.box('paint', L * .36, L * .93, 0, .5, y + 5.25, y + 5.42, '#4a4746', 'ftb'); w.rt('paint', L * .36, 0, .34, y + 5.4, y + 8.3, '#2a2a2d'); w.lt('paint', L * .93, 0, .34, y + 5.4, y + 8.3, '#2a2a2d')
    Lw = wl.L; glaz(wl, Lw * .02, Lw * .64, y + .35, y + 3.95, nx=10, ny=3); fins(wl, Lw * .66, Lw, y - .5, y + 4.1, 12); wl.box('paint', Lw * .02, Lw * .64, 0, .3, y + 3.92, y + 4.1, '#1a2026', 'fb'); [(wl.box('paint', q, q + 1.9, .06, .14, y + .35, y + 2.7, '#15181c', 'frlt'), wl.face('paint', q + .1, q + .9, .16, y + .45, y + 2.6, None, '#4d7186'), wl.face('paint', q + 1.0, q + 1.8, .16, y + .45, y + 2.6, None, '#3c5c70')) for q in (Lw * .3,)]
    lab(w, 'academy', L * .185, y + 8.15, 1.3, .42, L * .33); lab(w, 'acad2', L * .185, y + 7.3, .6, .42, L * .33)
    P = [(v[0] * S + OX, v[2] * S + OZ) for v in (w.P(L * .55, -.6, 0), w.P(L * .99, -.6, 0))]; fence(along(LineString(P), 4), 'prail', 1.1, None, [H(*p) * S + .3 for p in along(LineString(P), 4)])
    w = side(up, .2, -1); wl = side(low, .2, -1); w.face('paint', w.L * .1, w.L * .9, .18, y + 5.9, y + 8.7, None, '#1d2a36'); glaz(w, w.L * .1, w.L * .9, y + 6.0, y + 8.6, o=.2); w.box('paint', w.L * .1, w.L * .9, 0, .5, y + 5.8, y + 6.0, '#4a4746', 'ftb'); lab(w, 'academy', w.L * .5, y + 4.5, 1.0, .3, w.L * .74); glaz(wl, wl.L * .12, wl.L * .86, y + .4, y + 3.9, ny=3)
    [wl.box('conc', .3, wl.L - .3, 0, 4.2 - j * .6, y - .8 + j * .18, y - .62 + j * .18, '#cfcecb', 'frlt') for j in range(6)]; [fence([(p[0] * S + OX, p[2] * S + OZ) for p in (wl.P(q, 3.9, 0), wl.P(q, .6, 0))], 'prail', 1.0, '#c9cdd0') for q in (.4, wl.L * .5, wl.L - .4)]
    for q in np.linspace(3, Lw - 3, 4): p = side(low, -1, -.3).P(q, 3.4, 0); cyl('paint', p[0], p[2], y - .2, y + .75, .08, n=6, col='#8a9096')
    w = west_; p, q = [(v[0] * S + OX, v[2] * S + OZ) for v in (w.P(-1, 2.2, 0), w.P(L + 2, 2.2, 0))]; hedge([p, q], 1.5, .8, 1.25); piece('academy', 'GeumhoAcademy', centre(g), PH_['academy'])
    # ── 금호스포츠센터: 흰 큰 체육관 + 짙은 돌판 낮은 건물 둘 + 검은 현관 ──
    y = Y(PH_['sports']); m = PUB['sports']; walls('hall', m, y - .5, y + 13.6); top('hall', m, y + 13.6); w = side(m, -1, -.3)
    for v in sides(m): v.box('paint', -.1, v.L + .1, 0, .25, y + 13.3, y + 13.75, '#d9dbdb', 'ftb'); v.L > 18 and (v.face('band', .6, v.L - .6, .06, y + 9.5, y + 10.9), v.box('paint', .5, v.L - .5, 0, .18, y + 9.3, y + 9.5, '#cfd2d2', 'ftb'))
    lab(w, 'sports', w.L * .52, y + 11.5, 1.5, .1, 9.5); [cyl('paint', *w.P(s, .2, 0)[::2], y + 6, y + 13.2, .09, n=6, col='#d5d8d8', cap=False) for s in np.linspace(2, w.L - 2, 7)]
    sp = rect(139, 1562, 42, 26, 20); top('paint', sp, y + 13.95, '#27324a'); [top('paint', rect(139 + (i - 2) * 7.6 * cos(radians(20)), 1562 + (i - 2) * 7.6 * sin(radians(20)), 6.6, 24, 20), y + 14.02, '#36486e') for i in range(5)]
    C = list(PUB['sportsw'].exterior.coords); a, b, c, d = [np.array(p) for p in C[:4]]; fr = Polygon([a, b, b + (c - b) * .56, a + (d - a) * .56]); w = side(fr, -1, -.3); a0 = np.array(w.P(0, 0, 0))[::2]; Hs = lambda x, z: y + 7.4 - .8 * min(max((np.array((X(x), Z(z))) - a0) @ w.u / w.L, 0), 1); slab('dstone', fr, y - .6, Hs); T0 = lambda q: y + 7.35 - .8 * q / w.L; fins(w, 0, w.L * .42, y - .5, 0, 21, yf=T0); fins(w, w.L * .42, w.L * .98, y + 2.75, 0, 22, yf=T0); glaz(w, w.L * .42, w.L * .98, y + .25, y + 2.65, 'cwblk', o=-.12, ny=2, c='#16181b'); w.box('paint', w.L * .42, w.L * .98, -.1, .28, y + 2.62, y + 2.78, '#2b2b2d', 'ftb')
    for v in sides(fr): v is not w and abs(v.n @ w.n) < .7 and v.L > 5 and fins(v, 0, v.L, y - .5, y + 6.5, 23)
    en = Polygon([a + (d - a) * .56, b + (c - b) * .56, c, d]); walls('dstone', en, y - .6, y + 4.9); top('hsroof', en, y + 4.9); w = side(en, -1, -.3); L = w.L; glaz(w, .2, L - .2, y + .05, y + 3.1, 'cwblk', ny=2, c='#16181b'); [(w.box('paint', q, q + 1.9, .1, .2, y, y + 2.45, '#c9ced2', 'frlt'), w.face('paint', q + .08, q + .92, .22, y + .08, y + 2.35, None, '#5b6a72'), w.face('paint', q + .98, q + 1.82, .22, y + .08, y + 2.35, None, '#48565e')) for q in (L * .38, L * .6)]; w.box('pbd', .1, L - .1, 0, 3.0, y - .3, y + .06, None, 'ftrl'); w.box('paint', L * .1, L * .98, .05, 2.6, y + 3.15, y + 4.95, '#3b3836', 'frltb'); lab(w, 'sportsd', L * .5, y + 3.45, 1.2, 2.66, min(7.5, L * .7)); [w.box('paint', s, s + .12, 2.4, 2.5, y - .3, y + 3.2, '#2b2b2d', 'frlk') for s in (L * .12, L * .94)]
    m = PUB['sportss']; w = side(m, -1, .2); a0 = np.array(w.P(0, 0, 0))[::2]; slab('dstone', m, y - .6, lambda x, z: y + 8.6 + .9 * min(max((np.array((X(x), Z(z))) - a0) @ w.u / max(w.L, 1), 0), 1))
    for v in sides(m): v.L > 4 and v.n[0] < .4 and fins(v, 0, v.L, y - .5, y + 8.5, int(v.L * 3))
    w = side(Polygon(PUB['sportsw']), -1, -.3); pole_ = w.P(w.L * .05, 3.2, 0); cyl('paint', pole_[0], pole_[2], y - .2, y + 4.2, .05, n=6, col='#3a3f45', cap=False); v = [w.P(w.L * .05 + q, 3.2, 0) for q in (.08, .85)]; [quad('paint', (a_[0], y + 1.6, a_[2]), (b_[0], y + 1.6, b_[2]), (b_[0], y + 3.9, b_[2]), (a_[0], y + 3.9, a_[2]), None, '#b02a6a') for a_, b_ in (v, v[::-1])]; hedge([(v[0] * S + OX, v[2] * S + OZ) for v in (w.P(0, 2.6, 0), w.P(w.L * .58, 2.6, 0))], 1.25, .7, 1.2); hedge([(v[0] * S + OX, v[2] * S + OZ) for v in (w.P(w.L * .2, 3.9, 0), w.P(w.L * .58, 3.9, 0))], 1.0, .65, 1.4)
    for i in range(7): car(*(np.array((124, 1484)) + np.array((6.6, 2.1)) * i), 1.25, None) if i % 3 != 1 else None
    for i in range(6): car(*(np.array((171, 1456)) + np.array((-2.3, 7.2)) * i), .3, None) if i % 4 != 2 else None
    piece('sports', 'GeumhoSports', centre(PUB['sports']), PH_['sports'])
    # ── 빗물펌프장: 베이지 3층, 낮은 콘크리트 건물, 갈색 판 울타리 ──
    y = Y(PH_['pumpg']); g = PUB['pump']; walls('paint', g, y - .6, y + 9.6, '#b5aa95'); top('hsroof', g, y + 9.6); parapet(g, y + 9.6, .7, 'conc', .2)
    for w in sides(g): [winb(w, w.L * f - .75, y + h, 1.5, 1.35, 0, '#4a4f52', '#4f6068') for h in (4.2, 7.2) for f in ((.5,) if w.L < 9 else (.27, .73))]; [w.box('paint', 0, w.L, 0, .05, y + h, y + h + .06, '#978d7a', 'f') for h in (3.3, 6.5)]
    w = side(g, -1, .2); w.box('paint', w.L * .2, w.L * .7, 0, .06, y, y + 2.6, '#6f6a60', 'f'); g = PUB['pumpg']; walls('conc', g, y - .5, y + 4.6); top('groof', g, y + 4.6); fence(along(LineString(list(g.buffer(-.4).exterior.coords)), 5), 'prail', 1, None, [(y + 4.6) * S] * 99)
    for w in sides(g): w.L > 12 and [winb(w, s, y + 1.5, 1.8, 1.4, 0, '#55595c', '#4a565c') for s in np.arange(2, w.L - 3, 5)]
    _rd = unary_union([r.buf(1) for r in SURF + RAMPS + [RM, RU]])      # 길 위로는 울타리를 치지 않는다
    P = along(LineString([(66, 1600), (60, 1618), (58, 1634), (66, 1646), (84, 1644), (118, 1632)]), 4)
    for p, q in zip(P, P[1:]):
        if _rd.intersects(LineString([F1(p), F1(q)])): continue
        for s_, t_ in ((p, q), (q, p)): w = Wall(s_, t_); ya = min(YG(*s_), YG(*t_)); w.face('gal', 0, w.L, .04, ya - .2, ya + 2.0)
        v = V3(p, YG(*p)); box3('paint', Fr(p[0], p[1]), -.07, .07, -.07, .07, v[1] - .2, v[1] + 2.1, '#3a302c', 'nsewt')
    w = side(PUB['pump'], -1, .2); lab(w, 'pumpn', w.L * .5, y + 2.85, .8, .08, w.L * .62); g = PUB['pump']; c = centre(g); [bar('paint', V3((c[0] + i * 3, c[1]), y + 9.6), V3((c[0] + i * 3, c[1]), y + 13.5), .06, '#c9ccd0') for i in (-1, 0, 1)]; w2 = side(PUB['pumpg'], -1, .2); lab(w2, 'pumpp', w2.L * .12, y + 1.3, 2.4, .08); [cyl('paint', *w2.P(q, .35, 0)[::2], y - .3, y + 4.5, .16, n=8, col='#7f9aa8', cap=False) for q in (w2.L * .6, w2.L * .66)]
    piece('pump', 'GeumhoPump', centre(PUB['pumpg']), PH_['pumpg'])
    corner_(); church_(); vet_()
def corner_():                                            # 독서당로 모퉁이: 짙은 유리 + 베이지 세로 기둥(3층), 붉은 벽돌 4층
    PART[0] = '독서당로 모퉁이'; g = NB['simmons']; y = Y(NH['simmons']); H = y + 13.2; walls('cwblk', g, y - .6, H); top('hsroof', g, H); parapet(g, H, .5, 'zinc', .2)
    for w in sides(g): [w.box('paint', s, s + .55, 0, .55, y - .6, H + .7, '#c2ad8e', 'frlt') for s in np.linspace(0, w.L - .55, max(2, round(w.L / 5) + 1))]; w.box('paint', 0, w.L, 0, .2, y + 3.9, y + 4.9, '#26292c', 'ftb')
    w = side(g, 0, -1) if 0 else side(g, 0, 1); 
    for w in (side(g, 0, 1), side(g, 0, -1)): lab(w, 'simmons', w.L * .36, y + 4.05, .7, .6, 4.0); lab(w, 'junghy', w.L * .74, y + 8.2, .8, .6, 3.4); w.box('paint', w.L * .24, w.L * .48, .05, .1, y + 5.4, y + 8.9, '#a9b3b8', 'f'); w.box('paint', w.L * .26, w.L * .46, .1, .12, y + 5.8, y + 7.0, '#5b666c', 'f')
    w = side(NB['simmons'], -1, 0); w.box('stone', 0, w.L, 0, .25, y - .5, H + .6, None, 'frlt'); [winb(w, w.L * f - .9, y + h, 1.8, 1.3, .25, '#4a4f54', '#62757c') for f in (.25, .7) for h in (1.6, 5.2, 8.6)];
    g = NB['redb']; y = Y(NH['redb']); H = y + 13.6; walls('paint', g, y - .6, H, '#a3a2a6'); top('hsroof', g, H); parapet(g, H, .9, 'brir', .2)
    for w in sides(g):                                     # 길 쪽은 붉은 타일 벽돌과 두꺼운 갈색 창틀, 뒤쪽은 회색 미장벽에 흩어진 작은 창
        if w.L < 5: continue
        if w.n[0] < -.3 or w.n[1] < -.5:
            w.box('brir', -.05, w.L + .05, 0, .14, y - .5, H + .9, None, 'frlt'); n = max(1, round(w.L / 3.0))
            for i in range(n):
                for k in range(3): a = w.L * (i + .5) / n - .85; yy = y + 4.75 + k * 3.05; w.box('paint', a - .16, a + 1.86, .14, .34, yy - .16, yy + 1.76, '#4a3a33', 'frltb'); w.face('paint', a, a + .82, .36, yy, yy + 1.6, None, '#6d8288'); w.face('paint', a + .88, a + 1.7, .36, yy, yy + 1.6, None, '#4a5c62')
            nn = max(1, round(w.L / 6)); [w.pic(('g_dark', 'g_bake', 'g_purp')[k % 3], w.L * k / nn + .15, w.L * (k + 1) / nn - .15, .2, y, y + 3.2) for k in range(nn)]; w.box('paint', .1, w.L - .1, .14, .55, y + 3.3, y + 4.25, '#232a4a', 'ftb'); w.box('paint', .1, w.L - .1, .14, 1.3, y + 3.2, y + 3.3, '#3a3f45', 'ftb')
        else: R = random.Random(int(w.L * 9)); [winb(w, w.L * f - .8 * b, y + h, 1.6 * b, 1.3 * b, 0, '#dfe2e4', '#566870') for f, h, b in ((.2, 5, 1), (.2, 8.1, 1), (.2, 11, 1), (.55, 4.6, .5), (.62, 7.6, .5), (.5, 10.6, .5), (.82, 6.2, 1.25), (.84, 10.2, .9))]; [w.box('paint', w.L * f, w.L * f + .1, 0, .1, y, H, '#8a8a8e', 'frl') for f in (.38, .7)]
    box3('brir', Fr(*centre(NB['redb'])), -2.2, 2.2, -2.2, 2.2, H, H + 2.8, None, 'nsewt'); w = side(NB['redb'], -1, .1); lab(w, 'norae', w.L * .5, y + 3.42, .75, .6, 4.4)
    g = NB['cream']; y = Y(NH['cream']); H = y + 19; walls('bgst', g, y - .6, H); top('hsroof', g, H); parapet(g, H, .9, 'bgst', .2)
    for w in sides(g):
        if w.L < 4: continue
        for k in range(6):                                 # 층마다 창과 창 사이를 잇는 짙은 띠
            yy = y + 1.3 + k * 3.05; w.face('paint', .6, w.L - .6, .03, yy, yy + 1.45, None, '#4b4844'); n = max(1, round((w.L - 1.2) / 3)); [winb(w, .6 + (w.L - 1.2) * (i + .5) / n - .85, yy + .02, 1.7, 1.4, .03, '#dcdcd8', '#6f868c') for i in range(n)]
        w.box('paint', .3, .42, 0, .1, y, H, '#a89a82', 'frl')
    for q in ((212, 1211), (221, 1211), (230, 1212), (239, 1212), (248, 1212), (257, 1212)):      # 주차 칸 흰 줄
        a, b = q, (q[0] - .5, q[1] + 9); n_ = .12; v = [V3(p, YG(*p) + .04) for p in ((a[0] - n_, a[1]), (a[0] + n_, a[1]), (b[0] + n_, b[1]), (b[0] - n_, b[1]))]; nn = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0]))[1]; quad('paint', *(v if nn > 0 else v[::-1]), None, '#eef0f0')
    a, b = (207, 1207), (224, 1209); w = facing(a, b, (212, 1190)); yy = YG(215, 1208); [cyl('paint', *w.P(s, 0, 0)[::2], yy - .2, yy + 3.4, .08, n=6, col='#3a3d40') for s in (.3, w.L - .3)]; w.box('paint', .3, w.L - .3, -.1, .08, yy + 2.2, yy + 3.5, '#2b2d2f', 'frltbk'); lab(w, 'kpark', w.L / 2, yy + 2.3, 1, .12, w.L * .66); fence(along(LineString([(206, 1224), (207, 1209), (240, 1210), (261, 1210)]), 5), 'wire', 1.5, '#dfe2e3'); [car(218 + i * 8.5, 1216, 1.5, None) for i in range(5) if i != 2]
    piece('corner', 'GeumhoCorner', (240, 1190), NH['simmons'])
    # 리버마이다스빌: 흰 돌기둥 위 둥근 청록 유리 4층, 옅은 판 탑 둘과 기운 지붕
    PART[0] = '독서당로 모퉁이'; g = NB['midas']; y = Y(NH['midas']); rg = Polygon([(276, 1160), (330, 1160), (340, 1163), (345, 1171), (343, 1184), (330, 1196), (269, 1196), (269, 1167), (271, 1162)]); gin = rg.buffer(-3.2); walls('cwblk', gin, y - .6, y + 4.6); y1 = y + 4.6
    for w in sides(rg): w.bot('paint', 0, w.L, -2.4, 0, y1, '#b9bbbc'); glass = w.n[1] < .5; glaz(w, 0, w.L, y1, y1 + 12.4, 'cwteal', 0, None, 8, '#e3e9ea', .09) if glass else w.face('stone', 0, w.L, 0, y1, y1 + 12.4); glass and [w.box('stone', 0, w.L, .0, .1, y1 + q, y1 + q + .55, None, 'ftb') for q in (3.9, 7.9)]; w.box('stone', -.05, w.L + .05, 0, .12, y1, y1 + .9, None, 'ftb'); w.box('stone', -.05, w.L + .05, 0, .12, y1 + 12.2, y1 + 13.4, None, 'ftb'); [w.box('stone', s, s + .9, -.9, 0, y - .8, y1, None, 'frlk') for s in np.linspace(0, w.L - .9, max(2, round(w.L / 6)))]; not glass and w.L > 8 and [winb(w, s, y1 + 2 + j * 3, 2.0, 1.5, 0, '#8d9194', '#6f868c') for s in np.arange(2, w.L - 3, 4.6) for j in range(3)]
    top('hsroof', rg, y1 + 13.2)
    for tw, n in ((rect(310, 1179, 40, 24, 0), 6), (rect(287, 1175, 22, 20, 0), 8)):
        yb = y1 + 13.2; H = yb + n * 3.0; walls('stone', tw, yb, H); top('hsroof', tw, H)
        for w in sides(tw):
            k = max(2, round(w.L / 3.4))
            for i in range(k):
                c0 = w.L * (i + .5) / k; w.box('paint', c0 - .95, c0 + .95, 0, .02, yb + .3, H - .5, '#5d6f76', 'f'); [(w.box('stone', c0 - .95, c0 + .95, 0, .1, yb + j * 3 - .25, yb + j * 3 + .45, None, 'ftb'), w.face('paint', c0 - .85, c0 - .04, .05, yb + j * 3 + .55, yb + j * 3 + 2.6, None, '#9fb9bd' if (i + j) % 3 else '#5b7178'), w.face('paint', c0 + .04, c0 + .85, .05, yb + j * 3 + .55, yb + j * 3 + 2.6, None, '#86a4aa'), w.box('paint', c0 - .95, c0 + .95, .02, .07, yb + j * 3 + 1.5, yb + j * 3 + 1.56, '#dfe4e5', 'f')) for j in range(n)]
            [w.box('stone', w.L * i / k - .28, w.L * i / k + .28, 0, .35, yb, H, None, 'frl') for i in range(k + 1)]
        q = tw.buffer(1.4, join_style=2); b_ = tw.bounds; slab('zinc', q, H + .8, lambda x, z, b_=b_, H=H: H + 1.0 + 2.6 * min(max((x - b_[0]) / (b_[2] - b_[0]), 0), 1), 'zinc', '#4a4f54'); [cyl('paint', X(px), Z(pz), H, H + .9, .15, n=6, col='#4a4f54', cap=False) for px in (b_[0] + 2, b_[2] - 2) for pz in (b_[1] + 2, b_[3] - 2)]
    w = side(rg, 0, -1); lab(w, 'midas', w.L * .6, y1 + 10.0, 1.3, .1, 8); q = NB['midasb']; yb = Y(NH['midasb']); walls('conc', q, yb - .5, yb + 4); top('conc', q, yb + 4); parapet(q, yb + 4, .9, 'conc'); piece('midas', 'RiverMidas', centre(g), NH['midas'])
def church_():                                            # 금호제일교회: 주황 돌판 접힌 본당, 흰 종탑, 파란 유리 탑, 갈색 벽돌 교육관
    PART[0] = '금호제일감리교회'; g = NB['church']; rd_ = GR.buffer(14.5); y = Y(NH['church']); HA = lambda x0, z0, x1, z1, h0, h1: (lambda x, z: y + h0 + (h1 - h0) * min(max(((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0), 1))
    a = Polygon([(356, 1166), (372, 1158), (380, 1170), (380, 1201), (352, 1202), (351, 1170)]); slab('clay', a, y - .6, HA(352, 1180, 380, 1180, 15.5, 10.6), 'hsroof', '#8a5a36'); c_ = Polygon([(361, 1163.5), (367, 1160.5), (366, 1172), (361, 1174)]); slab('clay', c_, y, HA(361, 0, 367, 0, 16.6, 15), 'hsroof', '#8a5a36')
    b_ = Polygon([(372, 1158), (380, 1153.5), (388, 1150), (396, 1157), (402, 1167), (396, 1174), (390, 1180), (380, 1176)]).difference(rd_).simplify(.8); b_ = max(geoms(b_), key=lambda q: q.area); slab('clay', b_, y - .6, HA(372, 1158, 400, 1168, 9.2, 8.4), 'hsroof', '#8a5a36'); c2 = Polygon([(380, 1176), (390, 1180), (390, 1200), (380, 1201)]).difference(rd_).simplify(.8); walls('cwblue', c2, y - .6, y + 9.6); top('hsroof', c2, y + 9.6)
    w = side(a, -.4, -1); lab(w, 'church', w.L * .5, y + 10.6, 1.2, .25, min(7, w.L * .8)); [w_.box('paint', s, s + .45, 0, .05, y + 2.2, y + 6.2, '#2b3c50', 'f') for w_ in sides(b_) if w_.n[0] > .5 and w_.L > 5 for s in np.linspace(1.2, w_.L - 1.8, 4)]
    w = side(c2, 1, 0); w.box('paint', w.L * .2, w.L * .8, 0, 2.2, y + 3.1, y + 3.5, '#a5683c', 'frltb'); w.box('paint', w.L - .8, w.L, 0, .3, y - .5, y + 10, '#eef0f1', 'frl')
    ga = Polygon([(351, 1168), (361, 1163), (363, 1166), (353, 1171)]); walls('cwblue', ga, y - .6, y + 3.6); top('clay', ga, y + 4.2); walls('clay', ga, y + 3.6, y + 4.2)
    t_ = rect(352, 1174, 7.6, 5.6, 64); tx_ = sides(t_); walls('stone', t_, y - .6, y + 24.5); top('stone', t_, y + 24.5)
    for w in (side(t_, -.4, -1), side(t_, -1, .2)): w.box('clay', w.L * .42 if w.L > 4 else 0, w.L, 0, .5, y - .5, y + 17.6, None, 'frlt'); lab(w, 'churchv', w.L * .72, y + 8.4, 8.4, .56, 1.3); cx_ = w.L * .3; [w.box('paint', cx_ + p, cx_ + q, .0, .08, y + r, y + s, '#7a5230', 'frlt') for p, q, r, s in ((-.1, .1, 19.4, 23.2), (-.75, .75, 21.7, 21.95))]
    g = NB['churchb']; y2 = Y(NH['churchb']); body = g; walls('cwblue', body, y2 - .6, y2 + 5.4); walls('bri', body, y2 + 5.4, y2 + 20.6); top('hsroof', body, y2 + 20.6); parapet(body, y2 + 20.6, .9, 'clay', .25)
    for w in sides(body):
        if w.L < 4: continue
        w.box('clay', 0, w.L, 0, .18, y2 + 5.2, y2 + 5.7, None, 'ftb'); n = max(1, round(w.L / 2.3)); q = random.Random(int(w.L * 10)); [winb(w, w.L * (i + .5) / n - .45 + q.uniform(-.25, .25), y2 + 6.5 + j * 3.5, 1.0 if (i + j) % 4 else 1.7, 2.3, 0, '#3a4a5c', '#4680b4', 1) for i in range(n) for j in range(4) if q.random() < .86]
        [w.box('paint', s, s + .08, .0, .1, y2 - .5, y2 + 5.2, '#dfe3e6', 'frl') for s in np.arange(0, w.L, 2.4)]
    gt = rect(366, 1210, 20, 16, 0); w = side(gt, -1, 0); slab('cwblue', gt, y2 - .6, lambda x, z: y2 + 21 + 7.5 * (x - 356) / 20, 'cwblue', '#d5dde2'); p = (X(374), Z(1206)); yt = y2 + 28; bar('paint', (p[0], yt - 1, p[1]), (p[0], yt + 5, p[1]), .25, '#f3f3f0'); bar('paint', (p[0] - 1.2, yt + 3.4, p[1]), (p[0] + 1.2, yt + 3.4, p[1]), .25, '#f3f3f0')
    P = along(LineString([(403, 1172), (404, 1196), (400, 1222), (388, 1238)]), 5)
    for p, r in zip(P, P[1:]):
        for s_, t_2 in ((p, r), (r, p)): w = Wall(s_, t_2); ya, yb = YG(*s_), YG(*t_2); w.face('bri', 0, w.L, .15, min(ya, yb) - .3, max(ya, yb) + 1.9); w.top('conc', 0, w.L, -.2, .2, max(ya, yb) + 1.9)
    piece('church', 'GeumhoChurch', centre(g), NH['church'])
def vet_():                                               # 성동구보훈회관: 밝은 돌판에 작은 짙은 창, 앞쪽은 징크 세로판 + 크림색 띠
    PART[0] = '성동구보훈회관'; g = NB['vet']; y = Y(NH['vet']); H = y + 18.5; walls('stone', g, y - .8, H + 1.2); top('hsroof', g, H)
    for w in sides(g): w.back('stone', 0, w.L, -.25, H, H + 1.2); w.top('conc', 0, w.L, -.25, 0, H + 1.2, '#d5d6d6')
    w = side(g, -.3, -1); L = w.L; w.box('zinc', L * .5, L + .02, 0, .5, y + 3.3, H + .4, None, 'frltb'); w.box('paint', L * .3, L * .5, 0, .12, y - .5, H + .6, '#d9cfae', 'frlt'); [winb(w, L * .5 + s, y + h, 2.0, 1.7, .5, '#25292d', '#4c5d64') for s in (L * .08, L * .29) for h in (4.3, 7.9, 11.5)]; [winb(w, L * .345, y + h, 1.1, 1.5, .12, '#3a3f43', '#55666c', 1) for h in (1.4, 5.2, 8.9, 12.6, 16)]
    w.face('paint', L * .5, L, .04, y - .1, y + 3.3, None, '#15181a'); w.pic('g_dark', L * .52, L * .98, .08, y, y + 3.0); w.box('paint', L * .5, L, 0, .9, y + 3.15, y + 3.35, '#3a3e43', 'ftb'); lab(w, 'vet', L * .75, y + 3.5, .62, .56, 4.8)
    for v in sides(g):
        if v is w or v.L < 6 or abs(v.n @ w.n - 1) < .01: continue
        n = max(2, round(v.L / 4)); [(v.box('paint', v.L * (i + .5) / n - .82, v.L * (i + .5) / n + .82, 0, .12, y + 1.68 + j * 3.3, y + 2.87 + j * 3.3, '#c3c6c9', 'frltb'), winb(v, v.L * (i + .5) / n - .7, y + 1.8 + j * 3.3, 1.4, .95, .1, '#3a3f43', '#54676f')) for i in range(n) for j in range(5) if (i * 3 + j * 2) % 7]; v.box('conc', -.1, v.L + .1, 0, .25, H + .9, H + 1.25, '#d5d6d6', 'ftb'); v.box('pbd', -.05, v.L + .05, 0, .12, y - .6, y + .9, None, 'frlt'); v.box('paint', .35, .47, 0, .1, y, H + .9, '#b4b8bb', 'frl')
    top('paint', rect(443, 1144, 22, 15, -16), y + 20.4, '#2b3f63'); [bar('paint', V3((434, 1139), H), V3((434, 1139), H + 5.5), .08, '#e9ebec')] ; piece('vet', 'BohunHall', centre(g), NH['vet'])
