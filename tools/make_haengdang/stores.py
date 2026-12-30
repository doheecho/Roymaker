# 왕십리로·고산자로 가게, 골목 집, 정비소·고물상, 동부수도사업소 (build.py가 이어서 돌린다)
FRONT = {}
def bshell(k, nf, m, f1=3.8, fh=3.3, roof='groofc', par=.8, bw='w_gry', cap='#c9c6bf', side=None):      # 앞면(처음 두 점)·나머지 벽, 층 높이
    Q = ST[k]; g = Polygon(Q); y = Y(HB[k]); H = f1 + fh * (nf - 1); lv = [0] + [f1 + fh * i for i in range(nf)]; W_ = [Wall(a, b_) for a, b_ in zip(Q, Q[1:] + Q[:1])]; assert W_[0].n @ (np.array(((X(Q[0][0]) + X(Q[1][0])) / 2, (Z(Q[0][1]) + Z(Q[1][1])) / 2)) - np.array((X(g.centroid.x), Z(g.centroid.y)))) > 0, k
    for i, w in enumerate(W_):
        mm = m if i == 0 else (side or m); w.face(mm, 0, w.L, 0, y - 1.4, y + H + par); w.back(mm, .1, w.L - .1, -.25, y + H, y + H + par); w.top('paint', 0, w.L, -.25, .03, y + H + par, cap)
        if i and bw and w.L > 4: [w.pic(bw, (j + .5) * w.L / n - 1.2, (j + .5) * w.L / n + 1.2, .04, y + lv[f] + .8, y + lv[f] + 2.6) for n in [max(1, int(w.L // 6))] for j in range(n) for f in range(nf)]
    flat_(roof, g, y + H); return W_, y, H, lv
def roofbits(k, y, H, box_=True, tank='#3f7fc4', at=None):
    g = STF[k]; c = g.representative_point() if at is None else Point(at); f = Fr(c.x, c.y, .9); box_ and box3('conc', f, -1.8, 1.2, -1.5, 1.3, y + H, y + H + 2.5); p = f(2.9, 0, 0); tank and g.contains(Point(p[0] * S + OX, p[2] * S + OZ)) and cyl('paint', p[0], p[2], y + H, y + H + 1.5, .8, n=10, col=tank); [box3('paint', f, -.4 + i * 1.1, .4 + i * 1.1, 1.8, 2.2, y + H, y + H + .75, '#dfe1e1') for i in range(2)]
# ── 빽송이 전문점(노란 단층 꽃집) ──
PART[0] = '빽송이 전문점'; W_, y, H, lv = bshell('song', 1, 'tilew', f1=3.3, roof='groofc', par=.2, bw=None); w = W_[0]; L = w.L; v = W_[1]
for u in (w, v): u.pic('sf_grey', .3, u.L - .3, .05, y, y + 2.7, max(1, round(u.L / 4.5))); u.box('paint', 0, u.L, 0, .3, y + 2.95, y + 5.0, '#f2c81f', 'frltbk'); awn(u, 0, u.L, y + 2.3, 1.7, '#e8d272', .6)
bd(w, 'song', L * .3, L - .1, y + 2.98, y + 4.98, .34); bd(v, 'song2', .1, v.L - .1, y + 3.1, y + 4.9, .34); w.box('paint', L - .5, L, 0, .5, y, y + 3, '#e8b81c', 'frlt')
for u in (w, v):
    for s in np.arange(.4, u.L, .62):
        for o in (.9, 1.5): p = u.P(s + _q.uniform(-.1, .1), o, y); cyl('paint', p[0], p[2], y - .2, y + .22, .17, .2, 6, _q.choice(['#f0f0ee', '#8a6fb8', '#6a4a3a', '#2f3032'])); blob(p[0], y + .46, p[2], .3, .28, .3, _q.choice(['#5f8a3c', '#4f7a38', '#c94f8f', '#d8b02c', '#a03a4a', '#6d9a43', '#e8e4ea']))
# ── 책나무·에이바헤어 건물(7층 푸른 회색 판) ──
PART[0] = '책나무·에이바헤어 건물'; W_, y, H, lv = bshell('ava', 7, 'avap', f1=4.0, fh=3.4, roof='groof', bw='w_gry', par=1.0); w = W_[0]; L = w.L; a, b_ = .8, L * .7
for f in range(1, 7): band(w, 'w_ava', a, b_, y + lv[f] + .7, y + lv[f] + 2.6, .06, 1.3); w.box('paint', 0, L, 0, .05, y + lv[f] - .12, y + lv[f] + .12, '#c9ced6', 'ft')
for s in (.1, .32, .78, .92): w.box('paint', L * s, L * s + 1.0, 0, .04, y + H - 1.5, y + H + .5, '#c2a066', 'f') if s > .7 else None
w.box('paint', -.05, L * .73, 0, .5, y + 5.9, y + 7.55, '#a9cddc', 'frltb'); bd(w, 'avah', a, b_, y + 5.95, y + 7.5, .54); w.box('paint', a - .3, b_ + .2, 0, .55, y + 3.0, y + 4.4, '#efe6d2', 'frltb'); bd(w, 'dae', a, b_, y + 3.05, y + 4.35, .6); shop(w, a, b_, y, 'sf_grey', 2.6, 2); awn(w, a, b_, y + 2.62, .9, '#5a2f28', .35)
bd(w, 'croc', a - .3, b_ + .4, y + lv[3] - .55, y + lv[3] + .65, .3); bd(w, 'bookw', a, b_, y + lv[5] - .2, y + lv[5] + .8, .2); bd(w, 'book', a, b_, y + lv[6] - .45, y + lv[6] + .5, .3); bd(w, 'roumt', L * .72, L - .1, y + lv[4] + .9, y + lv[4] + 1.7, .2)
shop(w, L * .75, L * .97, y, 'sf_sol', 2.5); [bd(w, k, L * .73, L - .05, y + q, y + r, .3) for k, q, r in (('mayp', 2.55, 3.1), ('avas', 3.2, 3.95), ('muay', 4.0, 5.1), ('roum', 5.15, 5.95))]; v = max(W_[1:], key=lambda v: -v.n[1]); bd(v, 'crocs', 1.0, v.L - .8, y + H - .9, y + H + .5, .12); roofbits('ava', y, H)
# ── 고기를 품다·DRAW SKY(흰 4층, 붉은 창 띠) ──
PART[0] = '고기를 품다 건물'; W_, y, H, lv = bshell('draw', 4, 'white', bw='w_gry', roof='groof'); w = W_[0]; L = w.L
for u in (w, W_[-1]): [(u.box('redb', .6, u.L - .6, 0, .04, y + lv[f] - .35, y + lv[f] + .85, None, 'f'), band(u, 'w_ava', .6, u.L - .6, y + lv[f] + .85, y + lv[f] + 2.5, .05, max(.5, u.L / 12))) for f in (1, 2, 3)]
shop(w, .5, L - .5, y, 'sf_blk', 2.7, 2); bd(w, 'draws', L * .3, L * .8, y + lv[1] - .7, y + lv[1] + .3, .2); proj(w, 'gogiv', L - .5, y + 5, 5.6); roofbits('draw', y, H)
# ── 커피선생 · OK비즈센터(짙은 벽돌 4층) ──
PART[0] = '커피선생로스터리 건물'; W_, y, H, lv = bshell('cofe', 4, 'dkbr', bw='w_brn', roof='groof'); w = W_[0]; L = w.L
for f in (1, 2, 3): [w.pic('w_wht', L * s, L * s + 2.4, .05, y + lv[f] + .8, y + lv[f] + 2.4, .67) for s in (.1, .56)]
w.box('white', 0, L, 0, .15, y + 2.7, y + 3.9, None, 'frltb'); shop(w, .3, L - .3, y, 'sf_wh', 2.6, 2); bd(w, 'coft', L * .2, L * .85, y + 2.85, y + 3.7, .2); bd(w, 'biz', L * .3, L - .3, y + lv[2] - .35, y + lv[2] + .55, .16); awn(w, .2, L - .2, y + 2.45, 1.1, '#c9c9c5', .3); c = STF['cofe'].centroid; f = Fr(c.x, c.y, .6); q = [f(i, j, y + H + (2.6 if j < 0 else 1.6)) for i, j in ((-3, 2), (3, 2), (3, -2), (-3, -2))]; quad('paint', *q, None, '#26304a'); quad('paint', *q[::-1], None, '#6a6d70'); [bar('paint', f(i, j, y + H), f(i, j, y + H + (2.6 if j < 0 else 1.6)), .1, '#8d9396') for i in (-2.7, 2.7) for j in (-1.8, 1.8)]
# ── 소노체 호스텔 · 메가커피(둥근 모서리 회색 5층) ──
PART[0] = '소노체 호스텔·메가커피'; W_, y, H, lv = bshell('sono', 5, 'stoneb', f1=4.6, fh=3.4, bw='w_gry', roof='groofc', side='tilew'); w = W_[0]; L = w.L
for f in (1, 2, 3, 4): w.box('gran', -.1, L + .1, 0, .7, y + lv[f] - .55, y + lv[f] + .75, None, 'frltb'); band(w, 'w_sono', .1, L - .1, y + lv[f] + .75, y + lv[f] + 2.85, .5 if f < 4 else .2, 1.6)
w.box('gran', -.1, L + .1, 0, .7, y + H - .3, y + H + .9, None, 'frltb'); bd(w, 'sonoc', L * .14, L * .92, y + lv[2] - .85, y + lv[2] + 1.35, .85, True, '#45303f'); w.box('paint', L * .04, L * .36, .02, .06, y - .1, y + 3.2, '#1e1f21', 'f'); w.box('gran', L * .36, L * .39, 0, .5, y - .6, y + 4, None, 'frl')
shop(w, L * .42, L - .2, y, 'sf_grey', 2.7, 2); w.box('paint', L * .4, L, 0, .5, y + 2.75, y + 4.2, '#f4cf1f', 'frltb'); bd(w, 'mega', L * .4, L, y + 2.8, y + 4.15, .54); awn(w, L * .4, L, y + 2.4, 1.2, '#e8bf1a', .35); w.box('paint', L * .41, L * .55, .3, .55, y, y + 1.1, '#f0c81c', 'frlt'); roofbits('sono', y, H, True, None)
# ── 육회바른연어 · 육바연 R&D센터(크림색 2층) ──
PART[0] = '육회바른연어'; W_, y, H, lv = bshell('yuk', 2, 'beigew', f1=4.0, fh=3.4, bw=None, roof='slate', par=.2); w = W_[0]; L = w.L
for u in (w, W_[1], W_[-1]): u.L > 3 and (u.box('paint', -.05, u.L + .05, 0, .3, y + H - .9, y + H + .6, '#a59a88', 'frltb'), band(u, 'w_ava', .4, u.L - .4, y + lv[1] + .5, y + lv[1] + 2.4, .05, max(.5, u.L / 11)))
shop(w, .5, L - .5, y, 'sf_blk', 2.6, 3); awn(w, .5, L - .5, y + 2.45, 1.1, '#8f8274', .45); bd(w, 'yuk', L * .3, L * .75, y + 2.98, y + 4.05, .16); bd(w, 'yukt', L * .5, L - .3, y + H - .72, y + H + .42, .36); bd(w, 'yukw', .6, L * .26, y + .2, y + .9, .1)
# ── 샤보샤보(폭 좁은 5층, 분홍 타일) ──
PART[0] = '샤보샤보 건물'; W_, y, H, lv = bshell('shabo', 5, 'pinkt', f1=4.2, fh=3.1, bw='w_gry', roof='groofc', side='white'); w = W_[0]; L = w.L; a, b_ = L * .12, L * .88
for f in (1, 2, 3, 4): w.pic('w_shab', a, b_, .05, y + lv[f] + .3, y + lv[f] + 3.05, 1)
w.box('paint', 0, L, 0, .35, y + 2.7, y + 4.3, '#f4f5f2', 'frltb'); bd(w, 'shabo', .1, L - .1, y + 2.75, y + 4.25, .38, True, '#f4f5f2'); w.pic('sf_wh', L * .08, L * .5, .04, y, y + 2.6, .6); w.box('paint', L * .54, L * .94, 0, .1, y, y + 2.6, '#f0a0b8', 'frlt'); w.pic('sf_wood', L * .57, L * .91, .13, y + .1, y + 2.4, .5)
bd(w, 'ara2', a, b_, y + lv[1] + .4, y + lv[1] + 1.7, .1); bd(w, 'ara1', a, L * .52, y + lv[1] + 1.75, y + lv[1] + 2.9, .1); bd(w, 'juy', .05, L * .52, y + lv[2] - .25, y + lv[2] + .45, .3); bd(w, 'aek', L * .55, L - .05, y + lv[2] - .2, y + lv[2] + .5, .34); bd(w, 'muguw', a, b_, y + lv[3] + .5, y + lv[3] + 1.0, .1); bd(w, 'mugu', L * .4, L * .95, y + lv[3] + 1.6, y + lv[3] + 2.4, .3); roofbits('shabo', y, H, True, '#d8d4c8', E(1618, 760))
# ── 리듬체조 아카데미 · 9HERTZ(3층, 1층은 녹슨 철판·검은 틀) ──
PART[0] = '리듬체조 아카데미·9HERTZ'; W_, y, H, lv = bshell('rdm', 4, 'cpanel', f1=4.6, fh=3.3, bw='w_dark', roof='groof', side='conc'); w = W_[0]; L = w.L; v = W_[-1]
for f in (1, 2, 3): band(w, 'w_dark', L * .12, L * .92, y + lv[f] + .7, y + lv[f] + 2.6, .05, 3)
for u in (w, v): u.box('paint', 0, u.L, 0, .12, y + 3.7, y + 4.7, '#6b3f2a', 'frltb'); u.box('paint', 0, u.L, 0, .1, y - 1, y + 3.7, '#1c1d1f', 'frl'); u.pic('shop1', .5, u.L * (.42 if u is w else .96), .14, y + .1, y + 3.6, 2)
bd(w, 'hz', .8, L * .4, y + 2.0, y + 3.5, .2); bd(v, 'hz', v.L * .3, v.L * .8, y + 2.0, y + 3.5, .2); w.box('paint', L * .45, L - .1, .1, .35, y + 2.9, y + 3.75, '#1f2022', 'frltb'); bd(w, 'rdma', L * .47, L - .3, y + 2.95, y + 3.7, .4); w.pic('sf_grey', L * .55, L * .88, .16, y, y + 2.8, 1); [bd(w, 'rdmv', L * s, L * s + 1, y + .1, y + 2.8, .2) for s in (.47, .92)]; proj(w, 'rdmv', .35, y + lv[2], 5.2, .1, '#1b1b1d'); roofbits('rdm', y, H, True, None, E(1712, 775))
# ── 소녀폰 · 네일 · 복권(노란 타일) ──
PART[0] = '소녀폰·복권판매점'; W_, y, H, lv = bshell('phone', 2, 'ytile', f1=4.2, fh=4.0, bw='w_dark', roof='groof', cap='#5a4a34'); w = W_[0]; L = w.L; [w.pic('w_dark', L * s, L * s + q, .05, y + lv[1] + .6, y + lv[1] + 3.0, .5) for s, q in ((.08, 3.0), (.32, 3.0), (.55, 2.0), (.68, 2.0), (.82, 2.0))]
shop(w, .3, L * .5, y, 'sf_grey', 2.6, 2); shop(w, L * .52, L * .72, y, 'sf_wh', 2.6); shop(w, L * .74, L - .3, y, 'sf_red', 2.6); awn(w, .2, L * .3, y + 2.5, 1.2, '#a5281f', .4); awn(w, L * .52, L - .2, y + 2.5, 1.2, '#a5281f', .4); bd(w, 'phone', .6, L * .5, y + 2.95, y + 4.5, .2); bd(w, 'nail', L * .53, L * .72, y + 3.0, y + 4.1, .2); bd(w, 'lot', L * .74, L * .95, y + 3.0, y + 4.1, .2)
p = w.P(L * .8, 1.6, 0); f = Fr(p[0] * S + OX, p[2] * S + OZ, atan2(-w.n[1], w.n[0])); box3('paint', f, -.14, .14, -.4, .4, y - .1, y + 1.9, '#d8323c', 'nsewt'); sign('lotv', *[(q[0], q[2]) for q in (f(.16, .32, 0), f(.16, -.32, 0))], y + .05, y + 1.85, 0)
# ── 새빛교회 · 일식당 조커(베이지 벽돌 4층, 튀어나온 가로 상자) ──
PART[0] = '새빛교회·일식당 조커'; W_, y, H, lv = bshell('joke', 4, 'bgtile', f1=3.9, bw='w_old', roof='groofc', cap='#4a3f38'); w = W_[0]; L = w.L; n = 3
for f in (1, 2, 3): [w.pic('w_old', L * i / n + .3, L * (i + 1) / n - .3, .05, y + lv[f] - .1, y + lv[f] + 2.2, 1) for i in range(n)]; f < 3 and [w.box('bgtile', L * i / n + .15, L * (i + 1) / n - .15, 0, .6, y + lv[f] + 2.2, y + lv[f] + 3.2, None, 'frltb') for i in range(n)]
bd(w, 'sae', .1, L * .3, y + 2.4, y + 3.9, .3); shop(w, .2, L * .28, y, 'sf_wood', 2.4); shop(w, L * .32, L - .2, y, 'sf_blk', 2.5, 2); w.box('paint', L * .31, L, 0, .4, y + 2.7, y + 4.0, '#e4d6c0', 'frltb'); bd(w, 'joke', L * .32, L - .1, y + 2.75, y + 3.95, .44); awn(w, L * .31, L, y + 2.4, .8, '#2f5a48', .3)
# ── 회색 주차 건물(226번지): 세로 루버 큰 상자 ──
PART[0] = '회색 주차 건물'; y = Y(HB['gray']); W_ = mass(STF['gray'], 'louvg', y - 1.4, y + 14.5, 'blroof', .9, '#6a6a6e'); w = max(W_, key=lambda w: w.n @ np.array((-.75, -.66)) * w.L); L = w.L
w.box('paint', L * .1, L * .55, 0, .5, y - 1, y + 11, '#8f9092', 'frlt'); w.box('paint', L * .2, L * .33, .5, .52, y, y + 9.4, '#1d1e21', 'f'); w.box('paint', L * .62, L * .95, 0, .3, y - 1, y + 4.4, '#8f9092', 'frlt'); w.box('paint', L * .66, L * .9, .3, .33, y, y + 3.4, '#1d1e21', 'f'); lab(w, 'park', L * .74, y + 3.55, .6, .36)
# ── 블루핸즈 · 오토큐: 고산자로 앞벽과 파란 지붕 정비동 ──
PART[0] = '블루핸즈·기아 오토큐'; y0_ = lambda g: max(YG(*q) for q in list(g.exterior.coords)[:-1]); inn = LineString(max(geoms(SITE.buffer(-1.2)), key=lambda t: t.area).exterior.coords); a, b_ = inn.interpolate(inn.project(Point(E(700, 678)))), inn.interpolate(inn.project(Point(E(616, 848)))); m = Point(E(640, 772)); s_a, s_b = inn.project(a), inn.project(b_); pt = lambda t: (lambda p: (p.x, p.y))(inn.interpolate(s_a + (s_b - s_a) * t))
for i, (t0, t1, op) in enumerate(((0, .4, 0), (.4, .66, 1), (.66, 1, 0))):
    w = Wall(pt(t0), pt(t1)); g_ = YG(*pt((t0 + t1) / 2)); w = w if w.n[0] < 0 else Wall(pt(t1), pt(t0)); L = w.L; w.box('corrg', 0, L, -.5, .2, g_ + (4.6 if op else -.6), g_ + 7.4, None, 'frltbk')
    if i == 0: bd(w, 'hyun', L * .2, L - .2, g_ + 5.4, g_ + 6.6, .3)
    if i == 1: bd(w, 'kia', L * .1, L - .1, g_ + 5.2, g_ + 6.6, .3)
    if i == 2: w.pic('sf_blk', .6, L - .6, .24, g_, g_ + 2.6, 2); bd(w, 'kiaw', .5, L - .5, g_ + 2.7, g_ + 3.7, .3)
for k, g, h, m, r, gb in BARN:
    P = ring(g)[1]; y = min(YG(*q) for q in P); W_ = ring(g)[0]; [w.face(m, 0, w.L, 0, y - 1.0, y + h) for w in W_]
    if gb: i = int(np.argmax([w.L for w in W_])); P4 = P[i:] + P[:i]; gable(r, P4[:4], y + h, 2.2 if k == 'church' else 1.4, m)
    elif k == 'church2': P4 = P[1:] + P[:1]; gable(r, P4, y + h, 2.6, m)
    else: flat_(r, g.buffer(.5, join_style=2), y + h + .15); [w.box('paint', -.3, w.L + .3, 0, .3, y + h - .1, y + h + .15, '#8d9094', 'ftb') for w in W_]
    if k.startswith(('kia', 'bh')):
        w = max(W_, key=lambda w: (w.n[1] if k[0] == 'k' else -w.n[1]) * -1 * w.L); n = max(1, int(w.L // 5)); [w.pic('shutter', (j + .12) * w.L / n, (j + .88) * w.L / n, .05, y, y + 4.0, 1) if (j + len(k)) % 3 else w.box('paint', (j + .12) * w.L / n, (j + .88) * w.L / n, 0, .05, y, y + 4.0, '#2a2c2f', 'f') for j in range(n)]
    if k.startswith(('church', 'annex', 'store')): [w.pic('w_wht', w.L * (j + .5) / n - 1.0, w.L * (j + .5) / n + 1.0, .05, y + 1.2, y + 2.7, .67) for w in W_ for n in [max(1, int(w.L // 5))] for j in range(n) if w.L > 5]
q = E(1420, 507); w = min((w for w in ring(BARN[1][1])[0]), key=lambda w: w.n[1]); g_ = YG(*q); tx_(w, 'sorr', w.L / 2, g_ + 3.6, .8, .1); c = V3(E(1376, 455), g_ + 7.6); bar('paint', c, (c[0], c[1] + 2.4, c[2]), .16, '#e9e9e6'); bar('paint', (c[0] - .6, c[1] + 1.6, c[2]), (c[0] + .6, c[1] + 1.6, c[2]), .16, '#e9e9e6')
# 고물상: 녹슨 담과 폐지·고철 더미
rs = el(5, (592, 908), (586, 950), (588, 990), (640, 1006), (760, 1040), (842, 1042)); inS = SITE.buffer(-.9); rs = [(lambda p: (p.x, p.y))(inS.exterior.interpolate(inS.exterior.project(Point(p)))) if not inS.contains(Point(p)) else p for p in rs]
for a, b_ in zip(rs, rs[1:]): w = Wall(a, b_) if dist(a, b_) > .1 else None; g_ = min(YG(*a), YG(*b_)); w and w.box('corrg', 0, w.L, -.05, .05, g_ - .4, g_ + 2.7, None, 'frltk')
for i in range(30):
    x, z = E(_q.uniform(640, 800), _q.uniform(935, 1015)); r = _q.uniform(1.2, 2.6); P4 = PP((600, 930), (800, 930), (850, 1015), (770, 1030), (640, 998)); P4.contains(Point(x, z)) and blob(X(x), YG(x, z) + r * .2, Z(z), r, r * .75, r, _q.choice(['#c9b8a0', '#b8a48a', '#d9d4ca', '#a89078', '#8d9298', '#c4a284']))
# ── 동부수도사업소(베이지 4층, 남색 띠창)와 회색 벽돌 별관 ──
PART[0] = '동부수도사업소'; y = Y(HB['WAT']); W_ = mass(WAT, 'bpanel', y - 1.2, y + 14.6, 'groof', 1.0, '#d9d2c4'); w = max(W_, key=lambda w: w.n[1] * w.L); L = w.L
for v in W_:
    for i in range(4): v.L > 6 and [v.pic('navyw', (j + .06) * v.L / n, (j + .94) * v.L / n, .05, y + 1.1 + i * 3.5, y + 2.8 + i * 3.5, 1) for n in [max(1, round(v.L / 6))] for j in range(n)]
w.box('paint', L * .1, L * .9, 0, .05, y + 14.0, y + 14.1, '#aaa094', 'f'); tx_(w, 'arisu', L * .36, y + 13.6, 1.9, .2); w.box('paint', L * .7, L * .88, 0, .25, y + 13.2, y + 13.9, '#1c1d1f', 'frltb'); w.pic('sf_grey', L * .7, L * .8, .08, y, y + 2.8, 1); w.box('conc', L * .68, L * .82, 0, 2.0, y + 2.9, y + 3.2, None, 'frltb'); tower_cool(1197, 1100, y + 14.6, 1.6, 2)
W_ = mass(WATB, 'bpanel', y - 1.2, y + 8.0, 'blroof2', .3, '#c9ccd0'); [v.pic('winb', .8, v.L - .8, .05, y + 4.4, y + 5.8, max(1, round(v.L / 6))) for v in W_ if v.L > 5]
W_ = mass(WATG, 'lgb', y - 1.2, y + 15.0, 'groofc', .8, '#5a5a58')
for v in W_:
    if v.n[0] > .7: v.box('paint', v.L * .06, v.L * .66, 0, .05, y + 3.6, y + 14.2, '#3f4a48', 'f'); quad('wgl', *[v.P(v.L * s, .09, y + h) for s, h in ((.07, 3.7), (.65, 3.7), (.65, 14.1), (.07, 14.1))], ((0, 1), (1.3, 1), (1.3, 0), (0, 0))); v.pic('sf_blk', .5, v.L - .5, .05, y, y + 3.1, 2)
    elif v.n[1] > .7: v.pic('w_dark', v.L * .1, v.L * .3, .05, y + 9.5, y + 14.0, .5); band(v, 'winb', 1, v.L - 1, y + 1.2, y + 2.4)
    elif v.L > 5: [v.pic('w_dark', v.L * .2, v.L * .5, .05, y + 1.2 + i * 3.6, y + 2.8 + i * 3.6, 1) for i in range(4)]
# ── 골목 집 ──
WINM = {'beigew': 'w_beige', 'redb': 'w_red', 'brnb': 'w_brn', 'tilew': 'w_tile', 'cpanel': 'w_conc', 'greyb': 'w_gry', 'alu': 'w_wht', 'seam': 'w_dark'}; LANES = unary_union([l for l, _ in AL.values()])
for i, (g, nf, m, r) in enumerate(HOUSES):
    r0 = random.Random(i); W_, P = ring(g); y = min(YG(*q) for q in P); y1 = max(YG(*q) for q in P); H = y1 + 3.0 * nf + .3; door = min(range(len(W_)), key=lambda j: LANES.distance(Point((P[j][0] + P[(j + 1) % len(P)][0]) / 2, (P[j][1] + P[(j + 1) % len(P)][1]) / 2)) if W_[j].L > 3 else 1e9); hip = r in ('tile', 'blroof', 'brroof', 'slate', 'hip')
    for j, w in enumerate(W_):
        w.face(m, 0, w.L, 0, y - .7, H + (0 if hip else .8))
        if not hip: w.back(m, .1, w.L - .1, -.2, H, H + .8); w.top('paint', 0, w.L, -.2, .03, H + .8, '#cfcac0')
        if w.L < 2.6: continue
        n = max(1, int(w.L // 4.2))
        for f in range(nf):
            for q in range(n):
                c = (q + .5) * w.L / n
                if f == 0 and j == door and q == n // 2: w.box('paint', c - .55, c + .55, 0, .06, y1, y1 + 2.1, r0.choice(['#5a3a2a', '#3f5a4a', '#4a4f54', '#7a5a3a']), 'frlt'); w.box('paint', c - .9, c + .9, 0, .8, y1 + 2.3, y1 + 2.42, '#8a8d8e', 'frltb'); continue
                (r0.random() < .8) and w.pic(WINM[m], c - .95, c + .95, .04, y1 + 3 * f + .75, y1 + 3 * f + 2.35, .67)
    if hip: hipr('slate' if r == 'hip' else r, g, H, 1.6 if g.area < 700 else 2.6, .45)
    else:
        flat_({'white': 'whroof'}.get(r, r), g, H); c = g.representative_point(); f_ = Fr(c.x, c.y, r0.random() * 3); r0.random() < .7 and box3('conc', f_, -1.3, 1.0, -1.1, 1.1, H, H + 2.2); p = f_(2.1, 0, 0); g.buffer(-1.5).contains(Point(p[0] * S + OX, p[2] * S + OZ)) and r0.random() < .75 and cyl('paint', p[0], p[2], H, H + 1.2, .6, n=8, col=r0.choice(['#3f7fc4', '#d9b43a', '#3f7fc4', '#dfe1e1']))
for g, _ in HANOK:                                       # 회색 기와 한옥
    W_, P = ring(g); y = min(YG(*q) for q in P); [w.face('beigew', 0, w.L, 0, y - .6, y + 2.8) for w in W_]; [w.pic('w_old', w.L * (j + .5) / n - .9, w.L * (j + .5) / n + .9, .04, y + .9, y + 2.2, .6) for w in W_ for n in [max(1, int(w.L // 4))] for j in range(n) if w.L > 4]; hipr('giwa', g, y + 2.8, 1.9, .9)
out('shops', 'HaengdangStores')
