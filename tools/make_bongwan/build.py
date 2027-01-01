# 삼성본관 일대 모델: python3 build.py 출력폴더 → land.glb(땅·건물·나무), signs.glb(바꿔 끼우는 간판), shop_slots.json
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
import ground as GR, tex as TXM, signs as SG, kit
from kit import *
from ground import *
from shapely.geometry.polygon import orient
from shapely import affinity as AF
O_ = sys.argv[1]; WALL = TXM.WALL; kit.TX.update(TXM.webp()); _q = random.Random(11)
im = TXM.noise(TXM.Image.new('RGB', (128, 128), (238, 238, 238)), 16, 60); _b = TXM.io.BytesIO(); im.save(_b, 'WEBP'); kit.TX['leaf'] = (_b.getvalue(), (1, 1))
pl = lambda p: (X(p[0]), Z(p[1]))
def ring(g): return [pl(p) for p in list(orient(Polygon(g.exterior), -1).exterior.coords)[:-1]]      # 바깥에서 보아 왼→오른
def edges(g): P = ring(g); return [(a, b) for a, b in zip(P, P[1:] + P[:1]) if dist(a, b) > .05]
def walls(g, y0, y1, m, fh=3.9, bay=3.2, cont=False, only=None, top=None):      # 벽 무늬: 층 높이 fh, 칸 폭 bay. cont = 굽은 벽을 이어 붙임
    nb, nf = WALL.get(m, (0, 0)); u0 = 0
    for a, b in edges(g):
        L = dist(a, b)
        if only and not only((-(b[1] - a[1]) / L, (b[0] - a[0]) / L), L): continue
        if not nb: w, h = kit.TX[m][1] if m in kit.TX else (1, 1); quad(m, (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), ((u0 / w, (y1 - y0) / h), ((u0 + L) / w, (y1 - y0) / h), ((u0 + L) / w, 0), (u0 / w, 0)), top); u0 += L; continue
        n = L / bay if cont else max(1, round(L / bay)); k = u0 if cont else _q.randrange(nb); v = (y1 - y0) / fh; u0 = k + n if cont else 0
        if L < 1.2 and not cont: n = .1; k = 0
        quad(m, (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), ((k / nb, v / nf), ((k + n) / nb, v / nf), ((k + n) / nb, 0), (k / nb, 0)))
def flat(m, g, y, col=None):
    w, h = kit.TX[m][1] if m in kit.TX else (1, 1)
    for q in geoms(g, .01):
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            P = [(X(a), y, Z(b)) for a, b in list(t.exterior.coords)[:3]]
            if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] < 0: P = P[::-1]
            tri(m, *P, [(p[0] / w, p[2] / h) for p in P], col)
inset = lambda g, m: max(geoms(g.buffer(-m * S, join_style=2), 0) or [g], key=lambda q: q.area)
def belt(g, y0, y1, out, col): r = g.buffer(out * S, join_style=2); walls(r, y0, y1, 'paint', top=col); flat('paint', r, y1, col); [quad('paint', (a[0], y0, a[1]), (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0, b[1])) for a, b in ()]; [quad('paint', (b[0], y0, b[1]), (a[0], y0, a[1]), (pa[0], y0, pa[1]), (pb[0], y0, pb[1]), None, col) for (a, b), (pa, pb) in zip(edges(r), edges(g)) if len(edges(r)) == len(edges(g))]
def roof(g, y, h=1.1, col='#d8d5cc', m='roof', t=.4):    # 옥상 + 난간벽
    i = inset(g, t); flat(m, i, y); walls(g, y, y + h, 'paint', top=col); flat('paint', Polygon(g.exterior).difference(i), y + h, col); [quad('paint', (b[0], y, b[1]), (a[0], y, a[1]), (a[0], y + h, a[1]), (b[0], y + h, b[1]), None, col) for a, b in edges(i)]
def pent(g, y, k=.5, h=4, m='louver', d=(0, 0)): r = AF.translate(AF.scale(Polygon(g.minimum_rotated_rectangle.exterior).intersection(g), k, k), *d); walls(r, y, y + h, m); flat('roof', r, y + h)
def mark(m, c, y, w, h, ang): f = Fr(c[0], c[1], ang); quad(m, f(-w / 2, h / 2, y), f(w / 2, h / 2, y), f(w / 2, -h / 2, y), f(-w / 2, -h / 2, y), ((0, 1), (1, 1), (1, 0), (0, 0)))
def units(g, y, n):
    i = inset(g, 3); b = i.bounds
    for _ in range(n * 4):
        p = (_q.uniform(b[0], b[2]), _q.uniform(b[1], b[3]))
        if n and i.contains(Point(p).buffer(3)): box3('paint', Fr(*p, .3), -1, 1, -.6, .6, y, y + 1.4, _q.choice(['#dfe1e1', '#c9cccc']), 'nsewt'); n -= 1
def low(g): x, z = np.array(g.exterior.segmentize(4).coords).T; return Y(float(ghv(x, z).min())) - 1.2
by_ = lambda k: Y(PAD[k]['h'] + LIFT)
def angle(g): P = list(g.minimum_rotated_rectangle.exterior.coords); a, b = (P[0], P[1]) if dist(P[0], P[1]) > dist(P[1], P[2]) else (P[1], P[2]); return -atan2(b[1] - a[1], b[0] - a[0])
# ── 간판 ──
PG, _bytes, CELLS = SG.atlas(); SQ = []
def face(g, d, mn=3):                                   # d(동, 남)를 보는 벽
    d = np.array(d, float) / hypot(*d); return max((e for e in edges(g) if dist(*e) > mn), key=lambda e: (lambda L: (-(e[1][1] - e[0][1]) * d[0] + (e[1][0] - e[0][0]) * d[1]) / L + min(L, 30) * .004)(dist(*e)))
def put(k, e, t, y, w=None, h=None, off=.18, shop='기타'):      # 벽 e의 t(0~1 왼→오른) 자리에 가운데를 맞춰 단다. 폭 w나 높이 h(m)
    c = CELLS[k]; r = c[3] / c[4]; w, h = (w, w / r) if w else (h * r, h); a, b = e; L = dist(a, b)
    if w > L - .2: w, h = L - .2, (L - .2) / r
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0]); s = min(max(L * t, w / 2 + .1), L - w / 2 - .1); SQ.append((k, a[0] + u[0] * s + n[0] * off, y, a[1] + u[1] * s + n[1] * off, w, h, *n, shop)); return s, w, h
def board(k, e, t, y, h, shop, col='#4a4d50', th=.16):   # 판이 있는 가게 간판
    s, w, h = put(k, e, t, y, h=h, off=th + .03, shop=shop); a, b = e; L = dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0]); P = lambda q, o, yy: (a[0] + u[0] * q + n[0] * o, yy, a[1] + u[1] * q + n[1] * o); q0, q1 = s - w / 2 - .06, s + w / 2 + .06; y0, y1 = y - .06, y + h + .06
    quad('paint', P(q0, th, y0), P(q1, th, y0), P(q1, th, y1), P(q0, th, y1), None, col); quad('paint', P(q0, th, y1), P(q1, th, y1), P(q1, 0, y1), P(q0, 0, y1), None, col); quad('paint', P(q0, 0, y0), P(q1, 0, y0), P(q1, th, y0), P(q0, th, y0), None, col); quad('paint', P(q0, 0, y0), P(q0, th, y0), P(q0, th, y1), P(q0, 0, y1), None, col); quad('paint', P(q1, th, y0), P(q1, 0, y0), P(q1, 0, y1), P(q1, th, y1), None, col)
def stand(k, p, d, w, shop, y=.35, m='granl', back=True):      # 표지석: raw 자리 p, 보는 쪽 d
    c = CELLS[k]; h = w * c[4] / c[3]; d = np.array(d, float) / hypot(*d); a = atan2(d[0], d[1]); f = Fr(*p, a); g = Y(gh(*p)); box3(m, f, -w / 2 - .2, w / 2 + .2, -.25, .25, g - .5, g + y + h + .2, None, 'nsewt')
    for s in ((1, -1) if back else (1,)): q = f(0, .28 * s, 0); SQ.append((k, q[0], g + y, q[2], w, h, sin(a) * s, cos(a) * s, shop))
def canopy(e, t, w, dep, y, col='#5b6063', th=.35):
    a, b = e; L = dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); f = Fr(0, 0, -atan2(u[1], u[0])); s = L * t; f.o = (a[0] + u[0] * s, a[1] + u[1] * s); box3('paint', f, -w / 2, w / 2, 0, dep, y, y + th, col, 'nsewtb'); return f
# ── 바닥 ──
for m, T_, f in tiles():
    w, h = kit.TX[m][1]; p = T_.reshape(-1, 2); hh = np.asarray(f(p[:, 0], p[:, 1])).reshape(-1, 3)
    for t, v in zip(T_, hh):
        P = [(X(a), Y(c), Z(b)) for (a, b), c in zip(t, v)]
        if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] < 0: P = P[::-1]
        tri(m, *P, [(q[0] / w, q[2] / h) for q in P])
# ══ 건물 ══
SE, NE_, E_, W_D, S_, N_ = (1, 1), (1, -1), (1, .3), (-1, -.3), (-.3, 1), (.3, -1)
# 삼성본관: 깊게 파인 네모 창 27층, 필로티 로비
g = B['main']; y = by_('main0'); y0 = low(g); i = inset(g, 2.6); H = y + 8 + 24 * 3.95; walls(i, y0, y + 8, 'lobby', 8, 3); walls(g, y + 8, H, 'main', 3.95, 3.3); flat('paint', g, y + 8.02, '#cfc7b6'); [quad('paint', (b[0], y + 8, b[1]), (a[0], y + 8, a[1]), (c[0], y + 8, c[1]), (d[0], y + 8, d[1]), None, '#b9b1a1') for (a, b), (c, d) in zip(edges(g), edges(i))]
walls(g, H, H + 2.2, 'paint', top='#e3dccb'); roof(g, H + 2.2, 1.2, '#e3dccb'); mark('court', Cc_ if 0 else (g.centroid.x, g.centroid.y), H + 2.3, 22, 32, angle(g) + pi / 2)
for a, b in edges(g):
    n = round(dist(a, b) / 6.6)
    for j in range(n + 1): t = j / n; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); q = np.array(p) + (np.array(pl((g.centroid.x, g.centroid.y))) - p) * .035; cyl('paint', q[0], q[1], y0, y + 8, .75, n=8, col='#ded6c5', cap=False)
belt(g, y + 7.4, y + 9.9, .2, '#e6dfcf'); e = face(g, E_); f = canopy(e, .5, 16, 4, y + 5.2, '#6b655a'); put('mnE', e, .5, y + 7.8, w=11, off=.45, shop='삼성본관'); put('mnE', face(g, S_), .5, y + 7.8, w=11, off=.45, shop='삼성본관'); ei = face(i, E_); board('mnT', ei, .2, y + 4.3, .9, '삼성본관'); ei = face(i, S_); board('mnS', ei, .7, y + 3.6, 1.2, '삼성본관'); put('mnL', ei, .38, y + 3.5, w=1.5, shop='삼성본관'); board('mnH', face(i, N_), .5, y + 3.6, 1.0, '삼성본관'); stand('mnP', D(1052, 35), E_, 5, '삼성본관'); board('mnS', face(i, W_D), .6, y + 3.6, 1.0, '삼성본관')
# 태평로빌딩: 흰 세로 핀 유리 상자 26층
g = B['tpr']; y = by_('tpr'); y0 = low(g); H = y + 7 + 24 * 4; i = inset(g, 1.6); walls(i, y0, y + 7, 'lobby', 7, 3); belt(g, y + 6.6, y + 7.2, .15, '#dfe4e7'); walls(g, y + 7, H, 'tprg', 4, 3.1); [quad('paint', (b[0], y + 6.6, b[1]), (a[0], y + 6.6, a[1]), (c[0], y + 6.6, c[1]), (d[0], y + 6.6, d[1]), None, '#c3c8cb') for (a, b), (c, d) in zip(edges(g), edges(i))]; roof(g, H, 3.2, '#dce4ea'); pent(g, H, .55, 2.8)
for p in ring(inset(g, .7)): cyl('paint', *p, y0, y + 7, .7, n=8, col='#d5d9dc', cap=False)
put('tpE', face(i, E_), .5, y + 4.6, w=9, shop='태평로빌딩'); stand('tpP', D(1182, -262), E_, 4, '태평로빌딩')
# 부영태평빌딩(옛 삼성생명): 붉은 화강석·검은 띠창, 둥근 모서리 탑 + 둥근 저층
g = B['bt0']; y = by_('bt0'); y0 = low(g); c = (g.centroid.x, g.centroid.y); pod = g.buffer(-4).buffer(4, 8).simplify(.25); tw = AF.rotate(box(c[0] - 46, c[1] - 24, c[0] + 46, c[1] + 24), -22).buffer(-15).buffer(15, 6); tw = AF.translate(tw, -1, -5).intersection(pod.buffer(-3)).buffer(-8).buffer(8, 6).simplify(.15)
walls(pod, y0, y + 5.5, 'redg'); [walls(pod, y + .2, y + 4.6, 'lobby', 4.4, 3.4, True)]; PH = y + 5.5 + 5 * 4.1; walls(pod.buffer(.05), y + 5.5, PH, 'life', 4.1, 3.2, True); walls(pod.buffer(.06), y + 4.6, y + 5.5, 'redg'); roof(pod, PH, 1.2, '#74413a'); H = y + 5.5 + 25 * 4.05; walls(tw, PH, H, 'life', 4.05, 3.2, True); walls(tw, H, H + 5, 'redg'); roof(tw, H + 4, 1.3, '#6b3a34', 'roofg'); mark('heli', (tw.centroid.x, tw.centroid.y), H + 4.1, 18, 18, .38)
tv = Polygon(tw.exterior).simplify(1.2); put('btR', face(tv, SE, 8), .5, H + 1.0, w=17, off=.9, shop='부영태평빌딩'); pv = pod.simplify(2.5); e = face(pv, (1, .1), 8); put('btR', e, .5, y + 5.7, w=11, off=.8, shop='부영태평빌딩'); board('btI', face(pv, S_, 8), .5, y + 3.9, 1.1, '부영태평빌딩', th=.9); board('btC', face(pv, N_, 5), .5, y + 3.9, 1.0, '부영태평빌딩', th=.9); stand('btP', D(884, 268), E_, 5, '부영태평빌딩', m='redg')
# 우정아트센터: 둥근 낮은 전시관
g = B['woo'].buffer(-3).buffer(3, 6).simplify(.3); y = by_('woo'); y0 = low(g); walls(g, y0, y + 9.5, 'granl'); walls(g.buffer(.06), y + .2, y + 4.4, 'lobby', 4.2, 3.2, True); roof(g, y + 9.5, .8, '#cfcac0'); pent(g, y + 9.5, .45, 2.5); put('woE', face(g.simplify(3), E_, 5), .5, y + 6, w=8, off=.9, shop='부영태평빌딩')
# 신한은행 본점: 밝은 돌띠·푸른 띠창 23층, 모서리 깎음
g = B['shin']; y = by_('shin'); y0 = low(g); t = g.buffer(-6, join_style=2).buffer(6, join_style=3); t = max(geoms(t, 0), key=lambda q: q.area); i = inset(t, 2.4); walls(i, y0, y + 6, 'lobby', 6, 3); H = y + 6 + 20 * 4.05; walls(t, y + 6, H, 'shin', 4.05, 3.3); [quad('paint', (b[0], y + 6, b[1]), (a[0], y + 6, a[1]), (c_2[0], y + 6, c_2[1]), (d_2[0], y + 6, d_2[1]), None, '#bdb5a8') for (a, b), (c_2, d_2) in zip(edges(t), edges(i)) if len(edges(t)) == len(edges(i))]; flat('paint', t, y + 6.02, '#cfc7ba')
walls(t, H, H + 1.6, 'granl'); walls(inset(t, .25), H + 1.6, H + 4.2, 'louver'); walls(t, H + 4.2, H + 8.4, 'granl'); roof(t, H + 7.6, .9, '#dcd4c8'); pent(t, H + 7.6, .4, 3); flat('paint', t, H + 1.61, '#c9c1b4')
for p in ring(inset(t, .9)): cyl('paint', *p, y0, y + 6, .8, n=8, col='#dcd5c9', cap=False)
for a, b in edges(inset(t, .9)): [cyl('paint', a[0] + (b[0] - a[0]) * j / 6, a[1] + (b[1] - a[1]) * j / 6, y0, y + 6, .7, n=8, col='#dcd5c9', cap=False) for j in range(1, 6) if dist(a, b) > 20]
for d in (S_, N_): e = face(t, d, 9); s, w, _ = put('shR', e, .56, H + 4.5, w=17, shop='신한은행'); put('shL', e, (s - w / 2 - 2.6) / dist(*e), H + 4.5, w=3.9, shop='신한은행')
e = face(t, S_, 9); f = canopy(e, .7, 22, 5, y + 4.3, '#26282b', .95); a = f(0, 5, 0); n = np.subtract(f(0, 1, 0), f(0, 0, 0)); SQ.append(('shE', a[0] + n[0] * .05, y + 4.35, a[2] + n[2] * .05, 8.8, .82, n[0], n[2], '신한은행')); board('shC', face(i, E_), .5, y + 3.2, .9, '신한은행'); stand('soP', D(760, 560), S_, 2.4, '신한은행')
# 대한상공회의소
yT = Y(TERH + LIFT); gA, gB_, gC, gD = B['kcA'], B['kcB'], B['kcC'], B['kcD']; KU = unary_union([gA, gB_]).buffer(.4).buffer(-.4)
y0 = Y(-25.5); FH = 4.1; yA = yT + 5; HA_ = yA + 10 * FH; i = inset(gA, 2.2)
NEf = lambda n, L: n[0] * .55 - n[1] * .84 > .7
walls(i, y0, yA, 'lobby', 5, 3); flat('paint', gA, yA, '#6b6f72'); [quad('paint', (b[0], yA, b[1]), (a[0], yA, a[1]), (c[0], yA, c[1]), (d[0], yA, d[1]), None, '#8a8e90') for (a, b), (c, d) in zip(edges(gA), edges(i)) if len(edges(gA)) == len(edges(i))]
for a, b in edges(inset(gA, .9)): [cyl('paint', a[0] + (b[0] - a[0]) * j / 5, a[1] + (b[1] - a[1]) * j / 5, y0, yA, .7, n=8, col='#8f9193', cap=False) for j in range(5) if dist(a, b) > 12]
walls(gA, yA, HA_, 'kcg', FH, 3.6, only=lambda n, L: not NEf(n, L)); walls(gA, yA, HA_, 'kcf', FH, 3.4, only=NEf); roof(gA, HA_, .9, '#9fb7b8', 'grass')
cr = inset(gA, 1.4); cr = cr.buffer(-9).buffer(9, 6).simplify(.2); walls(cr, HA_, HA_ + 9.6, 'kcf', 4.8, 3.2, True); belt(cr, HA_ + 9.4, HA_ + 10.2, .5, '#8f8b84'); pent(cr, HA_ + 10.2, .5, 2.6)      # 물러난 둥근 꼭대기(돌기둥)
e = face(cr, SE, 15); s, w, _ = put('kcR', e, .58, HA_ + 5.6, w=23, off=.35, shop='대한상공회의소'); put('kcL', e, (s - w / 2 - 2.4) / dist(*e), HA_ + 5.6, w=3.6, off=.35, shop='대한상공회의소')
def recess(e, t0, t1, ya, yb, m='lobby', dep=.5, frame='#77797c', fw=1.6, fl=4.1):      # 움푹 들어간 큰 창(틀이 앞으로 나온 모양)
    a, b = e; L = dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); f = Fr(0, 0, -atan2(u[1], u[0])); f.o = a; s0, s1 = L * t0, L * t1; nb, nf = WALL[m]; k = (s1 - s0) / 3; v = (yb - ya) / fl; quad(m, f(s0, .06, ya), f(s1, .06, ya), f(s1, .06, yb), f(s0, .06, yb), ((0, v / nf), (k / nb, v / nf), (k / nb, 0), (0, 0))); box3('paint', f, s0 - fw, s0, 0, dep, ya, yb + fw, frame, 'nsewtb'); box3('paint', f, s1, s1 + fw, 0, dep, ya, yb + fw, frame, 'nsewtb'); box3('paint', f, s0, s1, 0, dep, yb, yb + fw, frame, 'nsewtb')
recess(face(gA, SE, 20), .22, .68, yA + .3, yA + 7.6 * FH, 'kcg', .35, '#5d6b70', .5, 2.05); recess(face(gA, (-.55, .84), 20), .3, .92, y0 + 1, yA + 4.6 * FH, 'kcf', 1.1, '#75777a', 1.9)
hB = HA_ - FH; walls(gB_, y0, yT + 7, 'kcd'); walls(gB_, yT + 7, hB, 'kcf', FH, 3.4); roof(gB_, hB, .9, '#9a9c9d'); walls(gD, y0, HA_ + 2, 'kcd'); roof(gD, HA_ + 2, .9, '#75777a')
HC = yT + 6 + 17 * FH; walls(gC, y0, yT + 6, 'kcd'); walls(gC, yT + 6, HC, 'kcg', FH, 3.4, only=lambda n, L: not NEf(n, L) and n[0] > -.3); walls(gC, yT + 6, HC, 'kcf', FH, 3.3, only=lambda n, L: NEf(n, L) or n[0] <= -.3); belt(gC, HC, HC + 1, .3, '#8f8b84'); roof(gC, HC + 1, 1, '#9a9c9d'); walls(inset(gC, 3), HC + 1, HC + 6.5, 'kcf', 4.5, 3.3); flat('roofg', inset(gC, 3), HC + 6.5); mark('heli', (gC.centroid.x, gC.centroid.y), HC + 6.6, 17, 17, .5)
e = face(gC, (.55, -.84), 20); walls(Polygon([(0, 0)]) if 0 else gC.buffer(.05), yT + .3, yT + 5, 'shop', 4.7, 3.6, only=NEf); f = canopy(e, .55, 14, 3.4, yT + 5, '#74777a', .8); put('kcE', e, .55, yT + 6.2, w=9, off=.25, shop='대한상공회의소'); board('kcS', e, .86, yT + 4.9, .95, '대한상공회의소'); put('kcSL', e, .7, yT + 4.7, w=1.3, off=.25, shop='대한상공회의소')
e = face(gB_, (.55, -.84), 10); walls(gB_.buffer(.05), yT + .3, yT + 5, 'shop', 4.7, 3.6, only=NEf); board('kcO', e, .28, yT + 5.1, 1.1, '대한상공회의소'); board('kcH', e, .75, yT + 5.1, 1.1, '대한상공회의소'); board('kcB', face(i, SE), .5, yT + 3.6, .9, '대한상공회의소'); stand('kcP', D(452, 470), (.84, .55), .9, '대한상공회의소', .2, 'granl')
# 퍼시픽타워: 네모 창 23층, 높은 돌 기단
g = B['pac']; y = by_('pac'); y0 = low(g); t = max(geoms(g.buffer(-3, join_style=2).buffer(3, join_style=3), 0), key=lambda q: q.area); walls(g, y0, y + 13, 'granl'); walls(g.buffer(.06), y + .2, y + 4.8, 'shop', 4.6, 4); walls(g.buffer(.05), y + 6, y + 12, 'pac', 6, 4.4); belt(g, y + 13, y + 13.8, .4, '#e6dfd2'); H = y + 13.8 + 19 * 3.9; walls(inset(t, .6), y + 13.8, H, 'pac', 3.9, 3.1); t = inset(t, .6); belt(t, H, H + .8, .4, '#e6dfd2'); walls(t, H + .8, H + 7, 'pac', 6.2, 3.1); roof(t, H + 6, 1.1, '#d9d0c1'); pent(t, H + 6, .5, 4)
e = face(t, (.84, -.5), 15); put('pcR', e, .5, H + 7.2 - .2, w=14, shop='퍼시픽타워'); e = face(g, (.84, -.5), 12); board('pcS', e, .3, y + 5, 1, '퍼시픽타워'); put('pcSL', e, .62, y + 4.9, w=1.4, off=.22, shop='퍼시픽타워'); e = face(g, (-.5, -.84), 15); canopy(e, .5, 12, 3.5, y + 5, '#5a5248'); put('pcE', e, .5, y + 5.6, w=6, off=.25, shop='퍼시픽타워'); board('pcW', e, .15, y + 5, .95, '퍼시픽타워'); e = face(g, (-.84, .5), 15); board('pcO', e, .7, y + 5, 1.1, '퍼시픽타워'); put('pcD', e, .3, y + 8, w=8, off=.25, shop='퍼시픽타워')
# 부영 본사: 크림색 18층(남쪽은 창 없는 벽에 큰 간판)
g = B['by']; y = by_('by'); y0 = low(g); H = y + 5 + 17 * 3.75; so = lambda n, L: n[1] > .7; walls(g, y0, y + 5, 'brown', 5, 3.6); walls(g.buffer(.06), y + .2, y + 4.2, 'shop', 4, 3.8); walls(g, y + 5, H, 'byv', 3.75, 3.6, only=lambda n, L: not so(n, L)); walls(g, y + 5, H, 'byw', 3.75, 3.6, only=so); roof(g, H, 1.3, '#e6dfd2'); pent(g, H, .5, 4.5, 'byw')
e = face(g, S_, 15); put('byL', e, .5, H - 11, w=8.5, shop='부영'); put('byR', e, .5, H - 17, w=8.2, shop='부영'); board('byB', e, .36, y + 4.3, 1.15, '부영'); board('byC', e, .84, y + 4.3, 1.1, '부영'); board('byB', face(g, W_D, 15), .5, y + 4.3, 1.1, '부영'); stand('byT', D(412, 346), SE, 4.4, '부영', .3)
g = B['by2']; y0 = low(g); H2 = y + 4.4 + 5 * 3.75; walls(g, y0, H2, 'brown', 3.75, 3.6); walls(g.buffer(.06), y + .2, y + 3.9, 'shop', 3.7, 3.8); roof(g, H2, 1, '#a88d78')
# 나머지 높은 건물: (이름, 벽, 층, 층높이, 칸, 1층, 난간색)
def tower(k, m, n, fh=3.9, bay=3.2, base='lobby', rim='#c9c6bf', f1=5.5, crown=None, cont=False, roofm='roof'):
    g = B[k]; y = by_(k); walls(g, low(g), y + f1, 'granl' if base != 'kcd' else 'kcd'); walls(g.buffer(.06), y + .2, y + f1 - .9, 'shop' if base == 'shop' else 'lobby', f1 - 1.1, 3.4); H = y + f1 + (n - 1) * fh; walls(g, y + f1, H, m, fh, bay, cont); belt(g, y + f1 - .5, y + f1, .12, rim)
    if crown: walls(g, H, H + 4, crown); H += 3.2
    roof(g, H, 1.2, rim, roofm); pent(g, H, .5, 3.6); units(g, H, 4); return g, y, H
g, y, H = tower('city', 'cityg', 20, 4, 3.3, rim='#cfdde0', f1=7); e = face(g, (-.4, -.9), 15); canopy(e, .5, 18, 4, y + 6, '#dfe7e9', .5); put('ctE', e, .5, y + 7.1, w=13, off=.3, shop='서소문2청사'); board('ctC', e, .12, y + 4.6, .95, '서소문2청사'); e = face(g, W_D, 10); board('ctR', e, .3, y + 4.6, .95, '서소문2청사'); board('ctB', e, .72, y + 4.6, .95, '서소문2청사')
g, y, H = tower('ena', 'ena', 18, 3.9, 3.4, rim='#b7afa5', crown='granl'); e = face(g, (-.4, -.9), 15); put('enR', e, .5, H - 2.6, w=15, shop='ENA센터'); board('enS', e, .24, y + 4.7, .95, 'ENA센터'); put('enSL', e, .04, y + 4.6, w=1.4, off=.25, shop='ENA센터'); board('enI', e, .76, y + 4.7, 1, 'ENA센터'); board('enN', face(g, W_D, 15), .4, y + 4.7, .9, 'ENA센터')
g, y, H = tower('yuwon', 'yuwon', 15, 3.8, 2.6, rim='#2b2e32'); e = face(g, (-.4, -.9), 12); put('ywE', e, .5, H - 2.3, w=8, shop='유원빌딩'); board('ywN', e, .3, y + 4.7, 1, '유원빌딩'); board('ywC', e, .76, y + 4.7, .95, '유원빌딩'); put('ywD', face(g, E_, 8), .5, y + 6, w=7, shop='유원빌딩')
g, y, H = tower('hana', 'hana', 14, 3.8, 3.6, rim='#8a5a48'); e = face(g, (-.4, -.9), 12); board('hnH', e, .5, y + 4.7, 1.1, '하나은행(서소문)'); put('hnL', e, .12, y + 4.6, w=1.4, off=.25, shop='하나은행(서소문)')
g, y, H = tower('kb', 'kbg', 12, 3.9, 3.2, rim='#55606c'); e = face(g, (.84, -.5), 12); board('kbK', e, .4, y + 4.7, 1.2, 'KB국민은행'); board('kbG', face(g, (.84, .5), 10), .5, y + 4.7, 1, 'KB국민은행'); board('kbK', face(g, (-.5, -.84), 12), .5, y + 4.7, 1.2, 'KB국민은행')
g, y, H = tower('emart', 'emart', 18, 4, 3.2, rim='#bcd0e6'); e = face(g, (.84, -.5), 15); put('emE', e, .45, H - 3.6, w=8, shop='이마트 본사'); put('emL', e, .8, H - 3.8, w=3, shop='이마트 본사'); board('emC', face(g, S_, 10), .3, y + 4.7, 1, '이마트 본사')
g, y, H = tower('s1', 's1', 20, 3.9, 3.4, rim='#26333a', crown='louver'); e = face(g, (.84, -.5), 10); put('s1E', e, .5, H - 2.4, w=7, shop='에스원'); put('s1L', e, .86, H - 2.5, w=2.6, shop='에스원')
g, y, H = tower('hsbc', 'hsbc', 16, 4, 3.4, rim='#b5b1a9', crown='granl'); [put('hsR', face(g, d, 10), .5, H - 2.7, w=9, shop='HSBC빌딩') for d in ((.84, -.5), (.5, .84))]; put('hsL', face(g, (.84, -.5), 10), .86, H - 2.6, w=2.8, shop='HSBC빌딩'); board('hsH', face(g, (.84, -.5), 10), .4, y + 4.7, 1, 'HSBC빌딩')
g, y, H = tower('jumin', 'white', 6, 3.5, 3.2, 'shop', '#dfe2e0', 4.4); e = face(g, (.84, .5), 6); board('jmE', e, .5, y + 4.5, 1.15, '소공동주민센터'); board('jmN', face(g, N_, 4), .5, y + 4.5, 1, '소공동주민센터')
g = B['church']; y = by_('church'); walls(g, low(g), y + 11, 'brick', 3.7, 3.4); roof(g, y + 11, .9, '#8a4a3a'); c = g.representative_point(); q = Fr(c.x - 18, c.y + 2, .2); box3('brick' if 0 else 'paint', q, -2.2, 2.2, -2.2, 2.2, y, y + 19, '#9a5240', 'nsew'); A_ = [q(a, b, y + 19) for a, b in ((-2.4, 2.4), (2.4, 2.4), (2.4, -2.4), (-2.4, -2.4))]; [tri('paint', A_[j], A_[(j + 1) % 4], q(0, 0, y + 26), ((0, 0),) * 3, '#5f6f78') for j in range(4)]; bar('paint', q(0, 0, y + 26), q(0, 0, y + 28.6), .2, '#e9ecee'); bar('paint', q(-.8, 0, y + 27.7), q(.8, 0, y + 27.7), .2, '#e9ecee'); put('chE', face(g, S_, 6), .5, y + 6.9, w=7.5, shop='서소문교회')
# 작은 가게 건물
LN = unary_union([v['line'] for v in SEG]); LW = list(SG.LOWS)
for j, (n, f_, m, g) in enumerate(LOW):
    y = by_('L%d' % j); H = y + 3.6 + (f_ - 1) * 3.2; walls(g, low(g), H, m, 3.2, 3); walls(g.buffer(.06), y + .05, y + 2.75, 'shop', 2.7, 3.2, only=lambda n_, L: L > 2); roof(g, H, .9, dict(brick='#c9b9a8', beige='#d8ceb8').get(m, '#dddcd6')); f_ > 3 and pent(g, H, .4, 2.5, 'louver'); units(g, H, 2)
    def sc(e): a, b = e; L = dist(a, b); q = ((a[0] + b[0]) / 2 - (b[1] - a[1]) / L * 1.5, (a[1] + b[1]) / 2 + (b[0] - a[0]) / L * 1.5); return LN.distance(Point(q[0] * S + OX, q[1] * S + OZ)) - min(L, 9) * .5
    if n in LW: board('lw%d' % LW.index(n), min((e for e in edges(g) if dist(*e) > 2.5), key=sc), .5, y + 2.85, .95 if f_ < 7 else 1.15, '골목 가게')
# ══ 마당·조경 ══
_t0 = tree
def tree(px, py, kind=None, s=1):                       # 소나무는 로드뷰처럼 휜 줄기에 납작한 잎 덩어리가 층층이 얹힌 모양
    if kind != 'pine': return _t0(px, py, kind, s * .9)
    x, z, y = X(px), Z(py), YG(px, py); s *= _q.uniform(.85, 1.15); a = _q.uniform(0, 6.3); h = 7.6 * s; p0 = (x, y - .2, z); p1 = (x + cos(a) * .5 * s, y + h * .45, z + sin(a) * .5 * s); p2 = (x - cos(a) * .2 * s, y + h * .86, z - sin(a) * .2 * s); bar('paint', p0, p1, .36 * s, '#6a4a3a'); bar('paint', p1, p2, .27 * s, '#8a5a42')
    for j, (t, r) in enumerate(((.56, 1.5), (.68, 1.9), (.8, 1.8), (.93, 1.5))): b = a + j * 2.4; c_ = (x + cos(b) * 1.25 * s * (1 if j < 3 else .1), y + h * t, z + sin(b) * 1.25 * s * (1 if j < 3 else .1)); bar('paint', (x, y + h * (t - .08), z), c_, .13 * s, '#7a5240'); blob(*c_, r * s, .55 * s, r * s, _q.choice(['#4c6f3c', '#557a42', '#45673a']))
SITEU = unary_union(SITE); FPB = FP.buffer(2)
STR = Fr(*D(392, 736), 0); stair = Polygon(D_((352, 752), (432, 722), (446, 760), (366, 790)))
P_ = [tuple(p) for p in np.array(orient(TER, -1).exterior.segmentize(6).coords)]
for a, b in zip(P_, P_[1:]):                            # 성곽 같은 돌담
    if dist(a, b) < .1 or stair.distance(LineString([a, b])) < .5: continue
    u = np.subtract(b, a) / dist(a, b); n = np.array((-u[1], u[0])) * 1.2; ha, hb = gh(*(a + n)), gh(*(b + n)); t = TERH + LIFT
    if t - min(ha, hb) < .9: continue
    A, B2 = pl(a), pl(b); y1 = Y(t) + .9; k = dist(A, B2) / 6.6; s0 = TER.exterior.project(Point(a)) / S / 6.6; quad('seong', (A[0], Y(ha) - .5, A[1]), (B2[0], Y(hb) - .5, B2[1]), (B2[0], y1, B2[1]), (A[0], y1, A[1]), ((s0, (y1 - Y(ha) + .5) / 4.1), (s0 + k, (y1 - Y(hb) + .5) / 4.1), (s0 + k, 0), (s0, 0)))
    o = n / S * .45; C_, D2 = (A[0] - o[0], A[1] - o[1]), (B2[0] - o[0], B2[1] - o[1]); quad('paint', (A[0], y1, A[1]), (B2[0], y1, B2[1]), (D2[0], y1, D2[1]), (C_[0], y1, C_[1]), None, '#d6cab2'); quad('seong', (D2[0], Y(t) - .2, D2[1]), (C_[0], Y(t) - .2, C_[1]), (C_[0], y1, C_[1]), (D2[0], y1, D2[1]))
c0, c1 = np.array(D(392, 734)), np.array(D(412, 790)); u = (c1 - c0) / hypot(*(c1 - c0)); f = Fr(*(c0 - u * 3), atan2(u[0], u[1])); ytop, ybot = Y(TERH + LIFT), Y(gh(*(c0 + u * 16))); n = max(3, ceil((ytop - ybot) / .14)); rh = (ytop - ybot) / n
for j in range(n):                                      # 챌면은 한 단 높이만(속에 높은 벽이 있으면 게임이 막힌 것으로 본다)
    t, b0, b1 = ytop - j * rh, 1.2 + j * .5, 1.2 + (j + 1) * .5; quad('gran', f(-7, b1, t), f(7, b1, t), f(7, b0, t), f(-7, b0, t)); quad('gran', f(-7, b1, t - rh), f(7, b1, t - rh), f(7, b1, t), f(-7, b1, t))
for s in (-7.5, 7.5): box3('seong', f, s - .45, s + .45, 0, 1.2 + n * .5, ybot - .6, ytop + .9, None, 'nsewt')
c = D(497, 777); g0 = Y(gh(*c)); [walls(Point(c).buffer(r * S, 16), g0 - .5, g0 + .85, 'paint', top='#3a3c3e') for r in (11.8,)]; flat('paint', Point(c).buffer(11.8 * S, 16).difference(Point(c).buffer(10.5 * S, 16)), g0 + .85, '#4a4d4f')
# 길가 나무·솔밭: 시야를 가리지 않게 듬성듬성
DRV = unary_union([LineString([f(*p) for p in q]).buffer(w) for f, w, q in DR]); BAD = unary_union([FP.buffer(5), DRV.buffer(2), stair.buffer(3), Point(c).buffer(21), CS])
def plant(pts, kinds, k=(.9, 1.1)): 
    for p in pts: SITEU.buffer(-2).contains(Point(p)) and not BAD.contains(Point(p)) and tree(*p, _q.choice(kinds), _q.uniform(*k))
for g in SITE:
    if g is CS or g.area < 9000: continue
    r = max(geoms(g.buffer(-5), 0), key=lambda q: q.area).exterior; big = [v['line'] for v in SEG if v['name'] in ('세종대로', '서소문로', '칠패로')]; plant([tuple(r.interpolate(s).coords[0]) for s in np.arange(8, r.length, 26) if min(l.distance(r.interpolate(s)) for l in big) < 45], ('ginkgo', 'round'))
plant(D_((560, 560), (600, 585), (648, 600), (700, 620), (640, 640), (590, 690), (545, 725), (560, 690), (480, 716), (455, 820), (400, 846), (520, 838), (345, 830), (300, 806), (600, 640), (660, 622)), ('pine',), (1.0, 1.3)); plant(D_((690, 520), (715, 545), (745, 535), (770, 500), (790, 440), (810, 390), (830, 340), (640, 505), (560, 470), (850, 320), (775, 555)), ('pine', 'pine', 'round'), (.95, 1.25))
plant(D_((30, 500), (60, 560), (90, 610), (120, 655), (170, 700), (215, 740), (250, 755), (480, 690), (540, 640), (590, 600), (330, 765)), ('pine', 'round', 'maple'), (.8, 1)); plant(D_((705, -95), (730, -60), (745, -110), (775, -85), (700, -50), (845, -285), (880, -270), (580, 290), (620, 275), (660, 295), (700, 330)), ('round', 'ginkgo', 'maple'), (.8, 1.05))
for i_ in range(46): p = D(_q.uniform(20, 720), _q.uniform(440, 820)); q = Point(p); (TER.buffer(-4).contains(q) and not FPB.buffer(3).contains(q) and not stair.buffer(4).contains(q)) and bush(*p, _q.uniform(.7, 1.1))
for a in np.arange(0, 2 * pi, pi / 5): p = np.array(c) + np.array((cos(a), sin(a))) * 27; q = Fr(*p, -a); y = YG(*p); SITEU.contains(Point(p)) and not stair.buffer(6).contains(Point(p)) and box3('paint', q, -.25, .25, -1.1, 1.1, y - .2, y + .45, '#4a4d4f', 'nsewt')
for a, b in zip(D_((560, 790), (612, 742), (660, 700)), D_((585, 768), (636, 722), (684, 684))): w = [pl(a), pl(b)]; y = YG(*a); [quad('paint', (p[0], y, p[1]), (q[0], y, q[1]), (q[0], y + 1.1, q[1]), (p[0], y + 1.1, p[1]), None, '#9fc9bb') for p, q in (w, w[::-1])]
[lamp(*D(*p)) for p in ((650, 590), (560, 700), (470, 850), (760, 480), (1060, -60), (1050, 20), (820, -230), (700, -75), (590, 330), (860, 520), (1170, -300), (560, -300))]
for p, a in (((262, 350), .6), ((232, 290), 1.2), ((338, 388), 0), ((430, 378), -.2), ((893, 520), 1.5), ((1012, -460), 1.5), ((410, 440), 1.4)): car(*D(*p), a)
# 시청역 8·9번 출구
for n, p, d in ((8, (1215, -600), (-.9, .4)), (9, (455, -268), (-.9, .4))):
    g = at(D(*p)) or min(SITE, key=lambda q: q.distance(Point(D(*p)))); q = g.buffer(-5).difference(FP.buffer(4)); q = shapely.ops.nearest_points(q, Point(D(*p)))[0].coords[0]; f = Fr(*q, .42); y = YG(*q); box3('gran', f, -4, 4, -1.9, -1.6, y - .5, y + 1, None, 'nsewt'); box3('gran', f, -4, 4, 1.6, 1.9, y - .5, y + 1, None, 'nsewt'); box3('gran', f, 3.7, 4, -1.9, 1.9, y - .5, y + 1, None, 'nsewt'); box3('paint', f, -4, 3.7, -1.6, 1.6, y, y + .03, '#2b2e30', 't'); box3('paint', f, -4.3, 4.3, -2.2, 2.2, y + 3.1, y + 3.3, '#7f9aa4', 'nsewtb'); [bar('paint', f(a, b, y), f(a, b, y + 3.1), .14, '#aab2b6') for a in (-3.8, 3.8) for b in (-1.75, 1.75)]
    nn = np.subtract(f(0, -1, 0), f(0, 0, 0)); [SQ.append(('x%d' % n, *(lambda v: (v[0], y + 2.35, v[2]))(f(0, -2.24 * s, 0)), 1.6, .76, nn[0] * s, nn[2] * s, '시청역 출구')) for s in (1, -1)]
# 서소문구역 공사장: 가림막·타워크레인·흙더미·굴착기
r = orient(max(geoms(CS.buffer(-3), 0), key=lambda q: q.area), -1); P_ = [tuple(p) for p in np.array(r.exterior.segmentize(8).coords)]; s0 = 0
for a, b in zip(P_, P_[1:]):
    A, B2 = pl(a), pl(b); L = dist(A, B2); ya, yb = YG(*a), YG(*b)
    for p, q, yp, yq in ((A, B2, ya, yb), (B2, A, yb, ya)): quad('hoard', (p[0], yp - .4, p[1]), (q[0], yq - .4, q[1]), (q[0], yq + 4, q[1]), (p[0], yp + 4, p[1]), ((s0 / 4.8, 1), ((s0 + L) / 4.8, 1), ((s0 + L) / 4.8, 0), (s0 / 4.8, 0)))
    s0 += L
L_ = r.exterior.length; rs = r.simplify(3)
for d, ks in (((-.3, -1), ('fnM', 'fnA', 'fnM')), ((-.84, .5), ('fnA', 'fnM')), ((.5, .84), ('fnM', 'fnA')), ((.95, -.3), ('fnM', 'fnA'))):
    e = face(rs, d, 15); 
    for j, k in enumerate(ks):
        t = (j + .5) / len(ks); p = np.array(e[0]) + (np.subtract(e[1], e[0])) * t; put(k, e, t, YG(p[0] * S + OX, p[1] * S + OZ) + (.5 if k == 'fnM' else 1.2), h=2.9 if k == 'fnM' else 1.5, off=.9, shop='공사장 가림막')
def crane(p, h, jib, ang):
    f = Fr(*p, ang); y = YG(*p); R_ = '#d8892a'
    for a in (-.9, .9): [bar('paint', f(a, b, y), f(a, b, y + h), .2, R_) for b in (-.9, .9)]
    for j in range(int(h // 3)): yy = y + j * 3; s = 1 if j % 2 else -1; [bar('paint', f(-.9 * s, b, yy), f(.9 * s, b, yy + 3), .1, R_) for b in (-.9, .9)]; [bar('paint', f(b, -.9 * s, yy), f(b, .9 * s, yy + 3), .1, R_) for b in (-.9, .9)]
    T_ = y + h; bar('paint', f(-14, 0, T_ + .6), f(jib, 0, T_ + .6), .5, R_); bar('paint', f(0, 0, T_), f(0, 0, T_ + 7), .5, R_); bar('paint', f(0, 0, T_ + 7), f(jib * .7, 0, T_ + .8), .09, '#55585a'); bar('paint', f(0, 0, T_ + 7), f(-13, 0, T_ + .8), .09, '#55585a'); box3('paint', f, -14, -10.5, -1, 1, T_ - 1.6, T_ + .3, '#8a8f92', 'nsewtb'); box3('paint', f, .9, 2.8, -2.2, -.9, T_ - 2, T_ + .2, '#e9ecee', 'nsewtb'); bar('paint', f(jib * .6, 0, T_ + .5), f(jib * .6, 0, T_ - 18), .06, '#333638')
crane(D(-20, -40), 52, 42, .5); crane(D(-130, 90), 44, 36, -2.2)
for p, s in (((20, 30), 5), ((-60, 130), 6), ((90, -60), 4), ((-190, -60), 5)): blob(X(D(*p)[0]), YG(*D(*p)) - .4, Z(D(*p)[1]), s, s * .42, s * .9, '#a98a62')
for p, a in (((-20, 70), .4), ((60, 20), 2.4)): f = Fr(*D(*p), a); y = YG(*D(*p)); box3('paint', f, -1.9, 1.9, -1.4, 1.4, y, y + .9, '#33363a', 'nsewt'); box3('paint', f, -1.7, 1.5, -1.3, 1.3, y + 1, y + 2.6, '#e0a82a', 'nsewtb'); bar('paint', f(1.2, 0, y + 2), f(4.6, 0, y + 4.8), .5, '#e0a82a'); bar('paint', f(4.6, 0, y + 4.8), f(6.8, 0, y + 1.6), .4, '#e0a82a'); box3('paint', f, 6.3, 7.3, -.6, .6, y + .7, y + 1.7, '#4a4d50', 'nsewtb')
for j in range(7): f = Fr(*D(-150 + j * 34, -18 + j * -6), .2); y = YG(f.o[0] * S + OX, f.o[1] * S + OZ); box3('paint', f, -2.6, 2.6, -.5, .5, y, y + .5 + .3 * (j % 3), '#6f7478', 'nsewt')
# ══ 저장 ══
os.makedirs(O_, exist_ok=True); print('없는 무늬', [m for m in kit.G if m not in kit.TX and m != 'paint']); save(O_ + '/land.glb', 'BongwanBlock')
kit.G.clear(); SL = {}
for n, b in enumerate(_bytes): kit.TX['shopsign%d' % n] = (b, (1, 1))
for k, x, y, z, w, h, nx, nz, shop in SQ:
    p, u, v, cw, ch = CELLS[k]; tx, tz = nz * w / 2, -nx * w / 2; quad('shopsign%d' % p, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u / 1024, (v + ch) / 1024), ((u + cw) / 1024, (v + ch) / 1024), ((u + cw) / 1024, v / 1024), (u / 1024, v / 1024)))
    SL.setdefault(k, dict(name=SG.name(k), shop=shop, cell=[p, u, v, cw, ch], w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(float(q), 2) for q in (x, y + h / 2, z, nx, nz)])
kit.G = kit.G; save(O_ + '/signs.glb', 'BongwanSigns'); json.dump(SL, open(HERE + '/shop_slots.json', 'w'), ensure_ascii=False); print('간판', len(SL), '자리', len(SQ), '안 쓴 간판', set(SG.S) - set(SL))
