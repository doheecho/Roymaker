# 센트라스 동쪽: 단지 땅(danji)·왕십리로길 상가(shops)·새 건물(samsung 삼성교회, dosun 도선고, kkot 꽃재교회)·간판(signs) — python3 build.py 출력폴더. 그리기 함수는 텐즈힐·센트라스 서쪽 것을 같이 쓴다
import sys, os
HERE2 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE2); sys.path.append(os.path.join(HERE2, '../make_xi'))
from kit import *; import btex, layout; from ground import _be, _bn, _bs
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire')); OUTD = sys.argv[1]; b0 = SITE.bounds
exec(cut('build.py', '_src = open', 'V3 = lambda').replace('HERE,', 'T1,')); V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
exec(cut('build.py', "_g = _src[", 'def rims():      ').replace("'deckend')", "'deckend', 'terr')"))
_NS = unary_union([LineString([*MJ, XM]).buffer(24), LineString([(320, -1890), (520, -1890), (640, -1930), (790, -1900)]).buffer(16)]); wm = lambda p: 'nstone' if _NS.contains(Point(p)) else 'gran2'
exec(cut('build.py', 'def rims():      ', 'SKIPR =')); exec(cut('build.py', 'class Wall:', '# ── 상가 밑동')); exec(cut('build.py', 'def portal(', "_q = D_(*PARKR)")); exec(cut('build.py', 'def srail(', "srail((1688")); exec(cut('build.py', 'def pavil(', 'pavil(1572')); exec(cut('build.py', 'def bench(', 'def snap(')); exec(cut('build.py', 'def loop(', 'for k, (g, h) in TEN'))
_b2 = open(os.path.join(HERE2, '../make_tenshill2/build.py'), encoding='utf8').read(); c2 = lambda a, e: _b2[_b2.index(a):_b2.index(e, _b2.index(a))]
exec(c2('def shop(w,', "for k in ('A', 'B'")); exec(c2('def poly(w,', 'cl = lambda')); exec(c2('def pend(', 'pend(PK'))
_w = open(os.path.join(CW, 'mall.py'), encoding='utf8').read(); cw = lambda a, e: _w[_w.index(a):_w.index(e, _w.index(a))]
exec(cw('class Run:', 'def skin(')); exec(cw('def boxp(', '# ── 왕십리로길 쪽'))
def fitw(L, spec): t = sum(q[1] for q in spec); return [(q[0], q[1] * L / t, *(q[2:] or ({},))) for q in spec]
def fixs(k, w, s0, s1, o, y0, y1): p, r = w.P(s0, o, 0), w.P(s1, o, 0); _sign0(k, (p[0], p[2]), (r[0], r[2]), y0, y1, 0)      # 바꾸지 않는 간판
# ════ 단지 땅 ════
ground(); yf = lambda P, h=None, m='bfence', t=1.2, col=None: (lambda A: fence(A, m, t, col, None if h is None else [h] * len(A)))(along(LineString(D_(*P)), 4))
sub = lambda L, a, b: LineString(list(L.coords)[a:b])
pend(sub(RN, 0, 3), 5.2, -42.6, 3.0, 5, 'parkin', 1.3); pend(sub(RG, 0, 3), 4.2, -34.8, 3.0, 16, 'parkin', 1.0); pend(sub(RE_, 0, 3), 5.4, -34.0, 3.0, 17, 'parkin', 1.0)
for L, w_, a in ((RN, 5.9, 1), (RG, 4.7, 0), (RE_, 6.0, 1)):      # 주차장 길 옆 난간
    q = np.array(L.coords)[a:3]; u = (q[-1] - q[0]) / dist(q[0], q[-1]); v = np.array((-u[1], u[0]))
    for s in (1, -1): fence(along(LineString([tuple(p + v * s * w_) for p in q]), 4), 'bfence', 1.1, None)
for (a, b, w, h0, h1) in STN: srail(a, b, w, h0, h1)
yf([(650, 200), (650, 208)], -36.45); yf([(650, 230), (650, 239)], -36.45); yf([(779, 72), (779, 345)], None, 'bfence', 1.5); yf([(779, 383), (779, 537), (1118, 537), (1118, 383)], HSCH, 'wire', 4.2, '#4a6a55'); yf([(871, 385), (871, 533)], HSCH, 'wire', 3.0, '#4a6a55')
def booth(px, py, a=0, k=None):                          # 검은 물막이판 경비실, 한쪽 벽이 기울어 있다
    f = Fr(*D(px, py), a); y = YG(*D(px, py)); box3('dslat', f, -1.9, 1.9, -1.4, 1.4, y - .3, y + 3.0, None, 'nsew'); box3('paint', f, -2.2, 2.6, -1.7, 1.7, y + 3.0, y + 3.35, '#a9adaf', 'nsewtb')
    for s in (1, -1): A = [f(1.9, s * 1.7, y - .3), f(2.6, s * 1.7, y + 3.0)]; bar('paint', *A, .3, '#a9adaf')
    for s in (1, -1): p, r = f(-s * 1.5, s * 1.43, 0), f(s * .9, s * 1.43, 0); quad('bwin', (p[0], y + 1, p[2]), (r[0], y + 1, r[2]), (r[0], y + 2.1, r[2]), (p[0], y + 2.1, p[2]), ((0, 1), (.4, 1), (.4, 0), (0, 0))); p, r = f(-s * .6, s * 1.45, 0), f(s * 1.5, s * 1.45, 0); _sign0('inform', (p[0], p[2]), (r[0], r[2]), y + 2.35, y + 2.76, 0)
    if k: p, r = f(-1.8, 1.46, 0), f(-1.3, 1.46, 0); _sign0(k, (p[0], p[2]), (r[0], r[2]), y + 2.3, y + 2.8, 0)
booth(716, 40, 0); booth(1846, 768, 0, 'n02')
def board(k, px, py, a, w, h, y1=0, col='#3f4448'): f = Fr(*D(px, py), a); y = YG(*D(px, py)); [cyl('paint', *f(s * w * .42, 0, 0)[::2], y - .2, y + y1 + h, .05, n=6, col='#8a8f94', cap=False) for s in (1, -1)]; box3('paint', f, -w / 2, w / 2, -.07, .07, y + y1, y + y1 + h, col, 'nsewtb'); [(lambda p, r: _sign0(k, (p[0], p[2]), (r[0], r[2]), y + y1 + .03, y + y1 + h - .03, 0))(f(-s * w / 2, s * .09, 0), f(s * w / 2, s * .09, 0)) for s in (1, -1)]
board('mallp', 776, 36, 0, 1.8, 1.0, 1.4)
# ── 문주: 정문(차 드나드는 지붕, 동쪽 끝이 경비실)과 북문(사람만) ──
def gate(p, r, y, h, dp, legs, col='#8b9094'):           # p→r = 바깥에서 보아 왼→오른. legs = 왼쪽·오른쪽 다리 폭(위, 아래)
    w = Wall(p, r); L = w.L; w.box('dslat', 0, L, -dp, 0, y + h, y + h + 1.35, None, 'frltbk'); w.box('paint', -.15, L + .15, -dp - .1, .12, y + h + 1.2, y + h + 1.45, col, 'frltbk'); w.box('paint', 1.2, L - 1.2, .0, .14, y + h + .12, y + h + .3, col, 'frltb'); w.bot('paint', 0, L, -dp, 0, y + h - .01, '#d9dadb')
    for s, (a, b) in ((0, legs[0]), (1, legs[1])):
        e = lambda v: v if s == 0 else L - v
        for o, fl in ((0, 0), (-dp, 1)):
            q = [w.P(e(-.6), o, y - .4), w.P(e(b), o, y - .4), w.P(e(a), o, y + h), w.P(e(0), o, y + h)]; q = q[::-1] if (s ^ fl) else q; t = [(v[0] * .25 + v[2] * .25, -v[1] / 1.4) for v in q]; quad('dslat', *q, t)
        i0, i1 = w.P(e(b), -dp, y - .4), w.P(e(b), 0, y - .4); i2, i3 = w.P(e(a), 0, y + h), w.P(e(a), -dp, y + h); q = (i0, i1, i2, i3); quad('paint', *(q if s else q[::-1]), None, '#cdd0d2'); quad('paint', *(q[::-1] if s else q), None, '#cdd0d2')
        o0, o1 = w.P(e(-.6), 0, y - .4), w.P(e(-.6), -dp, y - .4); o2, o3 = w.P(e(0), -dp, y + h), w.P(e(0), 0, y + h); q = (o0, o1, o2, o3); quad('dslat', *q); quad('dslat', *q[::-1]); [bar('paint', w.P(e(-.62), o, y - .4), w.P(e(-.05), o, y + h + 1.3), .28, col) for o in (.06, -dp - .06)]
    return w
yg = Y(ho(1284, 846)); w = gate(D(1230, 827), D(1340, 861), yg, 4.6, 5.0, ((2.2, 1.0), (6.2, 6.4))); L = w.L; fixs('centg', w, 2.0, 9.0, .2, yg + 4.95, yg + 5.75); fixs('inform', w, L - 6.0, L - 3.0, .06, yg + 3.0, yg + 3.55); fixs('n01', w, L - 6.0, L - 5.3, .07, yg + 2.1, yg + 2.8); w.pic('bwin', L - 5.2, L - 1.0, .05, yg + 1.0, yg + 2.5, .7)
_f = Fr(*D(1262, 832), -.31); [box3('paint', Fr(*D(x, y_), -.31), -.18, .18, -.18, .18, yg, yg + 1.15, '#2b2d2f') for x, y_ in ((1268, 824), (1296, 834))]; bar('paint', V3(D(1268, 824), yg + 1.0), V3(D(1282, 829), yg + 1.0), .09, '#e8e8e4'); bar('paint', V3(D(1296, 834), yg + 1.0), V3(D(1284, 830), yg + 1.0), .09, '#e8e8e4')
yn = Y(ho(1486, 196)); w = gate(D(1528, 208), D(1447, 191), yn, 4.4, 3.4, ((2.0, 3.6), (2.0, 3.6))); fixs('centg', w, 3.0, 8.6, .2, yn + 4.72, yn + 5.42)
f = Fr(*D(1938, 292), -.6); y = YG(*D(1938, 292)); box3('nstone', f, -3.4, 3.4, -.35, .35, y - .6, y + 1.5, None); p, r = f(-2.6, -.37, 0), f(2.6, -.37, 0); _sign0('centlas', (r[0], r[2]), (p[0], p[2]), y + .4, y + 1.25, 0)      # 양지사거리 모서리 돌 표지
# ── 둥근 정원: 낮은 흰 담 두 겹 ──
def ring(cx, cy, r, h, t, m='white', gaps=(), n=56):
    c = D(cx, cy); y = Y(-31.05); r0 = r * .3957
    for i in range(n):
        a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n
        if any(a <= degrees((a0 + a1) / 2) <= b for a, b in gaps): continue
        p = lambda a, q: (c[0] + (r0 + q) * cos(a), c[1] + (r0 + q) * sin(a)); w = Wall(p(a1, 0), p(a0, 0)); w.box(m, 0, w.L, -t, 0, y - .3, y + h, None, 'ftk')
G1 = ((20, 48), (120, 150), (205, 230), (285, 310)); ring(1667, 476, 70, 1.0, .35, 'white', G1); ring(1667, 476, 54, .45, .5, 'gran2', G1)
for px, py, r in ((1650, 455, 1.1), (1640, 482, 1.3), (1684, 505, .9), (1690, 460, 1.0)): blob(*V3(D(px, py), YG(*D(px, py)) + .3), r, .6, r * .8, '#8f9290')
# ── 놀이터·코트 ──
for px, py, a in ((1262, 383, .3), (1216, 395, 0), (712, 400, .5), (928, 706, .2), (1362, 612, .8), (733, 795, 1.57), (1836, 536, 0)): slide(*D(px, py), a, *(('#2f7fc0', '#3a96d8', '#e8703a') if px == 733 else ()))
for px, py, a in ((1190, 385, .2), (908, 716, 0), (1348, 620, .5)): swing(*D(px, py), a)
yh = Y(HSCH) + .03; q = D_((786, 390), (867, 390), (867, 526), (786, 526)); loop(q, yh); bar('paint', V3(D(786, 458), yh), V3(D(867, 458), yh), .07, '#f1f2ee'); loop([D(826.5 + 9 * cos(t), 458 + 9 * sin(t)) for t in np.linspace(0, 2 * pi, 21)[:-1]], yh)
for px, py, s in ((826, 388, 1), (826, 528, -1)): [bar('paint', *a, .1, '#e8e8e4') for a in ((V3(D(px - 6, py), yh), V3(D(px - 6, py), yh + 2)), (V3(D(px + 6, py), yh), V3(D(px + 6, py), yh + 2)), (V3(D(px - 6, py), yh + 2), V3(D(px + 6, py), yh + 2)))]
for px, d in ((876, 1), (1108, -1)): [bar('paint', *a, .12, '#f1f2ee') for a in ((V3(D(px, 446), yh), V3(D(px, 446), yh + 2.4)), (V3(D(px, 474), yh), V3(D(px, 474), yh + 2.4)), (V3(D(px, 446), yh + 2.4), V3(D(px, 474), yh + 2.4)))]
for a, b in ((818, 896), (944, 1046)):                    # 스탠드 위 줄무늬 천막
    n = round((b - a) / 13)
    for i in range(n): x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; q = [V3(D(x0, 384), yh + 2.9), V3(D(x1, 384), yh + 2.9), V3(D(x1, 374), yh + 3.5), V3(D(x0, 374), yh + 3.5)]; c = '#3f9a6a' if i % 2 else '#eef2ee'; quad('paint', *q, None, c); quad('paint', *q[::-1], None, c); [cyl('paint', *V3(D(x0, z), 0)[::2], yh, yh + 3, .05, n=5, col='#8a8f94', cap=False) for z in (384, 374)]
for i in range(7): x, z = 1120, 410 + i * 13; boxp((x - 5, z - 6), (x + 5, z + 6), yh + 2.7, yh + 2.8, 'paint', '#e6eaea', '#e6eaea'); [cyl('paint', *V3(D(x + s * 4, z), 0)[::2], yh, yh + 2.7, .05, n=5, col='#8a8f94', cap=False) for s in (1, -1)]
yq = YG(*D(958, 96)); w = Wall(D(975, 101), D(930, 90)); w.box('dkgr', 0, w.L, -.8, 0, yq + 3.4, yq + 4.8, None, 'frltbk'); [w.box('gran2', a, a + 1.0, -.8, 0, yq - .4, yq + 3.4, None, 'frlk') for a in (0, w.L - 1.0)]; PART[0] = '도선고등학교 정문'; w.sg('dosuns', 1.2, w.L - 1.2, .05, yq + 3.6, yq + 4.6)      # 학교 정문
for x, y_ in ((693, 377), (1398, 590), (1500, 452), (1650, 762), (1850, 505), (1130, 710)): pavil(x, y_)
for p, a in (((700, 235), 0), ((735, 150), 1.57), ((1086, 700), 0), ((1150, 700), 0), ((1290, 412), 0), ((1240, 470), .8), ((1420, 556), -.8), ((1452, 590), -.8), ((1580, 420), 0), ((1600, 470), 1.57), ((1740, 520), 0), ((1700, 744), 0), ((900, 660), 0), ((590, 220), 1.57), ((590, 400), 1.57), ((590, 610), 1.57)): bench(*p, a)
for i in range(8): x = 1786 + i * 0; pass
# 126·124동 옆 주차장 계단실
for a, b in (((652, 226), (664, 236)), ((688, 236), (712, 246)), ((686, 440), (704, 460)), ((726, 446), (742, 470))): h = Y(gh(*D((a[0] + b[0]) / 2, b[1] + 4))); boxp(a, b, h - .4, h + 2.9, 'gran2', '#a9adaf')
f = Fr(*D(1068.5, 618), 1.4)
# ── 나무 ──
BL = unary_union([foot(k, 'base').buffer(4) for k in FT] + [foot(k).buffer(3) for k in FT] + [EG[k].buffer(3) for k in EG] + [SAMG.buffer(3), SCHG.buffer(3), CHUG.buffer(4), RN.buffer(9), RG.buffer(8), RE_.buffer(10), Polygon(D_((1226, 790), (1346, 830), (1346, 870), (1226, 840))).buffer(3), L_((1447, 200), (1528, 214)).buffer(8)])
av = unary_union([BL] + [r[1].buffer(1.5) for r in REG if r[0] in ('drive', 'stair', 'path', 'play', 'court', 'pod', 'walk')]); T = []; exec(cut('build.py', 'def plant(', 'av0 = av'))
K_ = ['round', 'round', 'pine', 'maple', 'ginkgo']; _a = av; av = unary_union([BL.difference(unary_union([EG[k].buffer(3) for k in EG]))]); [plant(g.buffer(-1), 1 + (i % 3 == 1), ['pine'], 9, (.95, 1.15)) for i, g in enumerate(GB)]; av = _a
NG_ = N_.difference(unary_union([SCY, CHY])); _hs = LineString(D_((770, 70), (770, 540), (1128, 546), (1134, 360))).buffer(4.5); plant(_hs.intersection(N_), 60, ['round', 'ginkgo', 'round'], 7, (.6, .8))
plant(unary_union([_be, _bn, _bs]).buffer(-1), 54, ['pine', 'round', 'round', 'maple'], 8, (.7, 1.0)); plant(NG_.buffer(-1.5), 210, K_, 9, (.62, 1.0)); plant(S_.buffer(-3), 14, ['pine', 'round', 'maple'], 9, (.7, .95))
av = BL; plant(unary_union([r[1] for r in REG if r[0] == 'bed']).intersection(unary_union([SCY, CHY, BX(655, 780, 0, 66)])).buffer(-.6), 26, ['round', 'pine', 'maple'], 8, (.6, .85)); plant(GC.difference(PLAY['g'][0]).buffer(-1.5), 10, ['round'], 11, (.5, .6)); av = _a
I = SITE.buffer(-2.4).difference(unary_union([_a, *[r[1] for r in REG if r[0] == 'front'], SCY, S_])); shapely.prepare(I)
for i in range(900):
    p = (R0.uniform(*b0[::2]), R0.uniform(*b0[1::2]))
    if shapely.contains_xy(I, *p): [bush(p[0] + R0.uniform(-2, 2), p[1] + R0.uniform(-2, 2), R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 5 == 0 else '#5f8a3c'])) for _ in range(3)]
for g in GB: [bush(R0.uniform(*g.bounds[::2]), R0.uniform(*g.bounds[1::2]), R0.uniform(.5, .75), R0.choice(['#7a6a48', '#5f8a3c', '#6b7a40'])) for _ in range(9)]
for P_ in ([(1040, 842), (1215, 842)], [(1976, 285), (1976, 470)], [(1976, 515), (1976, 735)], [(1560, 194), (1970, 277)]):      # 길가 자연석
    for p in along(LineString(D_(*P_)), 5): r = R0.uniform(.55, 1.0); blob(X(p[0]), YG(*p) + .15, Z(p[1]), r * 1.2, r * .7, r, R0.choice(['#8f8a80', '#9a958b', '#7f7b72']), True)
for (L_1, f_), wd in PATHS:
    for k in range(1, int(L_1.length // 34) + 1): p, r = L_1.interpolate(k * 34 - 12), L_1.interpolate(k * 34 - 11); n = np.array((-(r.y - p.y), r.x - p.x)); c = np.array((p.x, p.y)) + n * (wd / 2 + 1.6); shapely.contains_xy(SITE, *c) and not BL.contains(Point(c)) and lamp(*c)
save(os.path.join(OUTD, 'danji.glb'), 'CentrasEast'); G.clear()
exec(open(os.path.join(HERE2, 'mall.py'), encoding='utf8').read()); exec(open(os.path.join(HERE2, 'civic.py'), encoding='utf8').read())
# ── 간판 모음 ──
exec(cut('build.py', 'SLOT = {}').replace("'TenshillSigns'", "'CentrasEastSigns'").replace("os.path.join(HERE, 'shop_slots.json')", "os.path.join(HERE2, 'shop_slots.json')"))
