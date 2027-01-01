# 공원 땅: 바닥, 계단, 옹벽·담, 연못과 상징 조형물, 놀이터·농구장·배드민턴장, 작은 건물, 살림살이, 나무
from kit import *
# ── 바닥과 계단 ──
CELL = dict(floor=7, lawn=5, grassf=40, track=40, stand=60, conc=8, bld=60, plz=12, mlawn=12, park=10, shr=10, sht=10, sfc=6, cyplz=6, path=3.2, tri=4, brown=5, pond=20, court=20, play=10, tin=20, tfr=20, tplat=20)
PC = []
for n, g, f, m, st in REG:
    if st is not None:
        for i, q in enumerate(slices(g, st['L'], st['n'])):
            h = hp(st['lin'], *st['L'].coords[0]); h1 = hp(st['lin'], *st['L'].coords[-1]); [PC.append((n, w, C(h + (h1 - h) * (i + 1) / st['n']), m)) for w in geoms(q, .05)]
    else: PC.append((n, g, f, m))
for n, g, f, m in PC:
    if n not in ('stand', 'pond'): flat(M, m, g, f, CELL.get(n, 4))
flat(M, 'dirt', POND, C(HPON - 1.1), 6)
shapely.prepare(SITE); EGS = []
for n, g, f, m in PC:
    if n != 'stand': EGS += [(a, b, o, f, n) for a, b, o in edge(g, 4 if n in ('floor', 'lawn') else 3)]
A_, B_, O_ = (np.array([e[i] for e in EGS]) for i in range(3)); T__ = (B_ - A_); T__ /= np.linalg.norm(T__, axis=1, keepdims=True); pa, pb = A_ + O_ * .14 + T__ * .05, B_ + O_ * .14 - T__ * .05; ga, gb = vf(gha, pa), vf(gha, pb); mid = (A_ + B_) / 2; outs = ~shapely.contains_xy(SITE, *(mid + O_ * .14).T); stb = STAND.buffer(.3); shapely.prepare(stb)
for i, (a, b, o, f, n) in enumerate(EGS):
    ha, hb = float(f(*a)[0]), float(f(*b)[0]); da, db = ha - ga[i], hb - gb[i]; mt = 'gran' if max(abs(da), abs(db)) < .9 or n in ('stair', 'shp', 'cyp', 'sht', 'plz') else 'rock'
    if n in ('conc',) or (n != 'track' and shapely.contains_xy(stb, *(mid[i] + O_[i] * .2))): mt = 'conc'
    if max(da, db) > .07: M.quad(mt, V(*a, ha), V(*b, hb), V(*b, min(hb, gb[i]) - .3), V(*a, min(ha, ga[i]) - .3))
    elif outs[i] and min(da, db) < -.1: M.quad(mt, V(*a, ga[i]), V(*b, gb[i]), V(*b, hb - .1), V(*a, ha - .1))
# ── 둘레 보도 밑을 메우는 포장과 회전교차로 가운데 섬 ──
_ap = lambda d: (lambda x, z: nat(x, z) + d); flat(M, 'paverg', APRON, _ap(.39), 5)
for g in geoms(APRON): [M.quad('gran', V(*a, float(nat(*a)[0]) + .39), V(*b, float(nat(*b)[0]) + .39), V(*b, float(nat(*b)[0]) - .2), V(*a, float(nat(*a)[0]) - .2)) for a, b, o in edge(g, 5)]
_rb = float(nat(*RBC)[0]); _or = unary_union([Point(RBC).buffer(r, 24) for r in (RBR + RBW / 2 + 4.0,)]).difference(Point(RBC).buffer(RBR + RBW / 2 + .1, 32)).difference(LOOP).difference(unary_union([r.line.buffer(r.w / 2 + .15) for r in ROADS])); flat(M, 'paverg', _or, _ap(.39), 5); [M.quad('gran', V(*a, float(nat(*a)[0]) + .39), V(*b, float(nat(*b)[0]) + .39), V(*b, float(nat(*b)[0]) - .2), V(*a, float(nat(*a)[0]) - .2)) for g in geoms(_or) for a, b, o in edge(g, 5)]
for r, d, m, c in ((RBR - RBW / 2 - .1, .2, 'paver', '#d8a08c'), (7.6, .55, 'gran', None), (7.0, .6, 'grass', None)): g = Point(RBC).buffer(r, 24); flat(M, m, g, _ap(d), 4, c); [M.quad('gran', V(*a, float(nat(*a)[0]) + d), V(*b, float(nat(*b)[0]) + d), V(*b, float(nat(*b)[0]) - .2), V(*a, float(nat(*a)[0]) - .2)) for a, b, o in edge(g, 4)]
[M.ico(V(RBC[0] + q * cos(t), RBC[1] + q * sin(t), _rb + 1.3), .8, c, i) for i, (t, q, c) in enumerate([(0, 0, '#4f7a34')] + [(k * 1.05, 4.2, ('#c0527e', '#6f9440')[k % 2]) for k in range(6)])]
# ── 찻길 금과 주차 칸 ──
WHT, YEL = '#e9e8e2', '#dba63a'
def dash(L, w, f, col, on=4.5, off=6.): [strip(M, substring(L, d, min(d + on, L.length)), w, f, col) for d in np.arange(3, L.length - 3, on + off)]
dash(PT['주차장 길']['L'], .25, gha, WHT)
L = PT['주차장 길']['L']; BAY = []
for s0, s1, side, ln_ in ((20, 214, 1, 8.2), (44, 196, -1, 7.6)):       # 주차장 길 양쪽의 칸(운동장 쪽은 나란히, 공원 쪽도 나란히)
    for d in np.arange(s0, s1, 8.4 if side < 0 else 4.3):
        c, e = [np.array(L.interpolate(d + q).coords[0]) for q in (0, .5)]; u = U_(e - c); w = np.array((-u[1], u[0])) * side; w = w if (STO.distance(Point(c + w * 5)) < STO.distance(Point(c - w * 5))) == (side > 0) else -w; a, b = c + w * 6.75, c + w * (6.75 + (ln_ if side > 0 else 3.6))
        if SITE.buffer(-2).contains(Point(b)) and not STO.buffer(2.4).contains(Point(b)) and not Point(b).within(TRI.buffer(3)): BAY.append((a, b, u, w, side)); strip(M, [tuple(a), tuple(b)], .2, gha, WHT, .06)
r_ = np.random.RandomState(8); k_ = 0
for (a, b, u, w, s), (a2, b2, *_r) in zip(BAY, BAY[1:]):
    if np.hypot(*(a2 - a)) < 9.5 and r_.rand() < (.5 if s > 0 else .45): k_ += 1; car((a + b2) / 2, w if s > 0 else u, k_)
def bays(a, b, n, d, f=gha, p=.5):                          # 주차 칸 금과 차
    global k_
    a, b = np.array(D(*a)), np.array(D(*b)); d = np.array(d, float) * K
    for i in range(n + 1): q = a + (b - a) * i / n; strip(M, [tuple(q), tuple(q + d)], .2, f, WHT, .05, 9)
    for i in range(n):
        if r_.rand() < p: k_ += 1; car(a + (b - a) * (i + .5) / n + d * .5, d, k_)
bays((1197, 940), (1183, 966), 6, (-7, -3.7)); bays((1201, 941), (1187, 968), 6, (7, 3.7), p=.7); bays((1156, 972), (1190, 990), 8, (-3, 5.6), p=.3); bays((1068, 824), (1086, 808), 5, (4.5, 5), p=.7)
strip(M, N((1170, 966), (1184, 939)), 5.2, gha, '#5f9fca', .04, 4); q = np.array(D(1177, 952))      # 파란 장애인 칸
# ── 연못과 상징 조형물(파란 기둥) ──
flat(M, 'water', POND.buffer(.2), C(HPON + .05), 0); f = Fr(PONC, (0, 1), HPON, M); f.cyl('grand', 0, 0, -.8, .28, 3.5, 3.3, 26, '#77797a'); f.cyl('grand', 0, 0, .28, .42, 2.6, 2.4, 26, '#6c6e70'); n = 20; HB_ = 11.5
for i in range(n):
    t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; z = lambda t: HB_ + .55 * cos(t - .6); P = [(.17 * cos(t), .17 * sin(t), .4) for t in (t1, t0)] + [(.62 * cos(t), .62 * sin(t), z(t)) for t in (t0, t1)]; c = np.array(MS_lin('#2f4fb0')) * (.82 + .3 * cos(t0 - .8)); M.quad('paint', *[f.p(*p) for p in P], col=c); M.tri('paint', [f.p(0, 0, HB_), f.p(*P[3]), f.p(*P[2])], col='#3b5cc0')
for i in range(40): t = r_.uniform(0, 6.28); r = r_.uniform(4.6, 7.0); p = f.xz(r * cos(t) * 1.1, r * sin(t) * .92); POND.contains(Point(p)) and [flat(M, 'paint', Point(p + r_.uniform(-.8, .8, 2)).buffer(.42, 2), C(HPON + .1), 0, ('#5f8a4a', '#6f9a52', '#4f7c46')[i % 3]) for _ in range(2)]
for t in np.linspace(0, 2 * pi, 46)[:-1]: p = PONC + np.array((cos(t) * 16.2, sin(t) * 13.7)); p = shapely.affinity.rotate(Point(p), -8, origin=Point(PONC)); M.box('rock', (X(p.x), Z(p.y)), (cos(t * 3.1), sin(t * 3.1)), r_.uniform(.35, .65), r_.uniform(.3, .5), HPON / S - .4, HPON / S + r_.uniform(.35, .6))
for i in range(60):                                         # 물가 풀
    t = r_.uniform(1.5, 4.9); p = PONC + np.array((cos(t) * r_.uniform(17.5, 21), sin(t) * r_.uniform(14.5, 18))); PATHG = unary_union([P['g'] for P in PT.values()]); (not PATHG.contains(Point(p))) and F_.ico(V(*p, gh(*p) + .4), r_.uniform(.45, .8), ('#8a9a4a', '#6f8a3c', '#a59a54')[i % 3], i, 1.1)
# ── 작은 건물 ──
def building(poly, floors, h, y, wall, roof='roofw', col=None, sign=None, sgi=None, door=True, par=.7):      # 창 난 벽, 지붕, 난간벽
    WL = walls(poly.simplify(.3))
    for i, (c, n_, hw) in enumerate(WL):
        f = Fr(c, n_, y, M); k = max(1, round(hw * 2 / 3.4)); f.face('paint', -hw, hw, 0, -4, 0, col='#a8a49c')
        for j in range(floors): [f.face(wall, -hw + 2 * hw * q / k, -hw + 2 * hw * (q + 1) / k, 0, h * j, h * (j + 1), uv=((0, 1), (1, 1), (1, 0), (0, 0)), col=col) for q in range(k)] if hw > 1.2 else f.face('paint', -hw, hw, 0, h * j, h * (j + 1), col='#c9c5bb')
        f.box('paint', -hw, hw, -.15, .08, h * floors, h * floors + par, '#dcd9d0', 'frltk')
        if i == sgi:
            door and (f.face('dglass', -1.3, 1.3, .05, 0, 2.5), f.box('paint', -1.9, 1.9, 0, 1.3, 2.6, 2.8, '#5a6064')); sign and f.sign(sign, 0, .1, h * floors - .1, .8)
    flat(M, roof, poly.buffer(-.1), C(y + h * floors * S + .1), 0); return WL
def facing(poly, d): WL = walls(poly.simplify(.3)); return int(np.argmax([(n @ U_(d)) * min(hw, 4) for c, n, hw in WL]))
building(SEN, 2, 3.5, HSEN, 'wwin', sign='s_sen', sgi=facing(SEN, (1, 1))); building(WEL, 3, 3.3, HWEL, 'bwin', sgi=facing(WEL, (1, .1))); building(OFF2, 3, 3.4, HOFF, 'wwin', sign='s_dong', sgi=facing(OFF2, (1, .2)))
b_ = PG((1443, 1168), (1475, 1180), (1470, 1190), (1455, 1189)).intersection(SITE.buffer(-2)); b_.area > 60 and building(big(b_), 2, 3.3, hp(base_h, *b_.centroid.coords[0]), 'bwin')
def hut(q, d, w, dp, h, wall, roof, sign=None, rise=1.2):    # 매점·화장실: 맞배 지붕
    f = Fr(q, d, gh(*q), M); f.box('paint', -w, w, -dp, dp, -1.5, h, wall, 'frlk'); f.box('grand', -w - .3, w + .3, -dp - .3, dp + .8, -1.5, .1); e = .55
    for s in (1, -1): q_ = [(-w - e, s * (dp + e), h - .1), (w + e, s * (dp + e), h - .1), (w + e, 0, h + rise), (-w - e, 0, h + rise)]; f.quad(roof, *(q_ if s > 0 else q_[::-1]), uv=((0, 1), (w / 2, 1), (w / 2, 0), (0, 0)) if s > 0 else ((0, 0), (w / 2, 0), (w / 2, 1), (0, 1)))
    for s in (1, -1): M.tri('paint', [f.p(s * w, *z) for z in (((dp, h), (-dp, h), (0, h + rise - .1)) if s > 0 else ((-dp, h), (dp, h), (0, h + rise - .1)))], col=wall)
    f.face('dglass', -w + .6, -w + 2.4, dp + .02, .9, 2.3); f.face('dglass', .2, 1.9, dp + .02, .1, 2.35); sign and f.sign(sign, -.4, dp + .06, h - .35, .6); return f
f = hut(np.array(D(1551, 768)), (-1, .1), 5.2, 3.2, 3.0, '#9a6f50', 'roofb', 's_shop'); hut(np.array(D(1447, 492)), (.1, 1), 4.2, 2.6, 2.8, '#cbbfa8', 'roofb', 's_wc', 1.0); hut(np.array(D(1290, 596)), (-.2, 1), 3.8, 2.5, 2.8, '#cbbfa8', 'roofb', 's_wc', 1.0)
f = Fr(D(1372, 800), (-.6, .8), gh(*D(1372, 800)), M); f.box('paint', -1.5, 1.5, -1.1, 1.1, -.3, 2.5, '#7f93a8'); f.face('dglass', -1.1, .3, 1.12, 1.0, 2.0); f.box('paint', -1.8, 1.8, -1.4, 1.5, 2.5, 2.65, '#5f6f80')      # 의열사 앞 안내소
# ── 운동 시설 ──
for cr, h in ((CRT1, -14.2), (CRT2, -14.9)):
    c = np.array(cr.exterior.coords)[:4]; e = [c[(i + 1) % 4] - c[i] for i in range(4)]; i = int(np.argmax([np.hypot(*v) for v in e[:2]])); u = U_(e[i]); o = np.array(cr.centroid.coords[0]); hl, hw = np.hypot(*e[i]) / 2, np.hypot(*e[1 - i]) / 2; w = np.array((-u[1], u[0])); q = lambda a, b: tuple(o + u * a + w * b); fc = C(h)
    for Q in ([(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw), (-hl, -hw)], [(0, -hw), (0, hw)], [(-hl, -3.6), (-hl + 9, -2.8), (-hl + 9, 2.8), (-hl, 3.6)], [(hl, -3.6), (hl - 9, -2.8), (hl - 9, 2.8), (hl, 3.6)]): [strip(M, [q(*a), q(*b)], .2, fc, '#f1f2ee', .07, 30) for a, b in zip(Q, Q[1:])]
    for s in (-1, 1): g = Fr(q(s * (hl + .2), 0), -u * s, h, M); g.bar('paint', (0, -.6, 0), (0, -.6, 3.2), .09, '#3b5f8a', 6); g.bar('paint', (0, -.6, 3.1), (0, .5, 3.3), .06, '#3b5f8a', 4); g.box('paint', -.9, .9, .5, .56, 2.9, 3.95, '#f3f5f6'); g.box('paint', -.3, .3, .565, .575, 3.02, 3.45, '#c8402e', 'f'); R_ = [(.23 * cos(t), .85 + .23 * sin(t), 3.05) for t in np.linspace(0, 2 * pi, 11)]; [g.bar('paint', a, b, .018, '#e0602c', 4) for a, b in zip(R_, R_[1:])]
netw(M, LineString(list(CRT1.buffer(1.4, join_style=2).exterior.coords)[1:4]), 3.5)
for cr in (BADM, BAD2):
    o = np.array(cr.centroid.coords[0]); h = gh(*o); b = np.array(cr.minimum_rotated_rectangle.exterior.coords); e = b[1:3] - b[:2]; u = U_(e[int(np.argmax([np.hypot(*v) for v in e]))]); w = np.array((-u[1], u[0]))
    for s in (-1, 1):
        q = lambda a, z: tuple(o + u * (a * S + s * 13.5) + w * z * S); 
        if not cr.buffer(2).contains(Polygon([q(-6.7, -3), q(6.7, -3), q(6.7, 3), q(-6.7, 3)])) and cr is BAD2 and s > 0: continue
        flat(M, 'courtg', Polygon([q(-6.9, -3.2), q(6.9, -3.2), q(6.9, 3.2), q(-6.9, 3.2)]), C(h + .07), 0); [strip(M, [q(*a), q(*b_)], .13, C(h + .07), '#f1f2ee', .03, 30) for a, b_ in (((-6.7, -3), (6.7, -3)), ((-6.7, 3), (6.7, 3)), ((-6.7, -3), (-6.7, 3)), ((6.7, -3), (6.7, 3)), ((-2, -3), (-2, 3)), ((2, -3), (2, 3)), ((-6.7, 0), (-2, 0)), ((2, 0), (6.7, 0)))]; [M.bar('paint', V(*q(0, z), h), V(*q(0, z), h + 1.6 * S), .035, '#3a4a54', 4) for z in (-3.1, 3.1)]; M.quad('net', V(*q(0, -3.1), h + .8 * S), V(*q(0, 3.1), h + .8 * S), V(*q(0, 3.1), h + 1.55 * S), V(*q(0, -3.1), h + 1.55 * S), uv=((0, 1), (6, 1), (6, 0), (0, 0)))
# 놀이터: 미끄럼틀 탑 둘, 그네, 시소, 흔들 말
f = Fr(D(1704, 829), (-1, .2), HPLAY, M); C1, C2, C3, C4 = '#d8503a', '#e8b53a', '#3f86b8', '#4f9a5a'
def tower_(f, h, c, rc):
    [f.cyl('paint', a, b, -.2, h + 2.1, .07, n=6, col=c) for a in (-.8, .8) for b in (-.8, .8)]; f.box('paint', -.85, .85, -.85, .85, h - .08, h, '#b98a4e'); [f.box('paint', s * .83 - .03, s * .83 + .03, -.8, .8, h + .1, h + .8, C2) for s in (-1, 1)]; [M.tri('paint', [f.p(0, 0, h + 3.1), f.p(*a, h + 2.05), f.p(*b, h + 2.05)], col=rc) for a, b in zip([(-1.1, 1.1), (1.1, 1.1), (1.1, -1.1), (-1.1, -1.1)], [(1.1, 1.1), (1.1, -1.1), (-1.1, -1.1), (-1.1, 1.1)])]
def slide(f, h, L_, c):
    f.quad('paint', (-.3, L_, .25), (.3, L_, .25), (.3, .85, h), (-.3, .85, h), col=c); [f.quad('paint', (s * .32, L_, .25), (s * .32, .85, h), (s * .32, .85, h + .3), (s * .32, L_, .55), col=c) for s in (-1, 1)]; f.box('paint', -.3, .3, L_, L_ + .6, .2, .25, c)
tower_(f, 1.6, C3, C1); slide(f, 1.6, 3.9, C2); g = f.at(3.6, -.2); tower_(g, 1.2, C4, C3); slide(g, 1.2, 3.2, C1); f.box('paint', .8, 2.8, -.4, .2, 1.3, 1.36, '#b98a4e'); [f.bar('paint', (.8, b, 2.1), (2.8, b, 1.9), .03, C3, 4) for b in (-.4, .2)]; [f.box('paint', -.35, .35, -1.0 - .3 * i, -.75 - .3 * i, 1.35 - .3 * i, 1.42 - .3 * i, C4) for i in range(5)]
f = Fr(D(1689, 808), (.9, .4), HPLAY, M); [f.bar('paint', (a, b, 0), (a, 0, 2.5), .05, C3, 5) for a in (-2.6, 2.6) for b in (-.9, .9)]; f.bar('paint', (-2.6, 0, 2.5), (2.6, 0, 2.5), .06, C3, 6)
for a in (-1.3, 1.3): [f.bar('paint', (a + s * .25, 0, 2.5), (a + s * .25, .12, .55), .015, '#8a9094', 3) for s in (-1, 1)]; f.box('paint', a - .3, a + .3, 0, .24, .5, .55, '#2f3336')
f = Fr(D(1683, 826), (.3, 1), HPLAY, M); f.quad('paint', (-2, .15, .35), (2, .15, .95), (2, -.15, .95), (-2, -.15, .35), col=C1); f.cyl('paint', 0, 0, 0, .6, .12, n=8, col=C3)
def gym(q, d):                                              # 야외 운동기구 셋
    f = Fr(q, d, gh(*q), M)
    for i, c in enumerate(('#3f86a8', '#e0913a', '#4f9a7a')): a = (i - 1) * 2.4; f.cyl('paint', a, 0, -.1, 1.7, .06, n=6, col='#8d969a'); f.bar('paint', (a - .5, 0, 1.35), (a + .5, 0, 1.35), .04, c, 5); [(f.bar('paint', (a + s * .3, 0, 1.0), (a + s * .3, .25, .3), .03, c, 4), f.box('paint', a + s * .3 - .09, a + s * .3 + .09, .1, .45, .26, .31, c)) for s in (-1, 1)]
gym(np.array(D(1609, 773)), (1, 0)); gym(np.array(D(1448, 655)), (0, 1)); gym(np.array(D(1290, 625)), (0, 1)); gym(np.array(D(1018, 918)), (-1, 0)); gym(np.array(D(1610, 520)), (-.3, 1))
# ── 안쪽 갈림 마당의 화단, 정자 둘 ──
c = np.array(RIS); M.ico(V(*c, hp(TRH, *c) + 2.2), 1.9, '#3f6a38', 3, .9); [M.ico(V(*(c + np.array((cos(t), sin(t))) * 3.6), hp(TRH, *c) + .9), .55, x, i) for i, (t, x) in enumerate(zip(np.linspace(0, 6.28, 9)[:-1], ('#c8588a', '#6f9440') * 4))]
def pavilion(q, r=2.6):
    f = Fr(q, (0, 1), gh(*q), M); f.cyl('gran', 0, 0, -1, .3, r + .4, n=6, col='#cfcabd'); A = np.linspace(0, 2 * pi, 7); P = lambda t, r, y: (r * cos(t), r * sin(t), y)
    for t0, t1 in zip(A, A[1:]): f.cyl('paint', r * cos(t0), r * sin(t0), .3, 2.9, .12, n=8, col='#7d4a30'); f.bar('paint', P(t0, r, 2.8), P(t1, r, 2.8), .1, '#4f7a66', 4); M.tri('giwa', [f.p(*P(t1, r + 1.1, 2.75)), f.p(*P(t0, r + 1.1, 2.75)), f.p(0, 0, 4.5)], uv=[(1.4, 1.4), (0, 1.4), (.7, 0)]); M.tri('paint', [f.p(*P(t0, r + 1.1, 2.7)), f.p(*P(t1, r + 1.1, 2.7)), f.p(0, 0, 4.1)], col='#8c5a40')
    f.cyl('paint', 0, 0, 4.4, 4.9, .2, .08, 8, '#4c4e52')
    for t0, t1 in list(zip(A, A[1:]))[1:]: m = lambda t, q=.86: P(t, r * q, .72); f.quad('wood', P(t0, r * .96, .74), P(t1, r * .96, .74), P(t1, r * .8, .74), P(t0, r * .8, .74)); f.bar('paint', P(t0, r, 1.15), P(t1, r, 1.15), .05, '#7d4a30', 4)
pavilion(np.array(D(1543, 800))); pavilion(np.array(D(1400, 612))); pavilion(np.array(D(1590, 545)))
# ── 안내판·의자·가로등 ──
board(D(1521, 916), (.9, .5), 's_map', 2.4, 2.02, .75); board(D(1306, 781), (.2, 1), 's_map', 2.4, 2.02, .75); board(D(1522, 484), (0, -1), 's_map', 2.0, 1.68, .8); board(D(1697, 776), (1, .5), 's_map', 2.0, 1.68, .8)
for n, st, off in (('둘레 산책로', 42, 3.6), ('북쪽 숲길', 34, 3.6), ('가운데 길', 26, 4.2), ('연못 길', 24, 4.2), ('주차장 길', 40, 9.6), ('기념관 길', 32, 6.0), ('노인회 길', 34, 5.2), ('백범 묘 길', 36, 4.2), ('삼의사 뒷길', 44, 3.2), ('동서 숲길', 38, 3.2), ('위령탑 길', 44, 3.2), ('복지관 길', 46, 4.4), ('운동장 서쪽 길', 42, 4.6), ('임정요인 묘 길', 40, 3.6)):
    l = PT[n]['L']
    for i, d in enumerate(np.arange(st * .5, l.length - 4, st)): c, e = [np.array(l.interpolate(d + q).coords[0]) for q in (0, .5)]; w = np.array((-(e - c)[1], (e - c)[0])); q = c + U_(w) * off * (1 if i % 2 else -1); SITE.buffer(-1.5).contains(Point(q)) and not STO.buffer(1.5).contains(Point(q)) and not any(P['g'].buffer(.5).contains(Point(q)) for P in PT.values()) and lamp(q)
for q, d in (((1516, 752), (1, 0)), ((1516, 760), (1, 0)), ((1532, 752), (-1, 0)), ((1486, 797), (.3, 1)), ((1507, 797), (-.4, 1)), ((1512, 824), (-1, -.5)), ((1537, 872), (-1, 0)), ((1536, 882), (-1, 0)), ((1500, 890), (1, -.3)), ((1352, 768), (-.8, .5)), ((1603, 775), (1, 0)), ((1612, 782), (-1, .1)), ((1700, 808), (-.8, .5)), ((1680, 820), (.6, .6)), ((1690, 768), (-.9, .4)), ((1337, 822), (-.3, -1)), ((1262, 822), (-.9, .2)), ((1250, 838), (-.9, .2)), ((1213, 915), (1, .5)), ((1520, 540), (1, 0)), ((1535, 590), (-1, 0)), ((1362, 672), (1, 0)), ((1180, 606), (.5, 1)), ((1060, 680), (.6, .7)), ((1640, 560), (-1, 0)), ((1000, 935), (0, 1))): bench(D(*q), d)
# ── 둘레 담 ── 효창원로 쪽은 돌담, 나머지는 쇠 울타리. 길이 나가는 곳은 비운다
RING_ = SITE.buffer(-2.2).exterior; gaps = unary_union([P['L'].buffer(P['w'] / 2 + 1.6, cap_style=2) for P in PT.values()] + [Point(P['L'].coords[i]).buffer(P['w'] / 2 + 3.4) for P in PT.values() for i in (0, -1)] + [STO.buffer(5), Point(JP).buffer(34), PG((1420, 1150), (1560, 1150), (1560, 1240), (1420, 1240)), box(D(1180, 0)[0], D(0, 1005)[1], D(1262, 0)[0], D(0, 1040)[1])])
EAST_ = unary_union([R_E1.line.buffer(22), R_E2.line.buffer(22)])
for s in geoms_l(shapely.line_merge(RING_.difference(gaps)) if RING_.difference(gaps).geom_type != 'LineString' else RING_.difference(gaps)):
    for e, k in ((s.intersection(EAST_), 1), (s.difference(EAST_), 0)):
        for l in geoms_l(shapely.line_merge(e) if e.geom_type == 'MultiLineString' else e):
            if l.length > 5: dolwall(M, l, 1.35, .4) if k else rail(M, l, 1.25, None, '#3b4038', 5.2)
# ── 나무 ── 시야를 가리지 않게: 길·건물·묘역 둘레는 비우고 9m 넘게 띄운다
KEEP = unary_union([STO.buffer(7), STW.buffer(6), MUS.buffer(7), MUH.buffer(6), MGAL.buffer(6), MSTR.buffer(6), MPLZ.buffer(3), MLWN, MPRK.buffer(3.5), SHR.buffer(3.4), SFC.buffer(3), SHGP.buffer(5), CYP.buffer(3), CYGP.buffer(7), TLAWN, POND.buffer(5), BROWN.buffer(3), CRT1.buffer(5), CRT2.buffer(4), PLAY.buffer(3), BADM.buffer(3.5), BAD2.buffer(3.5), SAND.buffer(3), SEN.buffer(6), SENY.buffer(2), WEL.buffer(6), OFF2.buffer(7), b_.buffer(5), TRI.buffer(4), Point(LEE).buffer(19), rect(LEE, LEF, 0, 22, 7), Point(WON).buffer(14), rect(WON, WOF, 0, 26, 9), Point(BAN).buffer(14), rect(BAN, BAF, 0, 20, 10), *[Point(D(*q)).buffer(8) for q in ((1551, 768), (1447, 492), (1290, 596), (1543, 800), (1400, 612), (1590, 545), (1372, 800), (1609, 773), (1448, 655), (1290, 625), (1018, 918), (1610, 520), (1540, 989))], *[Point(q).buffer(6) for q in TOWERS], *[P['g'].buffer(2.6) for P in PT.values()], *[s['g'].buffer(3) for s in STRS], L_le.buffer(6), PG((1228, 845), (1262, 862), (1300, 885), (1268, 945), (1240, 912), (1200, 898)), PG((1262, 838), (1290, 795), (1300, 815), (1280, 850)), *[rect(t.c, t.f, 0, 34, 9) for t in TOMBS.values()], rect(SHC, SHF, 0, 52, 11), rect(CYG, CYF, 0, 30, 8), PG((1556, 960), (1520, 1000), (1540, 1010), (1560, 1000)), PG((1204, 1000), (1230, 1000), (1236, 1040), (1204, 1040))])
fre = SITE.buffer(-4).difference(KEEP); shapely.prepare(fre); b = SITE.bounds; rnd = np.random.RandomState(33); CAND = np.stack([rnd.uniform(b[0], b[2], 40000), rnd.uniform(b[1], b[3], 40000)], 1); CAND = CAND[shapely.contains_xy(fre, *CAND.T)]; grid = {}; TR = []
open_ = LAWNS; shapely.prepare(open_); pin = unary_union([TLAWN.buffer(26), SHR.buffer(20), Point(LEE).buffer(40)]); shapely.prepare(pin)
for p in CAND:
    ok = shapely.contains_xy(open_, *p); gap = 21. if ok else 17.5; k0 = (int(p[0] // 22), int(p[1] // 22)); nb = [q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in grid.get((k0[0] + i, k0[1] + j), [])]
    if all(np.hypot(*(p - q)) > gap for q in nb): grid.setdefault(k0, []).append(p); TR.append(p)
CL = ('#5f8a3c', '#6c9442', '#507a38', '#7d9a45', '#587f3e'); cnt = [0, 0]
for i, p in enumerate(TR):
    k0 = .85 + .4 * rnd.rand(); q = rnd.rand()
    if q < (.78 if shapely.contains_xy(pin, *p) else .22): pine(*p, k0, i); cnt[0] += 1
    else: leaf(*p, k0, '#b5683a' if rnd.rand() < .035 else CL[rnd.randint(5)], i); cnt[1] += 1
print('나무', len(TR), '소나무', cnt[0], '활엽수', cnt[1])
bs = unary_union([Point(LEE).buffer(17).difference(Point(LEE).buffer(13.5)), SFC.buffer(5).difference(SFC.buffer(1.5)), TRI.buffer(5).difference(TRI.buffer(1.5)), CYP.buffer(5).difference(CYP.buffer(1.5)), MPLZ.buffer(5).difference(MPLZ.buffer(1.5))]).intersection(SITE.buffer(-3)).difference(unary_union([P['g'].buffer(1.4) for P in PT.values()] + [s['g'].buffer(2.4) for s in STRS] + [SHR, TRI.buffer(1), SFC.buffer(1), MUS.buffer(2), MSTR.buffer(2), MPLZ, STO.buffer(3), STW.buffer(3), CYGP.buffer(2), rect(LEE, LEF, 0, 22, 6)])); shapely.prepare(bs); bb = bs.bounds; n = 0
while n < 170:
    p = (rnd.uniform(bb[0], bb[2]), rnd.uniform(bb[1], bb[3]))
    if shapely.contains_xy(bs, *p): n += 1; F_.ico(V(*p, gh(*p) + .5), .55 + .55 * rnd.rand(), ('#4f7a34', '#6d7f38', '#c0527e', '#5c8238', '#4a7038')[rnd.randint(5)], n, .72)
