# 건물 하나하나. 로드뷰(상공회의소·신한은행·부영·HSBC·에스원·퍼시픽타워)와 공개 사진(삼성본관·태평로빌딩·부영태평·서소문2청사·ENA센터·유원빌딩)을 보고 만들었다
from relief import *
from ground import *
from shapely import affinity as AF
import signs as SG
PG, SBYTES, CELLS = SG.atlas(); SQ = []
_SU = unary_union(SITE).buffer(-3.5)
by_ = lambda k: Y(PAD[k]['h'] + LIFT)
def low(g): x, z = np.array(g.exterior.segmentize(4).coords).T; return Y(float(ghv(x, z).min())) - 1.2
SE, NE_, E_, W_D, S_, N_ = (1, 1), (1, -1), (1, .3), (-1, -.3), (-.3, 1), (.3, -1); NE9, SW7 = (.55, -.84), (-.53, .85)
OFF_ = (4, 1, 4, 2)      # 사무 건물 1층: 로비·카페·식당
def put(k, w, t, y, W=None, h=None, o=.18, shop='기타', deep=1):      # 벽 w의 t(0~1) 자리에 간판 k. deep = 글자 두께(겹 수)
    c = CELLS[k]; r = c[3] / c[4]; W, h = (W, W / r) if W else (h * r, h)
    if W > w.L - .2: W, h = w.L - .2, (w.L - .2) / r
    s = min(max(w.L * t, W / 2 + .1), w.L - W / 2 - .1)
    for d in range(deep): p = w.P(s, o - (deep - 1 - d) * .045, y); SQ.append((k, *p, W, h, *w.n, shop))
    return s, W, h
def board(k, w, t, y, h, shop, col='#3f4245', th=.18, o=0, lamp_=False): s, W, h = put(k, w, t, y, h=h, o=o + th + .03, shop=shop); a, b = s - W / 2 - .06, s + W / 2 + .06; w.box('paint', a, b, o, o + th, y - .06, y + h + .06, col); lamp_ and [(w.box('paint', u - .03, u + .03, o + th, o + th + .5, y + h + .16, y + h + .2, '#3a3d40'), w.box('paint', u - .1, u + .1, o + th + .42, o + th + .56, y + h + .08, y + h + .2, '#3a3d40')) for u in np.linspace(a + .3, b - .3, max(2, int(W / 1.4)))]; return s, W, h
def letters(k, w, t, y, W, shop, o=.3, rail='#8d9295', deep=4, n=None):      # 낱글자 간판: 뒤에 가는 받침 살
    s, W, h = put(k, w, t, y, W=W, o=o, shop=shop, deep=deep); [w.box('paint', s - W / 2, s + W / 2, o - .25, o - .19, y + h * v, y + h * v + .07, rail, 'frltb') for v in (.28, .68)]; return s, W, h
def stand(k, p, d, W, shop, y=.35, m='v_pl', col='#cfcac0', back=True, pad=.2):      # 표지석
    if not _SU.contains(Point(p)): p = shapely.ops.nearest_points(_SU, Point(p))[0].coords[0]
    c = CELLS[k]; h = W * c[4] / c[3]; d = np.array(d, float) / hypot(*d); a = atan2(d[0], d[1]); f = Fr(*p, a); g = Y(gh(*p)); box3(m, f, -W / 2 - pad, W / 2 + pad, -.25, .25, g - .5, g + y + h + pad, L3(col), 'nsewt'); box3(m, f, -W / 2 - pad - .25, W / 2 + pad + .25, -.5, .5, g - .5, g + .18, L3(col, .85), 'nsewt')
    for s in ((1, -1) if back else (1,)): q = f(0, .28 * s, 0); SQ.append((k, q[0], g + y, q[2], W, h, sin(a) * s, cos(a) * s, shop))
def wf(w, t=0, o=0): p = w.P(t, o, 0); f = Fr(0, 0, -atan2(w.u[1], w.u[0])); f.o = (p[0], p[2]); return f      # 벽 기준 자리표: a 오른쪽, b 바깥
def steps(w, s0, s1, y, n, r=.34, h=.15, col='#c9c5bc'):           # 바깥으로 내려가는 계단(챌면은 한 단씩만)
    for i in range(n): w.box('v_pl', s0, s1, 0 if i == 0 else i * r, (i + 1) * r, y - (i + 1) * h, y - i * h, vary(col, .03), 'frlt')
def arcw(w, s0, s1, o0, sag, n):                                   # 벽 앞으로 휜 면을 이루는 작은 벽들. sag > 0 볼록
    P = [w.P(s0 + (s1 - s0) * i / n, o0 + sag * (1 - (2 * i / n - 1) ** 2), 0) for i in range(n + 1)]; return [Wall((p[0], p[2]), (q[0], q[2])) for p, q in zip(P, P[1:])]
def rnd(g, r, n=3): return max(geoms(g.buffer(-r * S, join_style=2).buffer(r * S, quad_segs=n), 0), key=lambda q: q.area).simplify(.02)
def soffit(g, i, y, col='#a8a79f', lights=3.2):                     # 처마 밑 + 네모 등
    flat('v_pl', g.difference(i) if i is not None else g, y, col, False)
def roofkit(g, y, n=4, hut_=.42, hh=4, col='#cfccc4', towers=2, ang=None, seed=1):
    r = random.Random(seed); i = off(g, -2.2); m = i.minimum_rotated_rectangle; h = AF.scale(m.intersection(i), hut_, hut_); hut(h, y, hh, col); P = list(m.exterior.coords); a = -atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]); c = g.centroid; F = Fr(c.x, c.y, a); k = 0
    for _ in range(60):
        b = i.bounds; p = (r.uniform(b[0], b[2]), r.uniform(b[1], b[3])); q = Point(p)
        if i.buffer(-2.4 * S).contains(q) and not h.buffer(2.6 * S).contains(q):
            if k < towers: ctower(X(p[0]), Z(p[1]), y); k += 1
            elif k < towers + n: f = Fr(*p, a); ahu(f, 0, 0, y); k += 1
            else: break
    mast(X(c.x), Z(c.y), y + hh, 7); return h
# ══ 대한상공회의소 ══
MINT, VIS, DIM = ['#b4d2cb', '#bcd8d1', '#abcbc5', '#c2dad3'], ['#7096ab', '#7fa3b6', '#64899f', '#92b2c0', '#54768b', '#a3bfca'], ['#5f7f88', '#6d8d94']
KROW = [(.55, MINT, 0), (.32, DIM, 0), (.5, MINT, 0), (2.1, VIS, 1), (.5, MINT, 0)]; PROW = [(.72, MINT, 0), (1.9, VIS, 1), (.5, VIS, 1)]; RAIL = '#59666a'
GS, GS2 = '#cfd0cf', '#94979b'
def kcci():
    yT = Y(TERH + LIFT); gA, gB, gC, gD = B['kcA'], B['kcB'], B['kcC'], B['kcD']; y0 = Y(-25.5); FH = 4.1; yA = yT + 5; HA = yA + 10 * FH; HT = HA + 9.7; A, Bw, Cw, Dw = Ws(gA), Ws(gB), Ws(gC), Ws(gD)
    cur = lambda w, y, nf, **k: curtain(w, y, nf, FH, 1.5, KROW, RAIL, rd=.14, md=.05, **k)
    w = toward(A, SE, 20); a, b = w.L * .24, w.L * .69; top = yA + 7.75 * FH       # 앞면(숭례문 쪽)
    cur(w, yA, 10, s0=0, s1=a); cur(w, yA, 10, s0=b); cur(w, yA + 8 * FH, 2, s0=a, s1=b); w.f('v_pl', a, b, 0, top, yA + 8 * FH, '#6c7779'); D_ = -1.9; w.box('v_pl', a, b, D_, 0, top, top + .1, '#4a5356', 'b')
    n = round((b - a) / 1.5); curtain(w, yA, 1, top - yA, 1.5, [(h, c, v) for _ in range(7) for h, c, v in ((.9, MINT, 0), (3.2, ['#7fa9b8', '#8fb8c2', '#6c98ab', '#a3c6ca'], 1))], '#6c8288', o=D_, s0=a, s1=b, rd=.08, md=.05, n=n)
    for i in range(1, n):                                         # 세로 유리 핀과 받침쇠
        s = a + (b - a) * i / n; w.box('v_gl', s - .035, s + .035, D_ + .05, D_ + .62, yA, top, '#cfe6e0', 'frl'); [w.box('paint', s - .07, s + .07, D_ + .1, D_ + .68, yA + j * 2.05 + 1, yA + j * 2.05 + 1.16, '#5f7076', 'frltb') for j in range(int((top - yA) / 2.05))]
    for s, q in ((a, 'r'), (b, 'l')): p = Wall(*((lambda u, v: ((u[0], u[2]), (v[0], v[2])))(*((w.P(s, D_, 0), w.P(s, 0, 0))[::1 if q == 'l' else -1])))); curtain(p, yA, 8, FH * 7.75 / 8, 1.9, KROW, RAIL, rd=.1, md=.04, vent=0)
    cn = w.sub(a - 2.5, b + 3); f = cn; f.box('v_gl', 0, f.L, 0, 2.6, yA - .1, yA + 1.05, '#bfe0d8', 'frl'); flat_ = f.box('v_pl', 0, f.L, 0, 2.6, yA - .3, yA - .1, '#8c9394', 'frltb'); [f.box('paint', s - .03, s + .03, 2.6, 2.66, yA - .1, yA + 1.1, '#7d8d90', 'frl') for s in np.arange(0, f.L + .1, 1.5)]; f.box('paint', 0, f.L, 2.55, 2.68, yA + 1.05, yA + 1.14, '#8fa0a2', 'ftbk'); f.box('v_pl', .1, f.L - .1, 0, 2.55, yA + .1, yA + .2, '#9aa3a2', 't')
    # 남서쪽 면과 남쪽 모서리: 유리벽 + 회색 돌 문틀
    w2 = max((w for w in A if w.n[1] > .8 and w.L > 20), key=lambda w: w.L); p0, p1 = w2.L * .27, w2.L * .95; pt = yA + 4.3 * FH; cur(w2, yA, 10, s0=0, s1=p0); cur(w2, yA, 10, s0=p1); cur(w2, pt, 1, s0=p0, s1=p1) if 0 else curtain(w2, pt, 1, .7 * FH, 1.5, KROW[2:], RAIL, rd=.14, md=.05, s0=p0, s1=p1); cur(w2, yA + 5 * FH, 5, s0=p0, s1=p1)
    gr = Y(gh(*D(300, 768))) - .8; O_ = 1.5
    for s0, s1, z0, z1, fc in ((p0, p0 + 1.9, gr, pt, 'frlt'), (p1 - 1.9, p1, gr, pt, 'frlt'), (p0 + 1.9, p1 - 1.9, pt - 2.1, pt, 'ftb')): w2.y0 = gr; w2.box('v_st', s0, s1, -2.4 if fc != 'ftb' else 0, O_, z0, z1, '#85878a', fc, (1.3, .55))
    m0, m1 = p0 + 1.9, p1 - 1.9; py = pt - 2.1 - 2 * FH; pilasters(w2, py, 2, FH, 10, .62, .55, '#d2d2cf', PROW, None, '#77807f', '#9a9b98', m0, m1, 2, .5, .3, o=.1); w2.box('v_pl', m0, m1, -2.6, .75, py - .5, py - .1, '#a9aba8', 'fb')
    gz = w2.sub(m0, m1, -1.6); lobby(gz, gr + .8, py - .4, 0, bay=1.9, ys=(py - 3.4, gr + 4.6), col='#7f9a98', tint='#a9bdb9', door=(.82,))
    for i in range(round(gz.L / 1.9) + 1): s = gz.L * i / round(gz.L / 1.9); gz.box('v_pl', s - .05, s + .05, .1, .55, gr + .8, py - .4, '#a9c4be', 'frl'); [gz.box('paint', s - .06, s + .06, .28, .4, gr + 1.4 + j * .62, gr + 1.66 + j * .62, '#46565a', 'rlf') for j in range(int((py - gr - 2.4) / .62))]      # 구멍 뚫린 유리벽 기둥
    ln = ((0, 0),) * 4; quad('v_st', w2.P(m0, 0, gr), w2.P(m0, -2.4, gr), w2.P(m0, -2.4, py), w2.P(m0, 0, py), ln, L3('#6e7073')) if 0 else None
    flat('v_pl', gA, HA, '#8a9a7a'); [(q.f('v_gl', 0, q.L, -.02, HA, HA + 1.0, '#bcdcd6'), q.box('paint', 0, q.L, -.06, .06, HA + 1, HA + 1.07, '#7d8d90', 'frltbk')) for q in A if q.L < 57 and q.n[1] > .4]
    # 아래층: 물러난 로비, 네모 돌기둥, 처마 밑 등
    i_ = off(gA, -3.2); flat('v_pl', gA, yA, '#8f9595', False); [lobby(q, y0, yA - .2, 0, bay=2.2, ys=(yT + 3,), col='#6a7678', door=(.3, .5, .7) if q.n[0] > .7 else ()) for q in Ws(i_)]; flat('v_pl', gA, yA - .01, '#8f9595', False)
    for q in Ws(off(gA, -.9)):
        m = round(q.L / 9); [q.box('v_st', q.L * j / m - .65 if j else 0, q.L * j / m + .65 if j else 1.3, -1.3, 0, y0, yA, '#a5a39d', 'frlk', (1.3, .9)) for j in range(m)] if q.L > 12 else 0
    for q in Ws(off(gA, -1.9)): [q.box('paint', s, min(q.L, s + 2.4), -.16, 0, yA - .09, yA - .03, '#fff3d0', 'b') for s in np.arange(.5, q.L - 1, 4)] if q.L > 10 else 0
    # 물러난 꼭대기: 돌기둥과 굽은 모서리
    U = unary_union([gA, gB]).buffer(.6).buffer(-.6); cr = max(geoms(off(U, -1.7).difference(Polygon()), 0), key=lambda q: q.area); c = cr.buffer(-11).buffer(11, quad_segs=5); cn_ = Point(D(330, 955)); cr = c.union(cr.intersection(Point(gB.centroid).buffer(40 * S).difference(Point(gA.centroid.x - 20, gA.centroid.y + 30).buffer(42)))) ; cr = max(geoms(cr.buffer(.2).buffer(-.2), 0), key=lambda q: q.area).simplify(.3)
    for q in Ws(cr, .6):
        n = max(1, round(q.L / 3.1)); pilasters(q, HA, 2, 4.85, n, .7, .5, GS, [(.8, MINT, 0), (3.4, VIS, 1), (.6, MINT, 0)], None, RAIL, '#8f8e89', grp=9)
        for yy, hh, d in ((HA + 6.7, .35, .75), (HA + 9.5, .5, 1.0)): q.box('paint', -.25, q.L + .25, 0, d, yy - hh / 2, yy + hh / 2, '#8f8e89', 'ftb'); q.box('v_pl', -.2, q.L + .2, 0, d - .15, yy + hh / 2, yy + hh / 2 + .12, GS, 'ft')
    flat('v_pl', cr, HT - .05, '#9a9c98')
    q = toward(Ws(cr), SE, 15); s, W, h = letters('kcR', q, .62, HA + 7.15, 23, '대한상공회의소', o=1.35, deep=5); put('kcL', q, (s - W / 2 - 3.9) / q.L, HA + 7.0, W=6.6, o=1.35, shop='대한상공회의소', deep=3)
    # 북동쪽(세종대로9길) 돌기둥 면
    yB = yT + 6.6; fb = (HT - yB) / 12
    for q in Bw:
        if q.n[1] < -.8 and q.L > 20: pilasters(q, yB, 12, fb, 11, .85, .5, GS, PROW, None, RAIL, '#8b8b87', grp=2, bh=.45, bd=.4); nb = q
        elif q.n[0] > .7: pilasters(q, yB, 12, fb, 2, 1.0, .45, GS, PROW, None, RAIL, '#8b8b87', grp=2, bh=.45, bd=.4, nx=3)
        else: q.y0 = yB; q.f('v_st', 0, q.L, 0, yB, HT, GS2, (1.3, .9))
    parapet(gB, HT, .9, '#a09d95'); flat('v_pl', gB, yB - .5, '#8b8a86', False); [q.box('v_pl', 0, q.L, -.2, .7, yB - .6, yB - .05, '#a5a29a', 'frltb') for q in Bw]
    for i in range(12): s = nb.L * i / 11; nb.box('v_st', max(0, s - .75), min(nb.L, s + .75), -1.3, .25, y0, yB - .6, '#aeaba3', 'frlk', (1.5, .9)) if i % 2 == 0 or i > 9 else 0
    bi = nb.sub(0, nb.L, -3.4); lobby(bi, y0, yB - .6, 0, bay=2.2, ys=(yT + 3.1,), col='#3d4446', door=(.2, .62)); [nb.box('paint', s, s + 2.2, -2.2, -2.0, yB - .7, yB - .62, '#ffe9b8', 'b') for s in np.arange(1, nb.L - 2, 4.2)]
    # 회색 돌벽 동(두 층마다 홈)
    hD = HA + 2.2
    for q in Dw:
        q.y0 = y0
        if q.n[1] < -.8 and q.L < 11: cur(q, yB, 1, n=5) if 0 else curtain(q, yB, 11, (hD - yB) / 11, 1.5, [(1.2, MINT, 0), (2.9, ['#8fb8c2', '#a3c6ca', '#7fa9b8'], 1)], '#6c8288', rd=.1, md=.25, mul='#b9d3cd'); lobby(q, y0, yB, 0, bay=2)
        else: q.f('v_st', 0, q.L, 0, y0, hD, GS2, (1.5, .5)); [(q.box('paint', 0, q.L, 0, .16, yA + j * 2 * FH - .1, yA + j * 2 * FH + .16, '#56585b', 'frltb')) for j in range(6)]
    parapet(gD, hD, .9, '#75777a')
    # 북쪽 높은 동
    yC = yT + 6; HC = yC + 18 * FH
    for q in Cw:
        q.y0 = y0
        if q.n[0] > .7: curtain(q, yC, 18, FH, 1.5, KROW, RAIL, rd=.14, md=.05); q.f('v_st', 0, q.L, 0, y0, yC, GS2, (1.5, .5)); continue
        pilasters(q, yC, 18, FH, max(1, round(q.L / 3.3)), .8, .5, GS, PROW, None, RAIL, '#8b8b87', grp=2, bh=.45, bd=.4)
        if q.L > 12:
            z = q.sub(0, q.L, -1.6); lobby(z, y0, yC - .6, 0, bay=2.2, ys=(yT + 3.1,), col='#3d4446', door=(.5,)); m = round(q.L / 6.6); [q.box('v_st', max(0, q.L * i / m - .7), min(q.L, q.L * i / m + .7), -1.6, .25, y0, yC - .5, '#aeaba3', 'frl', (1.4, .9)) for i in range(m + 1)]; q.box('v_pl', 0, q.L, -1.6, .7, yC - .6, yC - .1, '#a5a29a', 'frltb')
        else: q.f('v_st', 0, q.L, 0, y0, yC, GS2, (1.5, .5))
    band(gC, HC, HC + .8, .6, '#85827b', 'v_pl'); flat('v_pl', gC, HC + .8, '#8d928e'); ci = off(gC, -.6)
    for q in Ws(ci):                                               # 하늘이 보이는 꼭대기 살대
        m = max(1, round(q.L / 3.3)); [q.box('v_pl', max(0, q.L * i / m - .35), min(q.L, q.L * i / m + .35), -.6, 0, HC + .8, HC + 7, GS, 'frlk') for i in range(m + 1)]; [q.box('paint', 0, q.L, -.3, -.1, HC + 1.6 + j * .8, HC + 1.75 + j * .8, '#8d8f8d', 'ftbk') for j in range(6)]; q.box('v_pl', -.2, q.L + .2, -.8, .4, HC + 7, HC + 7.6, '#8f8c85', 'frltbk')
    h = AF.scale(ci.minimum_rotated_rectangle.intersection(ci), .62, .62); hut(h, HC + .8, 4.6, '#a9a7a0'); mark('heli', (gC.centroid.x, gC.centroid.y), HC + 5.45, 17, 17, .5)
    q = toward(Cw, NE9, 20); cn = wf(q, q.L * .55); box3('v_pl', cn, -7, 7, 0, 3.6, yT + 4.4, yT + 5, L3('#6f7376'), 'nsewtb'); None
    for s in (.2, .8): f = Fr(gA.centroid.x + (s - .5) * 30, gA.centroid.y - 10, .6); ahu(f, 0, 0, HT, 4, 2, 2); ctower(*f(6, 0, 0)[::2], HT)
    # 깃대 셋
    for i, c in enumerate(('#2f4fb0', '#eef0f2', '#2f4fb0')): p = w.P(b - 6 + i * 2.2, 7.5, 0); z = yT - .3; cyl('paint', p[0], p[2], z, z + 12, .09, .05, 8, '#dfe3e5'); cyl('paint', p[0], p[2], z + 12, z + 12.2, .12, n=8, col='#d8b040'); [quad('paint', *(T[::o]), None, L3(c, 1 if o > 0 else .8)) for o in (1, -1) for T in [((p[0], z + 10.2, p[2]), (p[0] + .5, z + 9.5, p[2] + 1.2), (p[0] + .5, z + 11, p[2] + 1.3), (p[0], z + 11.8, p[2]))]]
# ══ 신한은행 본점 ══
def shinhan():
    ST = '#ece7df'; GLS = ['#4f7ba6', '#5e8bb4', '#426a92', '#7099c0', '#87abcb']; g = B['shin']; y = by_('shin'); y0 = low(g); t = rnd(g, 4, 3); y1 = y + 4.6; fh = 4.05; H = y1 + 21 * fh; ribbon(t, y1, 21, fh, 2.05, .32, ST, (1.65, 1.02), GLS, 1.45, '#77869a')
    W = Ws(off(t, .32)); HT = H + 9.2
    for w in W:                                                   # 꼭대기 돌벽: 글자 아래 가로로 뚫린 구멍
        w.y0 = H
        if w.L < 30: w.f('v_st', 0, w.L, 0, H, HT, ST, (1.65, 1.02)); continue
        a, b, c, d = w.L * .3, w.L * .84, H + 2.05, H + 3.35; [w.f('v_st', *q[:2], 0, *q[2:], ST, (1.65, 1.02)) for q in ((0, w.L, H, c), (0, w.L, d, HT), (0, a, c, d), (b, w.L, c, d))]; w.reveal(a, b, -1.1, 0, c, d, ST); w.f('paint', a, b, -1.1, c, d, '#23272b'); [w.box('v_pl', s - .09, s + .09, -1.0, -.1, c, d, '#8b867c', 'frl') for s in np.arange(a + 1.6, b, 3.2)]; [bar('paint', w.P(s, -.6, c), w.P(s + 1.6, -.6, d), .12, '#9a958a') for s in np.arange(a, b - 1.6, 3.2)]
    o = off(t, .32); flat('v_pl', o, H + 8.2, '#8d9189'); flat('v_pl', o.difference(off(t, -.3)), HT, ST); [quad('v_pl', (b[0], H + 8.2, b[1]), (a[0], H + 8.2, a[1]), (a[0], HT, a[1]), (b[0], HT, b[1]), None, L3(ST, .8)) for a, b in edges(off(t, -.3))]
    f = Fr(g.centroid.x, g.centroid.y, -atan2(*(lambda w: (w.u[1], w.u[0]))(toward(W, S_, 30)))); [ctower(*f(a, b, 0)[::2], H + 8.2, 2.7, 2.6) for a, b in ((-20, -7.5), (-9, -7.5), (-12, 7.5), (-5, 7.5))]; box3('v_pl', f, -24, 6, -2.2, 2.2, H + 8.2, H + 10.6, L3('#7fa58a'), 'nsewt'); box3('v_pl', f, -27, -23, 1, 7, H + 8.2, H + 11, L3('#e9e9e4'), 'nsewt'); box3('v_pl', f, 6, 12, 5, 10, H + 8.2, H + 11, L3('#e4e4de'), 'nsewt'); box3('v_st', f, 13, 25, -9, 6, H + 8.2, H + 13, L3('#cfc6ba'), 'nsewt'); [duct(f, -20 + i * 7, -5, -20 + i * 7, 5, H + 8.2) for i in range(4)]
    for d in (S_, N_): w = toward(W, d, 30); letters('shR', w, .52, H + 4.1, 17.5, '신한은행', o=.5, deep=5)
    # 1층: 물러난 유리 로비 + 둥근 돌기둥
    i = off(t, -2.6); soffit(off(t, .1), None, y1, '#b9b2a6'); band(t, y1 - .9, y1 + .02, .32, ST, tile=(1.65, .9), inn=2.7); [lobby(w, y0, y1 - .85, 0, bay=1.7, ys=(y + 2.9,), col='#4d5456', tint='#8fa09a', door=(.5,) if abs(w.n[1]) > .8 and w.L > 20 else ()) for w in Ws(i)]
    for w in Ws(off(t, -.75)):
        n = max(1, round(w.L / 7.2)); 
        if w.L > 12: [cyl('v_pl', *w.P(w.L * j / n, 0, 0)[::2], y0, y1 - .85, .62, n=20, col='#d9d3c8', cap=False) for j in range(n + 1)]
    for w in Ws(i): w.box('v_pl', 0, w.L, .05, .35, y0, y + .3, '#c4beb2', 'ft')
    w = toward(W, S_, 30); c = w.L * .66; a, b = c - 12, c + 12; w.box('v_lv', a, b, -.3, 5.6, y1 + .1, y1 + 1.35, '#4a4d50', 'frlt'); w.box('v_pl', a, b, -.3, 5.55, y1 + .02, y1 + .1, '#3b3d40', 'b'); w.box('paint', a, b, 5.56, 5.66, y1 + .05, y1 + 1.4, '#2c2e31', 'frltb'); [w.box('paint', a, b, k, k + .1, y1 - .12, y1 + .05, '#6a6d70', 'frlb') for k in np.arange(.4, 5.4, .55)]
    [cyl('v_pl', *w.P(s, 4.6, 0)[::2], y0 - .5, y1, .55, n=20, col='#d4cec3', cap=False) for s in (a + 2, c, b - 2)]; f = wf(w, c); put('shE', w, .66, y1 + .27, W=9.2, o=5.74, shop='신한은행', deep=3); z = toward(Ws(i), S_, 30); revolve(z, z.L * .66, y, .2)
# ══ 부영 ══
def booyoung():
    CR = '#f3eee5'; g = B['by']; y = by_('by'); y0 = low(g); H = y + 5.2 + 16 * 3.8; W = Ws(g); cuw = toward(W, S_, 15); GLS = ['#3f566c', '#4d667e', '#33475a', '#5f7b94']
    for w in W:
        w.y0 = y + 5.2
        if abs(w.n[1]) > .8:                                       # 창 없는 면: 네모 돌판 + 가는 세로 창
            s = w.L * .8 if w.n[1] > 0 else w.L * .2; w.f('v_st', 0, s, 0, y + 5.2, H, CR, (1.48, 1.27)); w.f('v_st', s + .9, w.L, 0, y + 5.2, H, CR, (1.48, 1.27))
            for j in range(16): a = y + 5.2 + j * 3.8; w.f('v_st', s, s + .9, 0, a, a + 1.27, CR, (1.48, 1.27)); w.reveal(s, s + .9, -.3, 0, a + 1.27, a + 3.8, CR); w.gl(s, s + .9, -.3, a + 1.27, a + 3.8, pick(GLS))
        else: punch(w, y + 5.2, 16, 3.8, 11, 3.1, 1.95, 1.0, .35, CR, (1.48, 1.27), GLS, '#5d6770', 3)
        for i in range(round(w.L / .9)): s = i * w.L / round(w.L / .9); w.box('v_pl', s + .1, s + w.L / round(w.L / .9) - .1, -.25, .1, H, H + 2.6, CR, 'frl')
        w.f('paint', 0, w.L, -.24, H, H + 2.6, '#3a3e40'); w.box('v_pl', -.1, w.L + .1, -.6, .16, H + 2.6, H + 3.1, CR, 'frltbk')
        w.y0 = y0; w.box('v_st', 0, w.L, 0, .12, y0, y + 5.2, '#8a5a48', 'frlt', (1.5, .8)); m = max(1, round(w.L / 7)); [shopfront(w, w.L * i / m + .6, w.L * (i + 1) / m - .6, y + .05, 3.3, 0 if w is cuw and i == int(.8 * m) else OFF_[i % 4], o=.13) for i in range(m)]; w.box('v_pl', -.05, w.L + .05, .1, .7, y + 5.0, y + 5.35, '#cfc6b6', 'frltb')
    flat('v_pl', g, H + 1.2, '#7f8a80'); i = off(g, -3.5); f = Fr(g.centroid.x, g.centroid.y, -atan2(toward(W, E_, 30).u[1], toward(W, E_, 30).u[0])); box3('v_st', f, -17, 17, -3, 5, H + 1.2, H + 6, L3('#c9b9a6'), 'nsewt'); [ctower(*f(a, -7.5, 0)[::2], H + 1.2, r, 2.2) for a, r in ((-3, 2.5), (4, 1.7), (-12, 2))]; mast(*f(-10, 1, 0)[::2], H + 6)
    w = toward(W, S_, 15); letters('byR', w, .5, H - 13.2, 10, '부영', o=.5, deep=5)
    for k, (t, yy, c) in enumerate(((.25, 17, '#d8432f'), (.3, 13, '#2f5f9a'), (.35, 9.4, '#2f8fc0'))): w.box('paint', w.L * t, w.L * t + 7, .05, .22, y + yy, y + yy + .55, c); w.f('paint', w.L * t, w.L * t + 7, .23, y + yy - .1, y + yy, '#9aa0a3')
    board('cu', w, .8, y + 3.75, .84, '부영', o=.14)
    g = B['by2']; y0 = low(g); H2 = y + 4.4 + 5 * 3.75; BR = '#c9a98e'
    for w in Ws(g):
        w.y0 = y + 4.4
        if w.L > 20: punch(w, y + 4.4, 5, 3.75, 9, 3.3, 1.9, .95, .45, BR, (1.2, .94), ['#33393d', '#40484d', '#2a2f33'], '#3a3d40', 2)
        else: punch(w, y + 4.4, 5, 3.75, 2, 2.1, 1.9, .95, .45, BR, (1.2, .94), ['#33393d', '#40484d'], '#3a3d40', 2)
        w.y0 = y0; w.f('v_st', 0, w.L, 0, y0, y + 4.4, '#8a5a48', (1.5, .8)); m = max(1, round(w.L / 6)); [shopfront(w, w.L * i / m + .5, w.L * (i + 1) / m - .5, y + .05, 3.0, OFF_[i % 4], o=.02) for i in range(m)]; w.box('v_pl', -.05, w.L + .05, 0, .5, y + 4.2, y + 4.55, '#a8674f', 'frltb')
    parapet(g, H2, 1.1, BR); c = [g.exterior.interpolate(k, True) for k in np.linspace(.05, .95, 9)]; i = off(g, -1.6); [blob(X(p.x), H2 + .6, Z(p.y), 1.1, .8, 1.1, '#5f8a3c') for p in [i.exterior.interpolate(k, True) for k in np.linspace(.02, .98, 10)]]
    p0 = D(438, 322)
    for i in range(3): p = (p0[0] + i * 5, p0[1] + i * 2); x, z, yy = X(p[0]), Z(p[1]), YG(*p); cyl('paint', x, z, yy - .2, yy + 11, .09, .05, 8, '#e2e4e5'); cyl('paint', x, z, yy + 11, yy + 11.2, .12, n=8, col='#d8b040'); T = ((x, yy + 9.3, z), (x - 1.5, yy + 8.7, z + .5), (x - 1.5, yy + 10.1, z + .5), (x, yy + 10.8, z)); [quad('paint', *T[::o], None, L3('#f2f3f4', .95 if o > 0 else .85)) for o in (1, -1)]
