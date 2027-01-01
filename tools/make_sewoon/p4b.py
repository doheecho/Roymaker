# ━━ 5. 양옆 골목 건물과 바닥 ━━ 간판 순서는 거리뷰에서 본 차례(북 → 남)
try: import cv2; SKY = cv2.imread(os.environ.get('SKY', '/home/claude/sw/sky.jpg'))
except ImportError: SKY = None
R_ = np.random.default_rng(11); f_ = 2252 / 1400; K_2 = 1.26 / f_; RC = os.path.join(HERE, 'roofs.json'); RJ = json.load(open(RC)) if os.path.exists(RC) else {}; kit.PART[0] = '골목 가게'
def roofcol(p):
    key = f'{p[0]:.0f},{p[1]:.0f}'
    if key in RJ: return RJ[key]
    if SKY is None: return '#8f8d88'
    x, y = int((p[0] + 3998) / K_2 + 588 * f_), int((p[1] + 2062) / K_2 + 671 * f_); a = SKY[y - 5:y + 6, x - 5:x + 6].reshape(-1, 3); c = np.median(a, 0)[::-1] if a.size else np.array((138, 140, 140))
    if a.size == 0 or c[0] > 215 and c[2] < 130 or c.max() - c.min() > 120: c = np.array((138, 140, 140))
    c = np.clip((c - 90) * 1.15 + 118, 62, 226).astype(int); RJ[key] = '#%02x%02x%02x' % tuple(int(v) for v in c); return RJ[key]
NO = RB.buffer(1); HS_ = Polygon([(-4159, -2372), (-4008, -2372), (-4008, -2196), (-4159, -2196)]); KD = Polygon([(-3882, -2048), (-3840, -2050), (-3836, -1996), (-3878, -1994)]); PR = Polygon([(-3836, -1778), (-3770, -1780), (-3764, -1700), (-3832, -1698)]); FIELD = Qs(42, 300, -2746, -2462).intersection(Polygon([(-3960, -2760), (-3700, -2770), (-3690, -2510), (-3945, -2466)])).difference(NO)
big = lambda g: max(geoms(g), key=lambda q: q.area).simplify(3)
OR, SW, PL, SH = (big(Qs(*q).difference(RB.buffer(2))) for q in ((-96, -43.5, -1335, -1222), (43.5, 92, -1325, -1222), (-92, -43.5, -2135, -2084), (-84, -43.5, -2505, -2440)))
EX = (HS_, KD, PR, FIELD, OR, SW, PL, SH)
SEQ = {(-1, 0): ['hong', 'kt', 'hanj', 'cctv', 'surim', 'young', 'guk', 'jongk', 'coffee', 'sams', 'dang', 'jungb', 'meok'], (-1, 1): ['haneul', 'daesin', 'silk', 'surim', 'kary'], (-1, 2): ['xx', 'daed', 'samt', 'copy', 'post', 'haneul', 'hun', 'byung', 'sungw', 'sol', 'dajung', 'donk2', 'seven', 'yurim', 'spf', 'jang', 'silk', 'sansu', 'mam', 'daej', 'menu', 'towel'],
       (-1, 3): ['geuk', 'hwang', 'ihm', 'kalg', 'kary', 'woojin', 'solom', 'honam', 'chang', 'gold', 'sgn', 'dsgn', 'illc'], (1, 1): ['samb', 'eulji', 'donk', 'haneul', 'surim', 'taey', 'obok', 'samj', 'jungb'], (1, 2): ['daed', 'sol', 'byung', 'copy', 'yurim', 'donk2', 'mam', 'hun', 'silk'], (1, 3): ['jeonk', 'dwaeji', 'samh', 'ctp', 'hankk', 'kalk', 'daes', 'illc', 'bind', 'apr', 'menu', 'dsgn', 'copy'], (1, 0): ['surim']}
SPEC = dict(hong=('h4', 1), kt=('h1', 1), hanj=('h4', 1), cctv=('h1', 1), surim=('h2', 1), young=('brickO', 2), guk=('hotW', 2), coffee=('brickB', 2), jang=('brickO', 2), silk=('brickO', 2), mam=('hotW', 2), sansu=('h3', 2), daej=('hotW', 2), menu=('hotW', 2), yurim=('tileW', 4), samh=('tileW', 3), ctp=('tileW', 4), jeonk=('brickB', 3), xx=('brickO', 3), sol=('h1', 2), chang=('h2', 3), gold=('h2', 3), sgn=('h4', 3), solom=('h1', 3), hankk=('h3', 2), illc=('brickO', 3), post=('h1', 3), jongk=('brickD', 2), sams=('h2', 1))
KIND = dict(jewel=('gold', 'jew2'), cafe=('coffee', 'xx', 'mam', 'illc', 'hankk'), food=('guk', 'jongk', 'meok', 'sol', 'dajung', 'donk2', 'jang', 'sansu', 'hun', 'byung', 'sungw', 'geuk', 'hwang', 'dwaeji', 'kalk', 'daes', 'honam'), print=('silk', 'samh', 'ctp', 'woojin', 'chang', 'dsgn', 'bind', 'apr', 'copy', 'yurim', 'kary'), elec=('hong', 'kt', 'hanj', 'cctv', 'young', 'sams', 'jungb', 'obok', 'eulji'), lamp=('surim', 'taey', 'daesin'), flower=('spf',), box=('daed', 'daej', 'menu', 'towel', 'seven', 'solom', 'post'), real=('samt',), tool=('samb', 'samj', 'donk', 'kalg', 'dang'), lobby=('haneul',)); KOF = {k: a for a, L in KIND.items() for k in L}
VERT = {k for k, v in btex.SG.items() if v[4] > v[3] * 1.5}
def house(w, n, m, g, h, k, kd, blue=False):             # 길 쪽 앞면
    L = w.L; fh = 3.2; f1 = g + 3.95; rows = n - 1; nb = max(1, round(L / 3.1)); wk = {'brickO': 'w2', 'brickB': 'd2', 'brickD': 'w2', 'tileW': 'd2', 'hotW': 'dark', 'h3': 'd2'}.get(m, pick(['w2', 'w2g', 'al4', 'ofc'])); ww = min(L / nb - .7, 2.3); holes(w, m, 0, L, f1, h, grid(.2, L - .2, nb, ww, f1, fh, .8, 1.35, rows, wk), .13, sill='#cfccc2')
    a, b = .35, L - .35; holes(w, m, 0, L, g - .6, f1, [(a, b, g + .05, g + 2.95, None)], .35); v_ = k in VERT; nd = 2 if L > 9 else 1; d = (b - a) / nd; [shop(w, kd if i == 0 else pick(['shut', 'glass', 'print', 'box']), a + d * i, a + d * (i + 1), g + .05, g + 2.95, -.35) for i in range(nd)]; w.box('paint', a, b, -.35, -.26, g, g + .3, '#5c5f60', 'ft')
    if v_: sign(k, w, L - .1 - btex.SG[k][3] / 2, g + 3.0 if n > 1 else g + 1, .14); sg(pick(['copy', 'surim', 'haneul']), w, (L - 1.6) / 2, g + 3.02, .2, L - 2.4, .9)
    else: sg(k, w, L / 2 if nd == 1 else a + d * .72 if L > 13 else L / 2, g + 3.0, .22, L - .5, 1.05)
    if blue or R_.random() < .42: c = '#2f6fc0' if blue else ['#3a62a8', '#b8433a', '#3f7f5c', '#c98a3a', '#8a8d90'][R_.integers(5)]; awn(w, a, b, g + 2.98, 1.5 if blue else 1.0, .45, c, '#e8e6df' if R_.random() < .25 and not blue else None)
    w.box('concG', -.02, L + .02, 0, .1, h - .28, h + .02, None, 'ftb'); w.box('concG', 0, L, 0, .06, f1 - .08, f1 + .1, None, 'ftb')
    two_ = rows and R_.random() < .5 and L > 7
    for j in range(1 if two_ else 0, rows):
        for i in range(nb - 1):
            if R_.random() < .35: ac(w, .2 + (L - .4) / nb * (i + 1), f1 + fh * j + .3, .02, True, .85)
    pipe(w, .12, g, h, .09, .05, '#b2b4b1'); hp(w, 0, L, f1 - .25, .06, .018, '#2c2e30')
    if two_: q = [x for x in ('samt', 'copy', 'kary', 'sgn', 'bind', 'chr', 'mn', 'hoji') if x != k]; sg(q[R_.integers(len(q))], w, L * .5, f1 + .12, .12, min(5, L - 2), .68)
def lot(s, u0, u1, z0, z1, bi, row):
    a, b = (u0, u1) if s > 0 else (-u1, -u0); q = Q(a, b, z0, z1)
    if q.intersects(NO) or any(q.intersects(v.buffer(2)) for v in EX): return 0
    c = P((a + b) / 2, (z0 + z1) / 2); L = SEQ[s, bi]; i = CNT.get((s, bi), 0); k = L[i % len(L)] if row == 0 else None; sp = SPEC.get(k); m, n = sp or (['brickO', 'brickB', 'h1', 'h2', 'h4', 'brickD', 'tileW', 'h0', 'h3'][R_.integers(9)], int(R_.choice([2, 2, 3, 3, 4] if row == 0 else [1, 1, 2, 2, 3])))
    if row == 0: CNT[s, bi] = i + 1
    g = min(yg(p) for p in q.exterior.coords) - .05; h = g + 3.95 + 3.2 * (n - 1) + (.75 if n == 1 else .4); rc = roofcol(c); blue = k in ('hong', 'kt', 'hanj', 'cctv', 'surim') and bi == 0
    for w in walls(q):
        o_ = Point(w.raw(w.L / 2, 5)); fr = (row == 0 and w.n[0] * s < -.7)
        if fr: house(w, n, m, g, h, k, KOF.get(k, 'glass'), blue)
        else:
            road = RB.buffer(6).contains(o_); w.face(m if road or m[0] == 'b' else 'h2', 0, w.L, g - .6, h, 0, v0=0)
            for j in range(n):
                for x in np.arange(1.6, w.L - 1.6, 4.2): R_.random() < (.75 if road else .4) and win(w, pick(['w2', 'small', 'd2']), x, x + 1.3, g + 1.3 + 3.2 * j, g + 2.35 + 3.2 * j, .015)
            if R_.random() < .5: ac(w, w.L * .5, g + .5, .02); pipe(w, w.L * .3, g, h, .07, .05, '#9ea19f')
    flat('paint', q, h, rc); [w.box('concG', 0, w.L, -.14, .03, h, h + .55, None, 'ftk') for w in walls(q)]
    r = R_.random()
    if r < .4: post(m, c, 0, 2.3, 2.3, h, h + 2.4, None, 'frltk')
    elif r < .7: cyl('paint', c, h + .3, h + 1.9, .75, .75, 10, '#4f86b8')
    if R_.random() < .5: w = cw((c[0] + 3, c[1] + 2), pick([0, pi]), 2); [ac(w, .5 + i, h + .1, 0, False, .9) for i in range(2)]
    return 1
CNT = {}
for s in (1, -1):
    for bi, (a, b) in enumerate(BLK):
        for row, (u0, d) in enumerate(((W0 + .5, 20), (W0 + 25, 22))):
            z = a + 2
            while z < b - 5:
                l = float(R_.uniform(11, 16.5))
                if not lot(s, u0, u0 + d + float(R_.uniform(-3, 2)), z, min(z + l, b) - .5, bi, row): z += 3; continue
                z += l + (4 if R_.random() < .1 else 0)
for s in (1, -1):                                         # 데크 바깥 보도 블록
    for a, b in BLK:
        for z in np.arange(a, b, 12):
            q = Qs(*sorted((0, s * 42.4)), z, min(z + 12, b)).difference(NO.buffer(-2.3)).difference(HS_).difference(Qs(-19.5, 17, -2750, -2640)).difference(FIELD)
            for g in geoms(q, 2): flat('paveG', g, lambda x, y: np.array([yg(p) + .02 for p in zip(x, y)]))
    for bi, (a, b) in enumerate(BLK):                     # 길가 살림: 시선유도봉·오토바이 대신 짐수레와 상자, 전봇대
        for z in np.arange(a + 12, b - 8, 23):
            u = s * 40.4; p = P(u, z); y = yg(p)
            if NO.contains(Point(p)) or any(v.buffer(3).contains(Point(p)) for v in (HS_, FIELD)): continue
            cyl('concG', p, y - .3, y + 8.6, .16, .11, 10, None, False); w = cw(p, 0, 1.8); w.box('concG', 0, 1.8, -.05, .05, y + 7.6, y + 7.72, None, 'frltkb'); cyl('paint', P(u + .8, z), y + 6.3, y + 7.3, .26, .26, 10, '#8d9294'); [tube(V(u + k, z, y + 7.7), V(u + k, z + 23, yg(P(u, z + 23)) + 7.7), .015, '#222324', 4) for k in (-1, 0, 1) if z + 23 < b - 8]
            if R_.random() < .6: q = P(u - s * .6, z + 6); [post('paint', (q[0], q[1] + i * 1.3), 0, .6, .5, y, y + .42 * (1 + i % 2), ['#b9986a', '#a8865a', '#2f5f9c', '#d8692c'][R_.integers(4)], 'frltk') for i in range(3)]
for g in geoms(FIELD): flat('dirt', g, lambda x, y: np.array([yg(p) - .1 for p in zip(x, y)]), cell=24); fence(list(g.exterior.coords), 'alu', 2.6, lambda x, z: yg((x, z)) - .2)      # 세운4구역 빈터
# ── 퇴계로 모퉁이: 주황 판넬 9층 ──
def level(g, n, fh, face): y = min(yg(p) for p in g.exterior.coords) - .2; h = y + n * fh + 1; [face(w, y, h) for w in walls(g)]; return y, h
def orange(w, y, h):
    L = w.L; south = w.n[1] > .35 or w.n[0] > .6 and w.L < 25; m = 'orange' if w.n[1] > .2 else 'strip'; f1 = y + 4.6; w.face('brickD', 0, L, y - .5, f1, -.02, v0=0); nb = max(1, round(L / 4)); H = [(.25, L - .25, f1 + 3.3 * j + 1.75, f1 + 3.3 * j + 3.1, 'ofc' if m == 'strip' else 'dark') for j in range(8)]; holes(w, m, 0, L, f1, h, H, .18)
    [w.box('paint', L / nb * i - .05, L / nb * i + .05, 0, .12, f1, h, '#e9e7e0', 'frl') for i in range(nb + 1)]; L > 12 and [shop(w, pick(['glass', 'food', 'cafe']), .8 + (L - 1.6) / 3 * i, .6 + (L - 1.6) / 3 * (i + 1), y + .1, y + 3.2, .02) for i in range(3)]
    if m == 'orange' and L > 12: sg('clin', w, L / 2, f1 + 3.3 + 1.9, .15, L - 1, 1.0); sg('uro', w, L / 2, f1 + 1.9, .15, L - 1, 1.0); sg('wang', w, L * .25, y + 3.4, .1, L * .4); sg('kfc', w, L * .72, y + 3.4, .1, L * .4)
    w.box('hotW', 0, L, -.2, .1, h, h + .8, None, 'ftk'); [w.box('paint', x, x + .1, -.3, -.2, h, h + 3.2, '#9a9c9e', 'frlk') for x in np.arange(.3, L, 3)]; [w.box('paint', 0, L, -.2 - .45 * i, -.1 - .45 * i, h + 3.2, h + 3.35, '#a5a7a9', 'fktb') for i in range(5)]
y, h = level(OR, 9, 3.3, orange); flat('rfC', OR, h)
def sungw(w, y, h):
    L = w.L; f1 = y + 4.3; w.face('gran', 0, L, y - .5, f1, -.02, v0=0); fr = L > 14 and (w.n[1] > .35 or w.n[0] < -.6); nb = max(1, round(L / 4.2)); d = L / nb; holes(w, 'gran', 0, L, f1, h, [(d * i + .35, d * (i + 1) - .1, f1 + 3.5 * j + .5, f1 + 3.5 * j + 3.1, 'pjc') for i in range(nb) for j in range(4) if fr and (i + j) % 5 != 4] + ([(L * .3, L * .7, f1 + 3.5 * j + 1, f1 + 3.5 * j + 2.4, 'ofc') for j in range(4)] if not fr and L > 5 else []), .25)
    if fr: shop(w, 'print', .6, L - .6, y + .1, y + 3.1, .01); sg('sungw1', w, L / 2, y + 3.2, .2, L - .6); letters(w, 'SUNGWONADPIA', FN['ARCH'], .95, L / 2, h - .9, .05, .14, '#3a4a6a', mw=L - 2)
    w.box('gran', 0, L, -.2, .1, h, h + .9, None, 'ftk')
y, h = level(SW, 5, 3.5, sungw); flat('rfG', SW, h); [blob(X(x), h, Z(z), .8, 1.6, pick(GRN)) for x, z in list(SW.buffer(-4).exterior.coords)[:8]]
def plusb(w, y, h):
    L = w.L; f1 = y + 4.0; fr = L > 12 and (w.n[1] > .5 or w.n[0] > .7); nb = max(1, round(L / 2.6)); d = L / nb; w.face('brickB' if fr else 'h4', 0, L, y - .5, f1, -.02, v0=0); holes(w, 'hotW', 0, L, f1, h, [(d * i + .5, d * (i + 1) - .5, f1 + 3.4 * j + .6, f1 + 3.4 * j + 2.8, 'd2') for i in range(nb) for j in range(4)] if fr else [], .3)
    if fr: [shop(w, k, .5 + (L - 1) / 3 * i, .3 + (L - 1) / 3 * (i + 1), y + .1, y + 3.0, .01) for i, k in enumerate(('lamp', 'lamp', 'led'))]; sg('plus2', w, L * .3, y + 3.1, .12, L * .5); sg('daesin', w, L * .78, y + 3.1, .12, L * .38); sg('plus', w, L / 2, f1 + 6.8, .1, L - 1)
    w.box('hotW', 0, L, -.2, .08, h, h + 1, None, 'ftk')
y, h = level(PL, 5, 3.4, plusb); flat('rfC', PL, h)
def sehyun(w, y, h):
    L = w.L; f1 = y + 4.0; fr = L > 12 and (w.n[1] > .5 or w.n[0] > .7); nb = max(1, round(L / 2.8)); d = L / nb; w.face('h2', 0, L, y - .5, f1, -.02, v0=0); holes(w, 'concW', 0, L, f1, h, [(d * i + .7, d * (i + 1) - .7, f1 + 3.2 * j + .9, f1 + 3.2 * j + 2.4, 'w2') for i in range(nb) for j in range(3)] if fr else [], .2, col='#c23a34')
    if fr: [shop(w, 'tool', .4 + (L - .8) / 3 * i, .2 + (L - .8) / 3 * (i + 1), y + .1, y + 3.0, .01) for i in range(3)]; sg('sehy', w, L / 2, f1 + 2.5, .15, L - 1); awn(w, .3, L - .3, y + 3.2, 1.3, .4, '#2f5fb0'); letters(w, '공구가방', FN['HAN'], .9, L / 2, f1 + 6.0, .05, .08, '#f6f3ea')
    w.box('concW', 0, L, -.2, .08, h, h + .9, '#c23a34', 'ftk')
y, h = level(SH, 4, 3.2, sehyun); flat('rfC', SH, h)
# ── 고층(주변 새 건물) ──
def tower(g, n, tex, roof, k, sides):
    y = min(yg(p) for p in g.exterior.coords) - .3; h = y + 1 + 3 * n
    for w in walls(g): w.face('gran', 0, w.L, y - .5, y + 7); w.L > 8 and shop(w, 'lobby', 1, w.L - 1, y + .3, y + 3.8, .02); w.face(tex, 0, w.L, y + 7, h, v0=y + 7); w.box('paint', 0, w.L, -.3, .04, h, h + 1.2, '#dfe2e2', 'ftk')
    flat(roof, g, h); c = g.centroid.coords[0]; post('hotW', c, 0, 8, 7, h, h + 4, None, 'frltk')
    for w in walls(g):
        if w.n[0] * sides > .7 and w.L > 12: sign(k, w, w.L / 2, h - 3, .1); return
tower(Polygon([(-4159, -2364), (-4012, -2366), (-4010, -2330), (-4050, -2328), (-4156, -2324)]), 26, 'twr', 'rfC', 'hill', 1); tower(Polygon([(-4056, -2300), (-4018, -2300), (-4015, -2200), (-4053, -2198)]), 26, 'twr', 'rfC', 'hill', 1); flat('paveG', unary_union([HS_, box(-4010, -2372, -3975, -2196).difference(Qs(-42.4, 60, -2400, -2180))]).buffer(.05).difference(NO.buffer(-2.3)), lambda x, y: np.array([yg(p) for p in zip(x, y)]), cell=20)
tower(KD, 15, 'twr', 'rfC', 'kukdo', -1); tower(PR, 26, 'twr', 'rfC', 'pru', -1); [tree(P(s * 41, z), yg(P(s * 41, z)) - .1, 6) for s, L in ((-1, (-2350, -2336, -2322, -2308, -2294, -2280, -2266, -2252)),) for z in L]
if SKY is not None: json.dump(RJ, open(RC, 'w'))
_all = {m: [np.array(v) for v in g] for m, g in G.items()}
for k, q in (('alleyN', lambda z: z < -2070), ('alleyS', lambda z: z >= -2070)):      # 을지로를 경계로 나눈다
    G.clear()
    for m, g in _all.items():
        t = q(g[0][:, 2].reshape(-1, 3).mean(1) * S).repeat(3)
        if t.any(): G[m] = tuple([tuple(v) for v in a[t]] for a in g)
    done(k, 'Sewoon' + k)
