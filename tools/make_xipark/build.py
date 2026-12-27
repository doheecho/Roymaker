# 신금호파크자이 땅·옹벽·상가·문주·주차장 입구 만들기 — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('wfence', 'bfence', 'wire')); OUTD = sys.argv[1]
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read()
_sign0 = sign; SQ = []
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1])])
def signa(k, p, r, y, h=None, off=.08, w=None):         # p→r(raw, 바깥에서 왼→오른) 가운데에 간판 비율대로
    a, b = np.array((X(p[0]), Z(p[1]))), np.array((X(r[0]), Z(r[1]))); L = np.linalg.norm(b - a); c = (a + b) / 2; u = (b - a) / L; v = btex.b.SIGNS[k]; h = h or 1; w = min(w or h * v[0] / v[1], L * .94); h = w * v[1] / v[0]; sign(k, tuple(c - u * w / 2), tuple(c + u * w / 2), y, y + h, off)
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
ALLB, BRK = unary_union([l.buffer(h) for l, h in KEEP] + [r.line.buffer(r.w / 2 + r.sw) for r in ROADS]), G_((1150, 1240), (1300, 1300), (1130, 1430), (1040, 1425), (1040, 1330), (1100, 1250))
STONE = unary_union([box(-900, -330, -850, 200), G_((560, 1790), (1000, 1740), (1000, 1850), (560, 1850))])
# 벽산아파트의 땅·옹벽 그리기를 그대로 쓰되 옹벽 무늬만 자리마다 바꾼다: 화강석 판(기본)·붉은 벽돌(13길 모퉁이)·돌쌓기(서쪽)
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('walk', 'lawn', 'court', 'stair', 'pond', 'ev', 'hole')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
STR = unary_union([r[1] for r in REG if r[0] == 'stair']).buffer(1.2); wm = lambda p: 'gwall' if STR.contains(Point(p)) else 'brickw' if BRK.contains(Point(p)) else 'rough' if STONE.contains(Point(p)) else 'gwall'
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')])
GATEC = LineString(D_((1330, 808), (1200, 808))).buffer(12)
def part(a, b):                                          # 단지 둘레에서 a→b(px) 구간(짧은 쪽)
    E_ = LineString(SITE.exterior.coords); u, v = [E_.project(Point(D(*p))) for p in (a, b)]; L = E_.length; d = (v - u) % L; sg = 1 if d < L - d else -1; d = min(d, L - d); return [np.array(E_.interpolate((u + sg * d * i / 160) % L).coords[0]) for i in range(161)]
PERI1, PERI2 = part((1293, 784), (1222, 486)), part((1222, 486), (500, 752)); PERI = LineString(PERI1 + PERI2[1:])
def perimeter():                                        # 109동 동쪽: 낮은 돌담 위 유리 난간 / 매봉18길 쪽: 나무 울타리와 키 큰 철망
    inn = SITE.buffer(-.7)
    for Q, k in ((PERI1, 0), (PERI2, 1)):
        P = along(LineString([LineString(inn.exterior.coords).interpolate(LineString(inn.exterior.coords).project(Point(q))).coords[0] for q in Q[::4]]).simplify(.2), 3.8 if not k else 3.4); g = ys(P); o = outer(*np.array(P).T) + .45; b = np.maximum(g, o)
        if not k:
            for i in range(len(P) - 1):
                p, r = np.array(P[i]), np.array(P[i + 1]); u = (r - p) / dist(p, r); n = np.array((-u[1], u[0])) * .22; ya, yb, y0 = Y(b[i]) + .45, Y(b[i + 1]) + .45, Y(min(g[i], g[i + 1], o[i], o[i + 1])) - .6
                for s in (1, -1): A, B = (p + n * s, r + n * s); q = [V3(A, y0), V3(B, y0), V3(B, yb), V3(A, ya)]; quad('gwall', *(q if s > 0 else [q[1], q[0], q[3], q[2]]))
                quad('curb', V3(p + n, ya), V3(r + n, yb), V3(r - n, yb), V3(p - n, ya))
            fence(P, 'signglass', 1.75, '#2b2d2e', b + .45 * S, .07)
        else: fence(P, 'wfence', 1.15, '#54402f', b, .13); inn2 = [tuple(np.array(p) + (0, 0)) for p in P]; fence(inn2, 'wire', 2.1, '#4a3b30', b, .08, 2)
def rims():
    ex = LineString(SITE.buffer(-.6).exterior.coords); P = np.array(along(ex, 4)); h = ys(P); E_ = LineString(SITE.exterior.coords); q = [E_.interpolate(E_.project(Point(p))) for p in P]; o = np.array([(2 * c.x - p[0], 2 * c.y - p[1]) for c, p in zip(q, P)]); oh = outer(*(P + (o - P) * 1.6).T) + .45
    skip = np.array([PERI.distance(Point(p)) < 3 for p in P]); low = (h - oh > 1.2) & ~skip; hi = (oh - h > 1.6) & ~skip; i = 0
    while i < len(P) - 1:
        for flag, up in ((low, 0), (hi, 1)):
            if flag[i] and flag[i + 1]:
                j = i
                while j < len(P) - 1 and flag[j + 1]: j += 1
                m = P[i:j + 1]; east = m[:, 0].mean() > -640 and not up; fence([tuple(p) for p in m], 'signglass' if east else 'wfence' if up or m[:, 1].mean() < -300 else 'bfence', 1.7 if east else 1.2, None, oh[i:j + 1] if up else h[i:j + 1]); i = j; break
        i += 1
def rail(q, h, gaps=(), m='bfence', hh=1.15):            # 단 끝 난간(px 꺾은선). gaps: 비우는 자리(px 중심, raw 반지름)
    P = along(LineString(D_(*q)), 3.6); gp = [(D(*g[:2]), g[2]) for g in gaps]; run = []
    for p in P + [None]:
        if p is None or any(dist(p, c) < r for c, r in gp) or not SITE.contains(Point(p)):
            if len(run) > 1: fence(run, m, hh, None, [h] * len(run))
            run = []
        else: run.append(p)
ground(); rims(); perimeter()
rail([(981, 500), (981, 770)], T2, [(981, 530, 5)]); rail([(981, 846), (981, 1200)], T2, [(981, 1118, 6)]); rail([(989, 772), (1290, 771)], T4); rail([(989, 845), (1288, 845)], T3); rail([(692, 650), (692, 1762)], T1 if 0 else T2 + .05, [(692, 1120, 7), (692, 1437, 7), (692, 1783, 8)], 'bfence', .01)
rail([(684, 650), (684, 1762)], T1, [(684, 1120, 7), (684, 1437, 7)]); rail([(979, 1470), (979, 1700)], T2, [], 'bfence')
# ── 문주·주차장 입구 ──
def bx(m, p, r, d, y0, y1, col=None, faces='nsewtb'):   # p→r(raw) 앞면, 안쪽으로 d(raw)만큼 두꺼운 상자
    a, b = np.array(p, float), np.array(r, float); f = Fr(*a, -atan2(b[1] - a[1], b[0] - a[0])); box3(m, f, 0, dist(a, b) / S, -d / S, 0, y0, y1, col, faces)
def portal(a, b, y0, top, h=2.9, lab=None, ext=2.0):     # a→b: 바깥에서 보아 왼→오른(raw). 어두운 굴, 갈비 들보, 높이 제한 막대
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])); y = Y(y0); t = Y(top)
    bx('paint', a - n * 2.6, b - n * 2.6, .5, y - .1, y + h, '#121314'); [bx('paint', p - n * .2, p - n * .2 + u * .4, 2.4, y - .1, y + h, '#26282a') for p in (a, b - u * .4)]
    bx('gdark', a - u * ext, b + u * ext, 3.2, y + h, t + .35); bx('louver', a + u * 1, b - u * 1, .3, y + h + .15, min(y + h + 1.5, t)); bx('paint', a - u * ext + n * .5, b + u * ext + n * .5, 4, t + .35, t + .5, '#3a3a3b')
    for p in (a - u * ext, b): bx('gdark', p, p + u * ext, 3, y - .4, y + h)
    q = [a + n * .5, b + n * .5]; _sign0('inout', *[(X(p[0]), Z(p[1])) for p in q], y + h - .35, y + h + .05, .1); _sign0('height', *[(X(p[0]), Z(p[1])) for p in (a + u * 3 + n * 1.5, b - u * 3 + n * 1.5)], y + h - .75, y + h - .45, .1)
def gatebar(p, u, y, w):                                 # 차단기
    p = np.array(p, float); y = Y(y); cyl('paint', X(p[0]), Z(p[1]), y, y + 1.25, .22, n=8, col='#e7e7e2'); cyl('paint', X(p[0]), Z(p[1]), y, y + .3, .34, n=8, col='#e2b21e'); q = p + np.array(u) * w; bar('paint', V3(p, y + 1.05), V3(q, y + 1.05), .1, '#f0efe9'); [bar('paint', V3(p + np.array(u) * w * k, y + 1.05), V3(p + np.array(u) * w * (k + .1), y + 1.05), .112, '#d2392c') for k in (.2, .5, .8)]
c = D(977, 808); portal((c[0], c[1] + 7.6), (c[0], c[1] - 7.6), GY, T2)
c = D(976, 1446); portal((c[0], c[1] + 6.2), (c[0], c[1] - 6.2), BY_, T2)
_a, _b = D(1176, 1191), D(1212, 1183); portal(_a, _b, 7.6, T3, 2.8, ext=1.2)
g0 = np.array(D(1288, 808)); yg = Y(ST_)                 # 정문 문주: 어두운 돌 들보 + 밝은 기둥
top_ = Y(T4) + 1.9
for s_, w in ((-1, 6), (1, 6)): z0 = g0[1] + s_ * 14.6; bx('gwall', (g0[0] - 1, z0 + 2.6), (g0[0] - 1, z0 - 2.6), 9, yg - 1.5, top_ - 1.5)
bx('gdark', (g0[0], g0[1] + 18.4), (g0[0], g0[1] - 18.4), 11, top_ - 1.5, top_); bx('paint', (g0[0] + .5, g0[1] + 18.8), (g0[0] + .5, g0[1] - 18.8), 12, top_, top_ + .22, '#cfcabd'); bx('gdark', (g0[0] + .2, g0[1] + 19.4), (g0[0] + .2, g0[1] + 17.4), 11, yg - 1.5, top_)
sign('gate', (X(g0[0]), Z(g0[1] - 2)), (X(g0[0]), Z(g0[1] - 15)), top_ - 1.2, top_ - .2, .12)
yc = float(gha(*D(1090, 808))[0]); q = D(1092, 808); gatebar((q[0], q[1] + .5), (0, 1), yc, 6.4); gatebar((q[0], q[1] - .5), (0, -1), yc, 6.4); q = D(1040, 1449); gatebar((q[0], q[1] + .4), (0, 1), float(gha(*q)[0]), 5.4); gatebar((q[0], q[1] - .4), (0, -1), float(gha(*q)[0]), 5.4)
q = D(1070, 770); f = Fr(q[0], q[1] - 3); box3('gdark', f, -5.5, 5.5, -2, 2.6, Y(GY) - .5, Y(T4) + 1.6, None, 'sewt'); box3('paint', f, -6, 6, -2, 3.4, Y(T4) + 1.6, Y(T4) + 1.8, '#3a3a3c', 'nsewtb'); quad('shop1', f(-4.6, 2.66, Y(GY) + .5), f(4.6, 2.66, Y(GY) + .5), f(4.6, 2.66, Y(GY) + 2.2), f(-4.6, 2.66, Y(GY) + 2.2), ((0, 1), (1.6, 1), (1.6, 0), (0, 0))); p0, p1 = f(-4, 2.7, 0), f(4, 2.7, 0); _sign0('office', (p0[0], p0[2]), (p1[0], p1[2]), Y(GY) + 2.3, Y(GY) + 3.0)
fence(along(LineString(D_((1050, 791), (1262, 791))), 4), 'bfence', 1.1, None); fence(along(LineString(D_((1000, 826), (1262, 826))), 4), 'bfence', 1.1, None)
# ── 상가: 단(108동 앞마당)이 길 쪽으로 드러난 벽에 가게를 낸다. 가게마다 앞 보도 높이가 다르다 ──
EX = LineString(SITE.exterior.coords); E0, E1, E2 = [EX.project(Point(D(*p))) for p in ((1300, 846), (1312, 1163), (1212, 1183))]
yy = np.array([[p.x, p.y] for p in (EX.interpolate(v) for v in np.linspace(min(E0, E1), max(E0, E1), 90))]); yy = yy[np.argsort(yy[:, 1])]; FACE = LineString([yy[0], *yy[8:-6:12], yy[-1]]).simplify(.6)      # 북 → 남
EDGE = np.array([[p.x, p.y] for p in (EX.interpolate(v) for v in np.linspace(min(E0, E1), max(E0, E1), 600))])
at = lambda v: np.array(FACE.interpolate(v).coords[0]); FL_ = FACE.length; TOP = Y(T3)
UN = [('book', 11, 2), ('gimbap', 9, 1), ('phill', 9, 0), ('myung', 7.5, 3), ('cu', 14, 2), ('ace', 8.5, 1), ('ones', 8, 0), ('jab', 9, 3), ('isaac', 9, 1), ('first', 9.5, 0), ('xiA', 14, 2), ('SUB', 13, 3)]; k_ = FL_ / sum(u[1] for u in UN); v = 0
def bay(a, b, y0, y1, tex, off=.1):                      # a→b 바깥에서 왼→오른
    a, b = np.array(a), np.array(b); u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])) * off * S; w = dist(a, b) / S; quad(tex, V3(a + n, y0), V3(b + n, y0), V3(b + n, y1), V3(a + n, y1), ((0, 1), (max(1, round(w / 4)), 1), (max(1, round(w / 4)), 0), (0, 0)) if tex.startswith('shop') else None)
print('상가 길이', round(FL_, 1), FACE.coords[0], FACE.coords[-1])
for nm, w, tx in UN:
    n_, s_ = at(v), at(v + w * k_); v += w * k_; a, b = s_, n_          # 동쪽에서 보면 왼쪽이 남쪽
    _u = (b - a) / dist(a, b); _n = np.array((-_u[1], _u[0])); dv = max([float((q - a) @ _n) for q in EDGE if min(a[1], b[1]) - .5 <= q[1] <= max(a[1], b[1]) + .5] + [0]); dv = min(dv, 4); a, b = a + _n * max(0, dv), b + _n * max(0, dv)      # 굽은 자리: 벽에 묻히지 않게 내민다
    ga, gb = [Y(float(outer(p[0] + 2, p[1])[0]) + .45) for p in (a, b)]; base = max(ga, gb) + .12; hs = min(2.7, TOP - base - .75); u = (b - a) / dist(a, b)
    if nm == 'SUB': bay(a, b, min(ga, gb) - .6, TOP + .5, 'subg', .06); bay(a + u * 1.5, a + u * 9, base, base + 2.6, 'shop3', .12); p = a + u * 10.4, b - u * 1.2; _sign0('subad', *[(X(q[0]), Z(q[1])) for q in p], base + .3, base + 2.3, .14); signa('subE', a, b, base + 3.2, 1.15, .14); continue
    if nm == 'phill': bay(a, b, min(ga, gb) - .6, TOP + .1, 'teal', .05)
    bay(a + u * .9, b - u * .9, base, base + hs, f'shop{tx}'); bx('paint', a + np.array((.9, 0)), b + np.array((.9, 0)), .9, base + hs, base + hs + .12, '#2a2b2c'); sh = min(1.1, TOP - base - hs - .25); signa(nm, a, b, base + hs + (TOP - base - hs - sh) / 2 + .05, sh, .14)
    if nm in ('xiA', 'first'): signa({'xiA': 'tel1', 'first': 'tel2'}[nm], a, b, base + hs - .62, .5, .16)
    if nm in ('jab', 'cu'):                             # 실외기
        for i in range(3 if nm == 'jab' else 1): c = a + u * (2 + i * 2.2); f = Fr(c[0] + 1, c[1]); box3('paint', f, -.3, .25, -.55, .45, base + hs - .8, base + hs - .1, '#d9dad8', 'nsewtb')
# 13길 쪽: 써브웨이 옆면 → 여러 가게 → 웰픽마켓
SW = LineString([at(FL_), D(1212, 1183)]); w_ = lambda s: np.array(SW.interpolate(s).coords[0]); L_ = SW.length; print('남쪽 면', round(L_, 1))
def low(p): return Y(float(gha(p[0], p[1] + 2.4)[0]))
sA, sB, sC = L_ * .34, L_ * .5, L_ - 1.6; y1_ = min(low(w_(1)), low(w_(sB))); yB = max(low(w_(sB)), low(w_(sC))) + .05
bay(w_(sA), w_(0), y1_ - .6, TOP + .5, 'subg', .06); bay(w_(sA * .92), w_(sA * .15), low(w_(sA / 2)) + .15, low(w_(sA / 2)) + 2.6, 'shop3', .12); signa('subS', w_(sA), w_(0), low(w_(sA / 2)) + 3.2, 1.1, .14)
bay(w_(sB), w_(sA), y1_ - .6, TOP, 'gdark', .05); bay(w_(sB * .97), w_(sA * 1.03), yB, yB + 2.4, 'shop0', .12); signa('multi', w_(sB), w_(sA), yB + 2.55, 2.4, .14)
bay(w_(sC), w_(sB), y1_ - .6, TOP, 'gdark', .05); bay(w_(sC - .6), w_(sB + .6), yB, yB + 2.6, 'shop2', .12); signa('well', w_(sC), w_(sB), yB + 3.35, 1.75, .16, 99)
d_ = np.array((w_(sB) - w_(sC))); u = d_ / np.hypot(*d_); n = np.array((-u[1], u[0])); A_, B_ = w_(sC - .4), w_(sB + .2); quad('paint', V3(A_ + n * 4.2, yB + 2.75), V3(B_ + n * 4.2, yB + 2.75), V3(B_, yB + 3.25), V3(A_, yB + 3.25), None, '#26272a'); quad('paint', V3(B_ + n * 4.2, yB + 2.74), V3(A_ + n * 4.2, yB + 2.74), V3(A_, yB + 3.24), V3(B_, yB + 3.24), None, '#26272a')
for i in range(5): c = A_ + (B_ - A_) * (i + .5) / 5 + n * 3; f = Fr(*c, -atan2(u[1], u[0])); y = low(c); box3('wood', f, -1, 1, -.5, .5, y, y + .75); [blob(*V3(c + u * j * .8, y + .85), .28, .2, .3, R0.choice(['#d8432f', '#e8a02a', '#6aa23a', '#c9d23a'])) for j in (-1, 0, 1)]
def parasol(p, col='#2f6fc0'):
    y = Y(float(gha(*p)[0])); x, z = X(p[0]), Z(p[1]); cyl('paint', x, z, y, y + 2.5, .05, n=5, col='#d8d8d4', cap=False); cyl('paint', x, z, y + 2.1, y + 2.7, 1.5, .05, 10, col, False); P = [(x + cos(i * pi / 5) * 1.5, y + 2.1, z - sin(i * pi / 5) * 1.5) for i in range(10)]; [tri('paint', P[(i + 1) % 10], P[i], (x, y + 2.35, z), ((0, 0),) * 3, '#e9eef4') for i in range(10)]; cyl('paint', x, z, y + .68, y + .74, .5, n=10, col='#eceae4')
    for a in (.4, 2.5, 4.6): cyl('paint', x + cos(a), z + sin(a), y, y + .42, .22, n=6, col='#3f74b8')
for s in (.3, .52, .74): c = w_(sA * s) + n * 7.4; parasol(c)
c = w_(sB + 2) + n * 9; parasol(c); [bush(*(w_(L_ * k) + n * (12.2 if k < .9 else 9)), 1) for k in np.linspace(.12, .98, 9) if PLAZA.buffer(-1.6).contains(Point(w_(L_ * k) + n * 12.2))]
# ── 엘리베이터 탑 ──
c = D(1156, 1182); f = Fr(*c, radians(14)); yl = Y(float(outer(*D(1168, 1216))[0]) + .45); box3('ltile', f, -2.6, 2.6, -2.8, 2.8, yl - 1, TOP + 4.6); box3('paint', f, -2.8, 2.8, -3, 3, TOP + 4.6, TOP + 4.85, '#4a4a4b', 'nsewtb'); box3('paint', f, -.9, .9, 2.8, 2.86, yl + .1, yl + 2.4, '#2b2f32', 's'); box3('paint', f, -.6, .6, 2.8, 2.86, TOP + 1.8, TOP + 3.4, '#31434d', 's'); box3('paint', f, -.8, .8, -2.86, -2.8, TOP + .05, TOP + 2.3, '#2b2f32', 'n'); box3('paint', f, -1.6, 1.6, 2.8, 4.4, yl + 2.6, yl + 2.75, '#55585a', 'nsewtb')
def srail(a, b, w, h0, h1, m='bfence'):                  # 계단 손잡이
    a, b = np.array(D(*a)), np.array(D(*b)); u = (b - a) / dist(a, b); v = np.array((-u[1], u[0])); k = max(2, round(dist(a, b) / 3))
    for s in (-1, 1): P = [tuple(a + (b - a) * i / k + v * s * w / 2) for i in range(k + 1)]; fence(P, m, 1.0, None, [h0 + (h1 - h0) * i / k for i in range(k + 1)])
srail((1148, 1302), (1108, 1204), 12.6, SS_, T3); srail((1062, 1416), (988, 1413), 4.6, BG_, T2); srail((1032, 1118), (985, 1118), 8.6, T3, T2); srail((1024, 530), (985, 530), 6.6, T4, T2); srail((516, 1140), (461, 1140), 4.6, T1, float(outer(*D(456, 1140))[0]), 'wfence')
p0, p1 = np.array(D(1144, 1292)), np.array(D(1112, 1214)); [box3('gwall', Fr(*(p0 + (p1 - p0) * (i + .5) / 8)), -.7, .7, -1.7, 1.7, Y(SS_ + (T3 - SS_) * i / 8) - .5, Y(SS_ + (T3 - SS_) * (i + 1) / 8) + .5) or [bush(*(p0 + (p1 - p0) * (i + .5) / 8), .1)] for i in range(0)]
strip('wood', LineString(D_((460, 1140), (400, 1138), (342, 1134))), 4.6, .28, 2); L = LineString(D_((460, 1140), (400, 1138), (342, 1134)))
for s in (-2.2, 2.2): P = along(L.parallel_offset(abs(s), 'left' if s < 0 else 'right'), 3); fence(P, 'wfence', 1.0, None, outer(*np.array(P).T) + .4)
# ── 어린이집 앞 울타리, 놀이터, 연못가, 정자, 조형물 ──
_k = LineString(D_((1070, 1478), (1068, 1560), (1058, 1597))).intersection(SITE.buffer(-1.6)); [fence(along(q, 3), 'bfence', 1.1, None) for q in getattr(_k, 'geoms', [_k]) if q.length > 3]; fence(along(LineString(PLAYK.exterior.coords), 3), 'wfence', 1.0, None)
_c = PLAYK.buffer(-2).centroid; slide(_c.x + -1.5, _c.y + 5, 1.2); slide(*D(746, 868), .1); slide(*D(752, 1478), .3); swing(*D(576, 792), 0); slide(*D(1076, 872), 0)
fence(along(LineString(D_((994, 1270), (1030, 1270), (1030, 1352), (994, 1352), (994, 1270))), 4), 'bfence', 2.6, None)
q = [D(998, 1276), D(1026, 1276), D(1026, 1346), D(998, 1346)]; y = Y(T2) + .04; [bar('paint', V3(q[i], y), V3(q[(i + 1) % 4], y), .08, '#f2f2ee') for i in range(4)]; bar('paint', V3(D(998, 1311), y), V3(D(1026, 1311), y), .08, '#f2f2ee')
def pavil(px, py, h=None):                               # 정자
    c = D(px, py); f = Fr(*c); y = YG(*c); [cyl('paint', *f(a, b, 0)[::2], y, y + 2.6, .11, n=6, col='#5a4436', cap=False) for a in (-1.8, 1.8) for b in (-1.8, 1.8)]; T_ = f(0, 0, y + 3.7); Q = [f(a, b, y + 2.55) for a, b in ((-2.6, 2.6), (2.6, 2.6), (2.6, -2.6), (-2.6, -2.6))]
    for i in range(4): tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, '#6a4c3b'); tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, '#54392c')
    box3('wood', f, -1.3, 1.3, -.4, .4, y + .35, y + .45, None, 'nsewtb')
pavil(906, 812); pavil(1010, 1172); pavil(560, 1128)
for i in range(22): a, b = i * 2 * pi / 22, (i + 1) * 2 * pi / 22; c = D(1010, 868); x, z = X(c[0]), Z(c[1]); y = Y(T3) + 1.7; bar('paint', (x + cos(a) * 1.5, y + sin(a) * 1.5, z), (x + cos(b) * 1.5, y + sin(b) * 1.5, z), .42, '#b9b5ac')
# 벚나무·소나무: 동 앞마당과 비탈
av = unary_union([ALLF.buffer(5)] + [r[1].buffer(1.8) for r in REG if r[0] in ('drive', 'side', 'stair', 'ramp', 'play', 'court', 'pond', 'kid', 'plaza', 'ev', 'hole')]); T = []
def plant(poly, n, kinds, gap, s=(.8, 1.1)):
    b = poly.bounds; k = 0; poly = poly.difference(av); shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
I = SITE.buffer(-2.4)
plant(G_((1290, 846), (1240, 846), (1240, 1160), (1290, 1160)).intersection(I), 14, ['pine', 'round'], 7, (.6, .8)); plant(G_((1040, 1220), (1160, 1240), (1090, 1410), (1030, 1410)).intersection(I), 26, ['pine', 'round'], 7, (.7, .95))
plant(SITE.intersection(BX(440, 505, 640, 1850)), 34, ['round', 'round', 'pine', 'maple'], 9, (.8, 1.1)); plant(I.intersection(BX(480, 1000, 440, 620)), 24, ['pine', 'round', 'maple'], 9); plant(I, 170, ['round', 'pine', 'pine', 'ginkgo', 'maple'], 11, (.7, 1.0))
KIN = [p for p in T if 0]
for p in along(LineString(D_((484, 830), (480, 1300), (490, 1736), (690, 1766))), 40) + along(LineString(D_((968, 520), (968, 760))), 36) + along(LineString(D_((968, 860), (968, 1400))), 40) + along(LineString(D_((700, 660), (700, 1780))), 44) + along(LineString(D_((1060, 795), (1250, 795))), 30): 
    if SITE.contains(Point(p)) and not ALLF.buffer(1.5).contains(Point(p)): lamp(*p)
for px, py, a in ((1200, 818, pi), (1150, 798, 0), (1050, 1455, pi)): car(*D(px, py), a)
save(os.path.join(OUTD, 'danji.glb'), 'SingeumhoParkXi'); G.clear()
json.dump(dict(KY=KY, x=D(1018, 1540)[0], z=D(1018, 1540)[1]), open(os.path.join(HERE, 'kid.json'), 'w'))
# ── 간판 모음 ──
SLOT = {}
for k, x, y, z, w, h, nx, nz in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop='정문' if k == 'gate' else '상가', cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'ParkXiSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT))
