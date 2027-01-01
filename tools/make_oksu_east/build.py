# 땅·옹벽·주택가·절·상가·문주·간판 GLB 만들기 — python3 build.py 출력폴더 (동은 tower.py가 먼저)
import sys, os, struct
OUTD = sys.argv[1]; sys.argv = sys.argv[:1]
from tower import *
import btex, layout as LY, shapely.ops
from ground import _lw
TX.clear(); _t, _c = btex.site_tex(); SITE_T = _t; CELL.update(_c); HT = btex.house_tex(); ALLT = {**HT, **SITE_T}; TX.update(ALLT); MASK.update(('bfence', 'gfence', 'rail'))
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _sign0 = sign; SQ = []
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    d = np.array(p1, float) - np.array(p0, float); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1])])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
ZU = unary_union([UB, PL((880, 950), (1160, 950), (1260, 1030), (1160, 1140), (1130, 1400), (860, 1400))]); ZP = Polygon([E(1130, 1400), E(1160, 1140), E(1260, 1080), E(1600, 1040), E(1600, 1400)]); ZH2 = Polygon([E(1180, 290), E(1500, 290), E(1500, 850), E(1400, 860), E(1340, 870), E(1180, 480)]); [shapely.prepare(g) for g in (ZU, ZP, ZH2)]
def wm(p):                                              # 옹벽 무늬: 어울림 짙은 돌판, 풍림 자연석·담쟁이, 현대 아래쪽 막돌·위쪽 흰 콘크리트, 절·주택가 벽돌
    q = Point(p)
    if ZU.contains(q): return 'wdark'
    if ZP.contains(q): return 'wivy' if LY._D.distance(q) < 30 or LY._K.distance(q) < 24 else 'wnat'
    z = zone(p); return ('wconc' if ZH2.contains(q) else 'wrub') if z == 2 else 'wbrk' if P_(*p)[1] > 380 else 'wnat'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('ring', 'stair', 'pond', 'play', 'pod', 'pcourt')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')])
from collections import OrderedDict

exec(open(os.path.join(HERE, 'houses.py'), encoding='utf8').read())
FRONT = unary_union([ROADL] + [r[1] for r in REG if r[0] == 'yard'])
R0.seed(11); REGA = list(REG); SHP = []
def zpart(i):
    Zg = {1: ZN1, 3: ZN3}.get(i) or BIG.buffer(5).difference(unary_union([ZN1, ZN3])); Zg = Zg if i != 3 else Zg.difference(ZN1); o = []
    for n, g, f, m in REGA: o += [(n, q, f, m) for q in geoms(g.intersection(Zg), .3)]
    return o
STG = [(np.array(p), w / 2 + 1.6) for a, b, w, h0, h1_ in STL for p in (a, b, (np.array(a) + b) / 2)]
MOUTH = [(np.array(r.line.coords[i]), 9) for r in ROADS for i in (0, -1)] + [(np.array(GTL.coords[0]), 13), (np.array(E(1000, 1330)), 60), (np.array(E(790, 922)), 13), (np.array(E(1040, 795)), 36), (np.array(E(786, 966)), 7), (np.array(E(780, 225)), 9), (np.array(E(800, 290)), 9), (np.array(E(838, 400)), 9)]
def rims(Zg):                                            # 밖이 1.2 넘게 낮은 부지 둘레에 난간
    for g in BLOCKS:
        q0 = max(geoms(g.buffer(-.55, join_style=2)), key=lambda v: v.area); ex = LineString(g.exterior.coords); P = np.array(along(LineString(q0.exterior.coords), 3.6)); h = ys(P); q = [ex.interpolate(ex.project(Point(p))) for p in P]; o = np.array([(2 * c.x - p[0], 2 * c.y - p[1]) for c, p in zip(q, P)]); oh = outer(*(P + (o - P) * 1.6).T) + .45
        ok = np.array([Zg(p) and not any(dist(p, c) < r for c, r in STG + MOUTH) for p in P]) & (h - oh > 1.2); i = 0
        while i < len(P) - 1:
            if ok[i] and ok[i + 1]:
                j = i
                while j < len(P) - 1 and ok[j + 1] and j - i < 7: j += 1
                fence([tuple(p) for p in P[i:j + 1]], 'gfence' if ZP.contains(Point(P[i])) or ZU.contains(Point(P[i])) else 'bfence', 1.1, '#8a928e', h[i:j + 1]); i = j
            else: i += 1
def inner_rail(poly, m='bfence', gaps=(), dh=1.3):       # 단 가장자리 난간(바깥이 낮은 쪽만)
    for g in geoms(poly):
        P = np.array(along(LineString(max(geoms(g.buffer(-.45, join_style=2)), key=lambda q: q.area).exterior.coords), 3)); O_ = np.array(along(LineString(g.buffer(.9, join_style=2).exterior.coords), 3)); h = ys(P); ex = LineString(g.exterior.coords); o = np.array([(lambda c: (2.6 * c.x - 1.6 * p[0], 2.6 * c.y - 1.6 * p[1]))(ex.interpolate(ex.project(Point(p)))) for p in P]); oh = gha(*o.T); ok = (h - oh > dh) & np.array([not any(dist(p, c) < r for c, r in gaps) for p in P])
        for i in range(len(P) - 1):
            if ok[i] and ok[i + 1]: fence([tuple(P[i]), tuple(P[i + 1])], m, 1.05, '#7d8a84', h[i:i + 2])
T_ALL = []; TR = unary_union([ALLF.buffer(3.4), HF.buffer(3), GTL.buffer(7)] + [r.buf(1.2) for r in ROADS] + [r[1] for r in REG if r[0] not in ('lawn', 'pod')] + [Point(E(*p)).buffer(6) for p in ((1092, 1230), (1150, 1322), (800, 918))]).buffer(.8)
def plant(poly, n, kinds, gap=14, s=(.8, 1.1)):          # 나무 규칙: 나무끼리 실제 약 9m
    poly = poly.difference(TR)
    if poly.is_empty: return
    shapely.prepare(poly); b = poly.bounds; k = 0
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T_ALL): continue
        T_ALL.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
def rock(p, r, y=None): y = Y(gh(*p)) if y is None else y; blob(X(p[0]), y + r * .2, Z(p[1]), r * R0.uniform(.9, 1.3), r * R0.uniform(.5, .9), r * R0.uniform(.8, 1.2), R0.choice(['#b9b2a2', '#a8a294', '#c4bdae', '#98928a']))
def stallrow(a, b, side, n_car=.45):                     # 주차 칸 줄(px)
    a, b = np.array(E(*a), float), np.array(E(*b), float); u = norm(b - a); v = np.array((-u[1], u[0])) * side; w, l = 2.5 * S, 5 * S
    for i in range(int(dist(a, b) // w)):
        q = [a + u * i * w, a + u * (i + 1) * w, a + u * (i + 1) * w + v * l, a + u * i * w + v * l]
        if ALLF.buffer(.8).intersects(Polygon(q)) or not LOTS.contains(Polygon(q).buffer(-.3)): continue
        Q = [V3(t, Y(h) + .05) for t, h in zip(q, ys(q))]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0: Q, uv = Q[::-1], uv[::-1]
        quad('park', *Q, uv)
        if R0.random() < n_car: c = (q[0] + q[2]) / 2; car(c[0], c[1], atan2(v[1], v[0]) + (pi if R0.random() < .5 else 0))
LOTS = unary_union([r[1] for r in REG if r[0] in ('lot', 'yard')]).buffer(.3); shapely.prepare(LOTS)
def bench(p, a=0): f = Fr(*E(*p), a); y = YG(*E(*p)); box3('wood', f, -.9, .9, -.25, .25, y + .4, y + .47, None, 'nsewtb'); [box3('paint', f, x - .05, x + .05, -.22, .22, y, y + .4, '#3b3d3f') for x in (-.7, .7)]; box3('wood', f, -.9, .9, -.3, -.25, y + .6, y + .9, None, 'nsewtb')
def shift(path, p0):                                     # 장소 원점을 p0(raw)로 옮긴다: 뿌리 노드만 민다
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); J['nodes'][0]['translation'] = [(OX - p0[0]) / S, 0, (OZ - p0[1]) / S]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(r)) + struct.pack('<I4s', len(j), b'JSON') + j + r)
def out(nm, root, p0): TX.clear(); TX.update({m: ALLT[m] for m in G if m in ALLT}); f = os.path.join(OUTD, nm + '.glb'); save(f, root); shift(f, p0); G.clear(); TX.update(ALLT)
G.clear()
# ════ 땅 1: 주택가·미타사·동인샤인빌 ════
REG = zpart(1); ground(); rims(lambda p: zone(p) == 1); REG = REGA
stallrow((790, 236), (880, 272), 1, .6); stallrow((846, 284), (884, 300), 1, .5); stallrow((852, 262), (910, 286), 1, .4)
for a, b, m, h in (((822, 372), (844, 412), 'mural', 2.0), ((824, 400), (812, 430), 'mural', 2.0), ((806, 450), (790, 482), 'wbrk', 1.7), ((786, 492), (760, 536), 'mural', 1.9), ((760, 540), (752, 560), 'mural', 1.9), ((742, 600), (742, 664), 'wbrk', 1.6)):      # 골목 담
    l = LineString([E(*a), E(*b)]); P = [p for p in along(l, 3) if not ROADL.buffer(4.6).contains(Point(p)) and SITE.contains(Point(p))]
    for p, q in zip(P, P[1:]): y0, y1 = Y(gh(*p)), Y(gh(*q)); w = dist(p, q) / S; s = l.project(Point(p)) / S; t = TX[m][1]; [quad(m, V3(a_, ya - .6), V3(b_, yb - .6), V3(b_, yb + h), V3(a_, ya + h), ((s / t[0], 1), ((s + w) / t[0], 1), ((s + w) / t[0], 0), (s / t[0], 0))) for a_, b_, ya, yb in ((p, q, y0, y1), (q, p, y1, y0))]
def wall2(P, h, m='wbrk', cp='#50565c'):                 # 기와 얹은 담(px)
    P = along(LN(*P), 3); u_ = 0
    for p, q in zip(P, P[1:]):
        d = np.array(q) - p; L = float(np.hypot(*d)); n = np.array((-d[1], d[0])) / L * .28; y0, y1 = Y(gh(*p)), Y(gh(*q)); t = TX[m][1]; p_, q_ = np.array(p), np.array(q)
        for s, a_, b_, ya, yb in ((1, p_, q_, y0, y1), (-1, q_, p_, y1, y0)): quad(m, V3(a_ + n * s * s, ya - .7) if s > 0 else V3(a_ - n, ya - .7), V3(b_ + n, yb - .7) if s > 0 else V3(b_ - n, yb - .7), V3(b_ + n, yb + h) if s > 0 else V3(b_ - n, yb + h), V3(a_ + n, ya + h) if s > 0 else V3(a_ - n, ya + h), ((u_ / t[0], 1), ((u_ + L / S) / t[0], 1), ((u_ + L / S) / t[0], 0), (u_ / t[0], 0))); quad('paint', V3(a_ + n * 2.2 * s, ya + h - .05), V3(b_ + n * 2.2 * s, yb + h - .05), V3(b_, yb + h + .32), V3(a_, ya + h + .32), None, cp)
        u_ += L / S
wall2([(838, 742), (866, 660)], 1.5); wall2([(898, 604), (910, 566), (908, 524)], 1.9); wall2([(922, 610), (926, 560), (924, 526)], 1.9); wall2([(886, 622), (868, 648)], 1.6); wall2([(744, 766), (752, 838)], 1.2)
T_ALL = []; kx, kz = E(826, 652)
for p, s in (((826, 650), 2.3), ((782, 808), 1.7), ((800, 905), 1.3)): tree(*E(*p), 'round', s); T_ALL.append(E(*p))      # 미타사 마당 큰 느티나무
for p, a in (((783, 858), .2), ((784, 874), .2)): car(*E(*p), a + pi / 2, '#e9b92a')      # 유치원 노란 버스 자리
for p in ((848, 700), (852, 716), (862, 612)): car(*E(*p), .2)
slide(*E(764, 782), .2, '#3f78b4', '#e07a2c'); slide(*E(905, 306), .4)
for p in ((770, 690),): pass
_z1 = ZN1.intersection(SITE.buffer(-2)); plant(_z1.intersection(PL((955, 200), (1010, 290), (1010, 560), (960, 420), (900, 380), (890, 330))), 34, ['round', 'pine', 'round', 'ginkgo']); plant(_z1, 40, ['round', 'round', 'pine', 'maple', 'ginkgo'], 14, (.6, .9))
for g in (HF.buffer(3.2).exterior if HF.geom_type == 'Polygon' else None,): pass
for d in list(HOUSE.values()) + list(HANOK.values()):
    for p in along(LineString(d['g'].buffer(2.3).exterior.coords), 9): (R0.random() < .35 and not TR.difference(HF.buffer(3.9)).contains(Point(p)) and SITE.buffer(-1).contains(Point(p))) and bush(*p, R0.uniform(.4, .8))
for p in ((790, 690), (806, 850), (806, 742), (870, 620)): lamp(*E(*p))
out('land1', 'OksuVillageLand', LY.D1)
# ════ 땅 2: 옥수현대 ════
REG = zpart(2); ground(); rims(lambda p: zone(p) == 2); REG = REGA
inner_rail(LOT6, gaps=[(np.array(E(1040, 795)), 34), (np.array(E(1105, 800)), 8)]); [inner_rail(DONG[k]['ft'].buffer(5, join_style=2)) for k in ('H102', 'H101')]
for a, b, s in (((1218, 474), (1360, 530), 1), ((1222, 512), (1352, 562), 1), ((1222, 512), (1352, 562), -1), ((1214, 560), (1340, 610), 1), ((1212, 742), (1292, 776), 1), ((1196, 776), (1290, 812), 1), ((1196, 776), (1290, 812), -1)): stallrow(a, b, s, .6)
stallrow((968, 766), (1092, 812), -1, .7); stallrow((932, 866), (1058, 912), 1, .5); stallrow((1136, 904), (1200, 934), -1, .5)
for d0, d1, s in ((250, 300, 1), (305, 470, 1), (305, 470, -1), (135, 235, -1)):      # 단지길 옆 주차
    l = R_H2.line.parallel_offset(6.0, 'left' if s > 0 else 'right'); P = along(shapely.ops.substring(R_H2.line, d0, d1), 7.8)
    for p, q in zip(P, P[1:]):
        if R0.random() < .55: d = norm(np.array(q) - p); n = np.array((-d[1], d[0])) * s; c = (np.array(p) + q) / 2 + n * 9.6; (LOTS.contains(Point(c)) and ALLF.distance(Point(c)) > 2) and car(*c, atan2(d[1], d[0]))
fence(along(LineString(C2P.buffer(-.6).exterior.coords), 3), 'bfence', .9, None); slide(*E(1272, 700), .5); swing(*E(1302, 716), .4); pavil((1254, 742))
for p in ((1290, 540), (1230, 500), (1340, 580), (1250, 790), (1090, 800), (1000, 752), (1180, 905), (1440, 560), (1400, 700), (1380, 390), (1250, 350)): lamp(*E(*p), True)
T_ALL = []; _z2 = BIG.difference(unary_union([ZN1, ZN3])).intersection(SITE.buffer(-2)); HILL = PL((1010, 292), (1200, 330), (1185, 420), (1180, 580), (1110, 640), (1010, 650), (960, 700), (940, 640), (1010, 560)); plant(_z2.intersection(HILL).difference(PL((990, 380), (1060, 380), (1060, 470), (1030, 520), (990, 500))), 62, ['round', 'pine', 'round', 'pine', 'ginkgo', 'maple'], 14, (.9, 1.25)); plant(_z2.intersection(PL((1410, 300), (1500, 300), (1500, 980), (1380, 990), (1400, 850))), 40, ['round', 'pine', 'round', 'maple']); plant(_z2, 60, ['round', 'ginkgo', 'pine', 'maple'], 15, (.7, 1.0))
for _ in range(60): p = E(1022 + R0.gauss(0, 15), 436 + R0.gauss(0, 32)); HILL.contains(Point(p)) and rock(p, R0.uniform(1.2, 3.4))      # 미타사 뒤 큰 바위
for k in ('H101', 'H102', 'H103', 'H104', 'H105', 'H106', 'H107', 'H108'):
    for p in along(LineString(DONG[k]['ft'].buffer(4.6, join_style=2).exterior.coords), 5): (R0.random() < .5 and not TR.difference(ALLF.buffer(4.3)).contains(Point(p)) and SITE.buffer(-1).contains(Point(p))) and bush(*p, R0.uniform(.5, .9))
out('land2', 'OksuHyundaiLand', LY.D2)
# ════ 땅 3: 어울림·풍림 ════
REG = zpart(3); ground(); rims(lambda p: zone(p) == 3); REG = REGA
stallrow((1198, 1130), (1194, 1222), -1, .7); stallrow((1236, 1140), (1234, 1224), 1, .5); stallrow((1340, 1106), (1470, 1124), 1, .6); stallrow((850, 990), (898, 1000), 1, .6); stallrow((848, 1052), (896, 1044), -1, .5)
slide(*E(920, 1082), .3); swing(*E(926, 1098), .2); slide(*E(1146, 1100), .9, '#e07a2c', '#3f78b4'); slide(*E(1378, 1150), .1); swing(*E(1362, 1146), .6)
cyl('gran', X(RC[0]), Z(RC[1]), Y(PODH) + .3, Y(PODH) + 1.0, 1.3, n=12); cyl('paint', X(RC[0]), Z(RC[1]), Y(PODH) + 1.0, Y(PODH) + 3.4, .3, .12, n=8, col='#8a5a3a')
for i in range(16): t = i * pi / 8; p = (RC[0] + 9 * cos(t), RC[1] + 9 * sin(t)); bush(*p, .5)
for p, a in (((1012, 1092), .5), ((1058, 1092), -.5), ((1012, 1118), 2.4), ((1352, 1140), 1.5), ((1400, 1160), 0)): bench(p, a)
pavil((1216, 1092), r=1.7); pavil((1344, 1162))
for p in ((1000, 1180), (1060, 1130), (985, 1060), (910, 1210), (1030, 1020), (1240, 1160), (1330, 1130), (1440, 1180), (1120, 1060), (900, 1120), (960, 1322), (1060, 1308)): lamp(*E(*p))
T_ALL = []; _z3 = ZN3.difference(ZN1).intersection(SITE.buffer(-2)); plant(UB.buffer(-2), 34, ['pine', 'pine', 'pine', 'round', 'maple'], 13, (.9, 1.2)); plant(_z3.intersection(ZP), 44, ['round', 'pine', 'round', 'maple', 'ginkgo'], 14, (.8, 1.1)); plant(_z3, 46, ['round', 'pine', 'ginkgo', 'maple'], 14, (.7, 1.0)); _fr = [E(*p) for p in ((976, 1353), (1012, 1356), (1052, 1354), (1092, 1346))]; [tree(*p, 'round', .7) for p in _fr]
for k in DONG:
    if k[0] in 'UP':
        for p in along(LineString(DONG[k]['ft'].buffer(4.2, join_style=2).exterior.coords), 5): (R0.random() < .45 and not TR.difference(ALLF.buffer(3.9)).contains(Point(p)) and SITE.buffer(-1).contains(Point(p))) and bush(*p, R0.uniform(.5, .9))
out('land3', 'OksuEoullimLand', LY.D3)
# ════ 집·절·상가 ════
[house(k, d) for k, d in HOUSE.items()]; out('houses', 'OksuHouses', LY.D1)
[hanok(k, d) for k, d in HANOK.items()]; out('mitasa', 'Mitasa', LY.D1)
hmall(); hgate(); out('hmall', 'OksuHyundaiShops', LY.D2)
umall(); ugate(); ppole(); out('umall', 'OksuEoullimShops', LY.D3)
# ════ 간판 ════
LOGO = json.load(open(os.path.join(HERE, 'logos.json')))
for k, L_ in LOGO.items():
    sg = {'S101': 'dongin', 'E101': 'sgc'}.get(k, k)
    for x, z, nx, nz, w, H in L_: d = DONG[k]; v = btex.b.SIGNS[sg]; cx, cz = X(d['c'][0]) + x, Z(d['c'][1]) + z; h = w * v[1] / v[0]; top = Y(d['h']) + H; t = np.array((nz, -nx)); sign(sg, (cx - t[0] * w / 2, cz - t[1] * w / 2), (cx + t[0] * w / 2, cz + t[1] * w / 2), top - h, top, .17)
SLOT = {}; G.clear()
for k, x, y, z, w, h, nx, nz in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=next(n for n, v in btex.SHOPN.items() if k in v), cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
SN = list(btex.SHOPN); SLOT = dict(sorted(SLOT.items(), key=lambda t: [SN.index(t[1]['shop']), btex.SHOPN[t[1]['shop']].index(t[0])])); TX.clear(); TX.update({m: ALLT[m] for m in G}); save(os.path.join(OUTD, 'signs.glb'), 'OksuEastSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 것', [k for k in btex.SHOPC if k not in SLOT])
