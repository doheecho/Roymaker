# 래미안금호하이리버 땅·축대·커뮤니티센터·상가·주차장 입구·금동어린이공원 만들기 — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('wfence', 'bfence', 'wire')); OUTD = sys.argv[1]
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read()
exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')]); exec(open(os.path.join(HERE, 'lib.py'), encoding='utf8').read())
# ── 땅과 축대 ── 벽 무늬: 꺾인 주차장 벽=어긋 붙인 돌, 상가·커뮤니티=밝은 화강석, 동 아래=회색 화강석, 공원=돌쌓기
MFL = LineString(D_(*MF)); CB = unary_union([LOW, UP]).buffer(3.5); STR = unary_union([r[1] for r in REG if r[0] == 'stair']).buffer(1.2); PKB = PARKG.buffer(1); SKIPW = {'com', 'terr'}; CS = G_((1100, 1040), (1300, 1030), (1300, 1220), (1100, 1220))
def wm(p): p = Point(p); return 'cbase' if CS.contains(p) and CB.buffer(16).contains(p) else 'ltile' if STR.contains(p) or CB.contains(p) or MFL.distance(p) < 3 else 'slim' if WLN.distance(p) < 3 else 'rough' if PKB.contains(p) else 'ptile'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('walk', 'lawn', 'court', 'stair', 'play', 'com', 'terr', 'entry', 'circle', 'sand', 'pplaza', 'plawn', 'ppath')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)").replace("        for ring in [g.exterior", "        if n in SKIPW: continue\n        for ring in [g.exterior")
exec(_g); SKIP = unary_union([CB, MAIN.buffer(14), BACK.buffer(11)]); ground(); rims()
def edges(poly):                                         # 바깥에서 보아 왼→오른 순서의 변들
    C = list(poly.exterior.coords); o = []
    for a, b in zip(C, C[1:]):
        a, b = np.array(a), np.array(b)
        if dist(a, b) < .2: continue
        u = (b - a) / dist(a, b); n = np.array((-u[1], u[0])); o.append((a, b, n) if not poly.contains(Point((a + b) / 2 + n * .15)) else (b, a, -n))
    return o
def flat(poly, y, m, up=True, col=None):                 # 평평한 판(up=False: 아래에서 보이는 천장)
    t = TX[m][1] if m in TX else (1, 1)
    for g in geoms(poly, .3):
        V, T_ = earcut(g)
        for a, b, c in T_:
            if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
            if not up: b, c = c, b
            Q = [V3(V[i], y) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q], col)
def low(p, n, k=1.6): return Y(float(gha(p[0] + n[0] * k, p[1] + n[1] * k)[0]))
def pillar(p, y0, y1, r=.42, col='#7f9594'): cyl('patinac', X(p[0]), Z(p[1]), y0, y1, r, n=12, cap=False) if 'patinac' in TX else cyl('paint', X(p[0]), Z(p[1]), y0, y1, r, n=12, col=col, cap=False)
# ── 커뮤니티센터 ──
yg, y1, y2, y3, yt = [Y(v) for v in (CG, C1, C2, C3, TB)]; LV = LOW.intersection(VOID); SOUTH = G_((1000, 1008), (1300, 1008), (1300, 1200), (1000, 1200)); NW_ = G_(*UPN).buffer(.6)
for a, b, n in edges(LOW):                               # 아래 두 층의 돌벽
    k = max(1, round(dist(a, b) / 5)); P = [a + (b - a) * i / k for i in range(k + 1)]; m = (a + b) / 2
    for p, r in zip(P, P[1:]):
        c = (p + r) / 2; v = LV.buffer(.3).contains(Point(c)); g0 = min(low(p, n), low(r, n), low(c, n)) - 3
        if v: g0 = y1
        if g0 > y2 - .3: continue
        s_ = SOUTH.contains(Point(c)); mid_ = max(g0, y1 + .25)
        if s_ and g0 < mid_: bay(p, r, g0, mid_, 'cbase', 0)
        bay(p, r, mid_ if s_ else g0, y2 + .15, 'ltile', 0)
    if dist(a, b) > 9 and min(low(a, n), low(b, n)) < y1 + 1: u = (b - a) / dist(a, b); bay(a + u * 2.2, b - u * (1.2 if not SOUTH.contains(Point(m)) else dist(a, b) * .4), y1 + 2.5, y1 + 3.9, 'louver2', .06)
LX = LineString(LOW.exterior.coords)
for a, b, n in edges(max(geoms(LV), key=lambda g: g.area)):      # 필로티 안쪽 벽: 뒤로 물러난 유리문과 어두운 돌
    c = (a + b) / 2
    if LX.distance(Point(c)) < .4: continue
    bay(b, a, yg - .2, y1, 'gdark', 0); u = (a - b) / dist(a, b); w = dist(a, b)
    if w > 8: bay(b + u * w * .22, a - u * w * .22, yg + .05, yg + 3.1, 'shop2', .08)
flat(LV, y1, 'paint', False, '#3c3a38'); flat(LV.difference(UP), y2, 'paver'); flat(UP.difference(unary_union([r[1] for r in REG if r[0] == 'com']).buffer(-.05)), yt, 'paver')
for q in ((1134, 916), (1143, 955), (1121, 992)): pillar(D(*q), yg - .3, y1, .5)
a_, b_ = np.array(D(1143, 955)), np.array(D(1121, 992)); f = Fr(*a_, -atan2(*(b_ - a_)[::-1])); box3('patina', f, 0, dist(a_, b_) / S, -.35, .35, y1 - 1.7, y1 - .95, None, 'nsewtb')
flat(UP.buffer(-.1), y3, 'paint', False, '#8b867f')      # 떠 있는 층의 밑면
core = LOW.intersection(UP.buffer(-3)).buffer(-.2)
for g in geoms(core): [bay(a, b, y2, y3 + .1, 'gdark', 0) for a, b, n in edges(Polygon(g.exterior).simplify(.3))]
for q in ((1171, 1036), (1177, 1112), (1132, 1088), (1136, 945)): p = D(*q); pillar(p, Y(float(gha(*p)[0])) - .5, y3 + .1, .5)
FAS, GH = .95, yt - y3 - 1.9
for a, b, n in edges(UP):
    g0 = min(low(a, n), low(b, n), low((a + b) / 2, n, 2.5)); u = (b - a) / dist(a, b); w = dist(a, b)
    if g0 > yt - 1.2: continue                           # 언덕에 붙은 뒷면
    bay(a, b, y3, y3 + FAS, 'patina', 0); bay(a, b, yt - FAS, yt + .12, 'patina', 0); nw = NW_.contains(Point((a + b) / 2))
    if nw and w > 6:                                     # 북쪽 날개: 깊은 발코니와 세로로 선 비늘살
        bay(a + u * 2.4 * S, b - u * .6 * S, y3 + FAS, yt - FAS, 'cglass', -2.4); k = max(2, round(w / S / 2.9))
        for i in range(k): p = a + u * w * (i + .55) / k - n * .75 * S; f = Fr(*p, -atan2(u[1], u[0]) + .5); box3('fin', f, -.72, .72, -.1, .1, y3 + FAS, yt - FAS)
        fence([tuple(p) for p in along(LineString([a - n * .4, b - n * .4]), 3)], 'signglass', 1.0, None, [(y3 + FAS) * S] * (max(1, round((w) / 3)) + 1)) if 0 else None
    else: bay(a + u * .5, b - u * .5, y3 + FAS, yt - FAS, 'cglass', -.7)
    bay(a - n * .8 * S, b - n * .8 * S, yt, yt + .85, 'ltile', 0); bay(b - n * 1.0 * S, a - n * 1.0 * S, yt, yt + .85, 'ltile', 0); quad('curb', V3(a - n * .8 * S, yt + .85), V3(b - n * .8 * S, yt + .85), V3(b - n * S, yt + .85), V3(a - n * S, yt + .85)); P = along(LineString([a - n * .9 * S, b - n * .9 * S]), 3.4); fence(P, 'bfence', .85, None, [TB + .85 * S] * len(P))
IN_ = UP.buffer(-1.6 * S, join_style=2); flat(UP.difference(IN_), y3 + FAS, 'paint', True, '#8d9b99'); flat(UP.difference(IN_), yt - FAS, 'paint', False, '#77716b')
for g in geoms(LOW.difference(UP.buffer(-.5))):          # 테라스 유리 난간
    pass
L_ = LineString(LOW.buffer(-.35, join_style=2).exterior.coords); P = along(L_, 3); run = []
for p in P + [None]:
    ok = p is not None and gha(*(np.array(p) + 0))[0] is not None and min(float(gha(p[0] + dx, p[1] + dz)[0]) for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2))) < C2 - 1.5 and not SITE.buffer(-1).boundary.distance(Point(p)) < .1
    if ok: run.append(p)
    else:
        if len(run) > 1: fence(run, 'signglass', 1.1, '#9aa5a6', [C2] * len(run), .05)
        run = []
E3 = next(e for e in edges(LOW) if Point((e[0] + e[1]) / 2).distance(Point(D(1133, 983))) < 3); u = (E3[1] - E3[0]) / dist(E3[0], E3[1]); signa('comm', E3[0] + u * 3, E3[1] - u * .5, y1 + .35, .85, .12)
for x_, y_, w in ((1066, 940, 9), (1098, 930, 9)): fence(along(LineString(D_((x_, y_), (x_ - 12, y_ + 40))), 3), 'bfence', .5, None) if 0 else None
# ── 꺾인 주차장 벽: 창(환기 살)과 짙은 돌판, 두겁 ──
W_ = D_(*WALLX); C_ = Point(D(1200, 760))
for i, (a, b) in enumerate(zip(W_, W_[1:])):
    a, b = np.array(b), np.array(a); u = (b - a) / dist(a, b); n = np.array((-u[1], u[0]))      # 동쪽에서 보아 왼(남)→오른(북)이 되게
    if (np.array(C_.coords[0]) - a) @ n < 0: a, b = b, a; u = -u; n = -n
    w = dist(a, b); ha, hb = [Y(float(BOXH(pyz_(*p)))) for p in (a, b)]; lo_ = max(low(a, n), low(b, n)); h = min(ha, hb)
    if h - lo_ < 1.6: continue
    top, bot = h - .9, max(lo_ + .3, h - 4.2); q0, q1 = a + u * 1.2, b - u * 1.2; bay(q0, q1, bot, top, 'fleck' if i % 2 else 'slim', .08)
    if i % 2 == 0: bay(q0 + u * w * .1, q0 + u * w * .5, top - 1.5, top - .3, 'louver2', .14)
    else: bay(q0 + u * w * .15, q1 - u * w * .15, top - 1.3, top - .35, 'louver2', .14); bay(q0 + u * w * .15, q1 - u * w * .15, bot + .3, bot + 1.1, 'louver2', .14) if top - bot > 3 else None
    P = along(LineString([a - n * .6, b - n * .6]), 3.4); H_ = [float(BOXH(pyz_(*p))) for p in P]
    for p, r, h0, h1 in zip(P, P[1:], H_, H_[1:]): bay(p, r, Y(h0) - .2, Y(h0) + .55, 'ltile', .42); quad('curb', V3(np.array(p) + n * .7, Y(h0) + .55), V3(np.array(r) + n * .7, Y(h0) + .55), V3(np.array(r) - n * .3, Y(h0) + .55), V3(np.array(p) - n * .3, Y(h0) + .55))
    fence([tuple(np.array(p) - n * .2) for p in P], 'bfence', 1.1, None, [v + .5 for v in H_])
# ── 동 아래 구조물(103·104·105동 북쪽과 후문 길 쪽): 필로티 구멍, 주황 환기창, 줄무늬 돌 ──
MR = Polygon(MC.exterior); k_ = 0
for a, b, n in edges(MR.simplify(.25)):
    w = dist(a, b)
    if w < 4.5: continue
    k = max(1, round(w / 8)); u = (b - a) / w
    for i in range(k):
        p, r = a + u * w * i / k + u * .5, a + u * w * (i + 1) / k - u * .5; c = (p + r) / 2; g0 = low(c, n, 2); t_ = Y(TM); wr = dist(p, r)
        if t_ - g0 < 3.4 or MAIN.boundary.geoms[1].distance(Point(c)) < 12 or BACK.boundary.geoms[1].distance(Point(c)) < 8: continue
        k_ += 1
        if t_ - g0 > 6: bay(p, r, t_ - 3.5, t_ - .9, 'dark', .05); bay(p, r, t_ - 3.5, t_ - 2.55, 'signglass', .12); bay(p - u * .5, p + u * .7, g0 - .3, t_, 'gdark', .1)
        elif k_ % 2: bay(p, r, g0 - .3, t_ - .2, 'gdark', .06)
        if k_ % 3 == 0 and wr > 5: q0, q1 = p + u * wr * .22, r - u * wr * .22; y_ = g0 + .5; hh = min(2.6, t_ - g0 - 4.1) if t_ - g0 > 6 else min(2.2, t_ - g0 - 1.2); (bay(q0, q1, y_, y_ + hh, 'orange', .14), bay(q0 + u * .5, q1 - u * .5, y_ + .3, y_ + hh - .3, 'olouver', .2)) if hh > 1.2 else None
def deckrail(L, h, m='bfence', cond=None):               # 단 끝을 따라가는 난간
    run = []
    for p in along(L, 3.4) + [None]:
        ok = p is not None and min(float(gha(p[0] + dx, p[1] + dz)[0]) for dx, dz in ((2.4, 0), (-2.4, 0), (0, 2.4), (0, -2.4))) < h - 1.3 and not STR.buffer(1).contains(Point(p)) and not ALLF.buffer(.6).contains(Point(p)) and (cond is None or cond(p))
        if ok: run.append(p)
        else:
            if len(run) > 1: fence(run, m, 1.2, None, [h] * len(run))
            run = []
deckrail(LineString(MR.buffer(-.7, join_style=2).exterior.coords), TM, 'signglass')
for g in geoms(BC): deckrail(LineString(Polygon(g.exterior).buffer(-.7, join_style=2).exterior.coords) if g.buffer(-.7).geom_type == 'Polygon' else LineString(g.exterior.coords), TB, cond=lambda p: not CB.contains(Point(p)))
deckrail(MFL.parallel_offset(1.0, 'right'), TN)
# ── 지하주차장 입구 ──
def pgate(L, half, ext, y, top):
    e, q = np.array(L.coords[-1]), np.array(L.interpolate(L.length - 6).coords[0]); d = (e - q) / dist(e, q); l = np.array((d[1], -d[0])); c = e - d * 3.4; portal(tuple(c + l * half), tuple(c - l * half), y, top, 2.9, ext=ext)
    for s_ in (1, -1): p = c + l * s_ * (half - .5) - d * 1.2; [cyl('paint', X(p[0]), Z(p[1]), Y(y) + .9 * i / 3, Y(y) + .9 * (i + 1) / 3, .22, n=6, col=['#e2b21e', '#1d1e20'][i % 2], cap=False) for i in range(3)]
pgate(MAIN, 6.4, 3.2, TN, TM); pgate(BACK, 4.4, 1.6, BYE, TM)
# ── 상가 ── 북쪽 마당 밑으로 드러난 벽. 가게마다 앞 보도 높이가 다르다
N1 = [None, 'cu', None, 'bresh', 'hiriver', 'hansem', None, 'twosome', None, 'miso', 'ok', 'samsung', None, None]; N2 = [None, None, None, 'animal', 'massage', 'clinic', None, 'hair', None, 'dental', 'academy', 'yoga', None, None]; NB = len(N1); FL_ = MFL.length; at_ = lambda v: np.array(MFL.interpolate(v).coords[0]); yN = Y(TN)
EDG = np.array([MFL.interpolate(v).coords[0] for v in np.linspace(0, FL_, 500)])
for i in range(NB):
    a, b = at_(FL_ * i / NB), at_(FL_ * (i + 1) / NB); a, b = b, a      # 북쪽에서 보면 왼쪽이 동쪽
    u = (b - a) / dist(a, b); n = np.array((-u[1], u[0])); dv = max([float((q - a) @ n) for q in EDG if -.2 < (q - a) @ u < dist(a, b) + .2] + [0]); a, b = a + n * dv, b + n * dv; g0 = max(low(a, n, 3), low(b, n, 3)); h = yN - g0
    if h < 3.2: bay(a, b, g0 - 1, yN, 'ltile', .04); continue
    hs = min(2.8, h - 1.1); bay(a, b, g0 - 2, yN, 'ltile', .04); bay(a + u * .7, b - u * .7, g0 + .08, g0 + hs, f'shop{i % 4}', .12); s1 = g0 + hs + .08
    if N1[i]: signa(N1[i], a, b, s1 + .1, .8, .2)
    bx('patina', a + n * 1.5, b + n * 1.5, 1.5, s1 - .06, s1 + .06) if h > 4 else None; y = s1 + 1.15; j = 0
    for e in (a,): pillar(e + n * 1.3, g0 - 1, min(s1, yN - .3), .32, '#8d8f91')
    while yN - y > 2.2:                                  # 윗층
        wh = min(1.9, yN - y - .9); bay(a + u * .5, b - u * .5, y, y + wh, 'louver2' if (i + j) % 4 == 2 else 'cglass', .1)
        if j == 0 and N2[i] and yN - y - wh > .9: signa(N2[i], a, b, y + wh + .1, min(.85, yN - y - wh - .15), .2); wh += .9
        y += wh + 1.0; j += 1
c = D(700, 340); p0, p1 = D(622, 408), D(660, 424)
srail((622, 408), (660, 424), 8.6, at(612, 404), TN); srail((1304, 1642), (1284, 1584), 5, TP, TB); srail((1384, 1806), (1330, 1802), 6.6, at(1388, 1806), TP); srail((1202, 1806), (1246, 1796), 4.2, at(1172, 1812), TP); srail((1036, 1006), (1012, 996), 4.6, TB, TM)
# ── 가운데 광장·놀이터·운동장 ──
yN_ = Y(TN) + .03
for r in (8.6, 6.4, 4.2, 2.1): flat(CTR.buffer(r).difference(CTR.buffer(r - .5)), yN_, 'paint', True, '#8c8982')
cyl('paint', X(CTR.x), Z(CTR.y), yN_, yN_ + .5, 1.0, n=14, col='#a9a59d'); blob(X(CTR.x), yN_ + 1.1, Z(CTR.y), .8, .8, .8, '#4f7a38')
slide(*D(880, 735), .3); swing(*D(850, 745), .5); slide(*D(735, 1012), -.4); swing(*D(690, 1010), .2); pavil(960, 720); pavil(650, 940); pavil(1030, 1190)
q = D_((1076, 1118), (1104, 1118), (1104, 1172), (1076, 1172)); fence(along(LineString(q + q[:1]), 4), 'bfence', 2.4, None); y = Y(TB) + .05; [bar('paint', V3(np.array(q[i]) * .94 + np.array(q[(i + 2) % 4]) * .06, y), V3(np.array(q[(i + 1) % 4]) * .94 + np.array(q[(i + 3) % 4]) * .06, y), .08, '#f2f2ee') for i in range(4)]
# ── 금동어린이공원 ──
slide(*D(1284, 1690), .9, '#2f6fc0', '#c8372c', '#f0c02e'); swing(*D(1262, 1718), .4); slide(*D(1300, 1770), 1.5) if 0 else None
c = D(1272, 1732); [bar('paint', V3((c[0] + 4 * cos(t), c[1] + 4 * sin(t)), Y(TP) + .12), V3((c[0] + 4 * cos(t + .4), c[1] + 4 * sin(t + .4)), Y(TP) + .12), .16, '#8a6a4a') for t in np.arange(0, 6.28, .4)]
def bench(px, py, a=0): f = Fr(*D(px, py), a); y = YG(*D(px, py)); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .27, y + .55, y + .9, None, 'nsew'); [box3('paint', f, s - .05, s + .05, -.2, .2, y, y + .4, '#3a3c3e') for s in (-.7, .7)]
for q in ((1326, 1690, 1.5), (1326, 1720, 1.5), (1244, 1700, -1.5), (1300, 1806, 0), (1270, 1796, .3), (1316, 1650, 1.5)): bench(*q)
for i in range(5):                                       # 등나무 시렁
    x_, y_ = 1256 + i * 11, 1776 + i * 5; p, r = D(x_, y_), D(x_ + 9, y_ - 22); g = Y(TP); [cyl('paint', X(v[0]), Z(v[1]), g, g + 2.5, .1, n=6, col='#6a4c38', cap=False) for v in (p, r)]; bar('wood', V3(p, g + 2.55), V3(r, g + 2.55), .16)
[bar('wood', V3(D(1254 + d[0], 1776 + d[1]), Y(TP) + 2.7), V3(D(1302 + d[0], 1797 + d[1]), Y(TP) + 2.7), .14) for d in ((0, 0), (3, -7), (6, -15), (9, -22))]; [blob(X(p[0]), Y(TP) + 2.9, Z(p[1]), 1.6, .4, 1.4, '#6d9a43') for p in D_((1268, 1770), (1284, 1777), (1298, 1784))]
p, r = D(1392, 1822), D(1388, 1850); g = Y(at(1392, 1836)); bx('ltile', np.array(r), np.array(p), .8, g - .6, g + 1.5); _sign0('park', *[(X(v[0]), Z(v[1])) for v in (r, p)], g + .5, g + 1.25, .06)
# ── 나무 ──
av = unary_union([ALLF.buffer(4.5), UP.buffer(1), LOW.buffer(1), PLZ, RUB] + [r[1].buffer(1.6) for r in REG if r[0] in ('drive', 'side', 'stair', 'ramp', 'play', 'court', 'entry', 'com', 'terr', 'circle', 'ppath', 'sand')]); I = SITE.buffer(-2); K3 = ['pine', 'round', 'round', 'maple']
plant(CLIFF.buffer(-1.5).difference(WLN.buffer(9)), 20, ['pine', 'round', 'round'], 6, (.55, .8)); FREE_ = unary_union(FREE); plant(FREE_.intersection(PARKG).buffer(-1), 46, ['round', 'round', 'ginkgo', 'maple'], 6.5, (.8, 1.1)); plant(PARKG.buffer(-3), 14, ['round', 'ginkgo'], 8)
plant(FREE_.difference(PARKG).buffer(-1.6), 120, ['round', 'round', 'pine', 'maple'], 7, (.7, 1.05)); plant(NC.intersection(I), 40, ['pine', 'pine', 'round', 'maple'], 9); plant(MC.buffer(-3), 60, K3, 10, (.7, 1)); plant(BC.buffer(-3), 40, K3, 9, (.7, 1)); plant(EG.buffer(-1), 12, ['pine', 'round'], 9, (.6, .8))
cb = CLIFF.buffer(-1).difference(WLN.buffer(3)); shapely.prepare(cb); b0 = cb.bounds; k = 0
while k < 110:                                          # 암벽을 덮은 덤불
    p = (R0.uniform(b0[0], b0[2]), R0.uniform(b0[1], b0[3]))
    if shapely.contains_xy(cb, *p): k += 1; bush(*p, R0.uniform(.8, 1.5), R0.choice(['#5f7a3c', '#7a8a4a', '#8a6a44', '#4f6a34', '#6d8a43']))
for g in geoms(COMF):                                    # 커뮤니티 앞 낮은 화단
    for p in along(LineString(D_((1168, 900), (1176, 960))), 3) + along(LineString(D_((1180, 1010), (1194, 1070))), 3): bush(*p, .8, '#7d5a3c') if g.buffer(-1).contains(Point(p)) else None
for L in ([(660, 700), (600, 740)], [(480, 840), (640, 905), (820, 985)], [(560, 1060), (640, 1090), (760, 1100)], [(1010, 680), (1030, 800), (1020, 920)], [(1040, 1130), (1010, 1230)], [(1060, 1440), (1180, 1570)], [(1238, 1640), (1238, 1790)], [(860, 580), (930, 660)]):
    for p in along(LineString(D_(*L)), 30): lamp(*p) if SITE.contains(Point(p)) and not av.contains(Point(p)) else None
save(os.path.join(OUTD, 'danji.glb'), 'RaemianHiriver'); G.clear()
SLOT = {}
for k, x, y, z, w, h, nx, nz in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop='커뮤니티' if k == 'comm' else '상가', cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'HiriverSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '아래 구조물', k_)
