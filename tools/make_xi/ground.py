# 바닥: 구역(다각형·높이·무늬)을 겹치지 않게 나누고 빈 땅은 매끈한 비탈로 잇는다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
def geoms(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > 1.5]
G_ = lambda *q: Polygon(P_(*q))
N_IN = SITE.buffer(-1.2, join_style=2)
GR = LineString(P_((1614, 966), (1560, 938), (1480, 902), (1400, 868), (1318, 832)))       # 정문 안길 가운데선(서쪽 끝 = 주차장 문)
gate_h = lambda x, z: float(np.interp(GR.project(Point(x, z)), [0, 14, GR.length], [RD['금호로 남쪽'].h(*GATE) + .1, GH, GH + .3]))
GATEROAD = GR.buffer(8.2, cap_style=2); GATEWALK = GR.buffer(12.2, cap_style=2)
# 자이 데크: 북쪽은 금호로 보도에 붙은 상가 앞면, 남쪽은 무수막18길 쪽 화단까지
DECK = G_((846, 380), (1000, 380), (1400, 470), (1680, 600), (1680, 860), (1600, 893), (1520, 884), (1455, 864), (1395, 838), (1340, 812), (1306, 806), (1262, 806), (1185, 793), (1090, 772), (1010, 764), (905, 764), (850, 744), (775, 702), (706, 646), (676, 596), (688, 556), (735, 528), (800, 498), (826, 470)).intersection(N_IN)
LANE = LineString(P_((1292, 800), (1262, 772), (1215, 756), (1150, 746), (1085, 735), (1010, 712), (930, 690), (860, 694), (780, 690), (716, 644), (685, 600), (690, 556), (730, 528), (790, 505), (832, 500)))   # 데크 남쪽 산책길(소방차길)
HN = G_((1318, 905), (1372, 897), (1430, 905), (1484, 932), (1518, 968), (1516, 1030), (1480, 1110), (1430, 1226), (1100, 1226), (1200, 880))
DK1 = HN.intersection(SITE.buffer(-5.5, join_style=2)).difference(GATEWALK.buffer(4))
DK2 = G_((1100, 1226), (1452, 1226), (1420, 1310), (1350, 1444), (1292, 1444), (1100, 1410)).intersection(SITE.buffer(-5.5, join_style=2))
HLOT = G_((1160, 1412), (1286, 1444), (1268, 1520), (1130, 1500)).intersection(SITE.buffer(-.8))
JLOT = G_((480, 420), (556, 436), (704, 592), (690, 660), (600, 660)).intersection(SITE.buffer(-.4))
JA = atan2(83 * .374, 78 * .39)                         # 주민센터 긴 축 방향
PLAY1 = G_((1383, 925), (1436, 925), (1488, 955), (1474, 998), (1420, 985), (1378, 962))
PLAY0 = G_((1156, 562), (1236, 580), (1212, 655), (1143, 632))
EDGE = SITE.exterior
def tie(h, w):                                          # 둘레 보도 높이 → 안쪽 h로 w만에 이어지는 비탈
    def f(x, z): p = Point(x, z); d = EDGE.distance(p); e = EDGE.interpolate(EDGE.project(p)); e = edge_h(e.x, e.y); return e + (h - e) * min(1, d / w)
    return f
def lane2(a, b, w): return LineString(P_(a, b)).buffer(w / 2, cap_style=2)
PP = (1467, 1172); PE0 = EDGE.interpolate(EDGE.project(Point(R_(*PP)))); PH = edge_h(PE0.x, PE0.y); _t = EDGE.interpolate(EDGE.project(PE0) + 1); _n = np.array((_t.y - PE0.y, -(_t.x - PE0.x))); _n = _n / np.hypot(*_n); _n = _n if SITE.contains(Point(PE0.x + _n[0] * 3, PE0.y + _n[1] * 3)) else -_n
PN = _n; PIN = LineString([(PE0.x - PN[0], PE0.y - PN[1]), (PE0.x + PN[0] * 14, PE0.y + PN[1] * 14)]).buffer(6.6, cap_style=2)   # 하이리버 지하주차장 진입로
RAMPW = LineString(P_((1424, 1330), (1398, 1316), (1360, 1300))); WG = lane2((1296, 992), (1330, 1000), 5.2); SG = lane2((1222, 832), (1214, 786), 6); GG = lane2((902, 790), (898, 740), 4.4)
rampw_h = lambda x, z: float(np.interp(RAMPW.project(Point(x, z)), [0, 3, 22], [edge_h(*R_(1424, 1330)), edge_h(*R_(1424, 1330)) + .1, H2]))
from place import foot
_B = unary_union([foot(k) for k in ('xi101', 'xi102', 'xi103', 'xi104')]); _W = LANE.buffer(4.2)
PLANT = unary_union([DECK.buffer(-2.2).difference(DECK.buffer(-9)).intersection(G_((860, 380), (1520, 380), (1520, 900), (1300, 700), (860, 700))), DECK.buffer(-.6).intersection(Polygon([*LANE.coords, *P_((700, 780), (1010, 820), (1290, 850))][::1]).buffer(0)), _B.buffer(5.5), Point(R_(990, 555)).buffer(17).difference(Point(R_(990, 555)).buffer(5)), Point(R_(1330, 640)).buffer(11), Point(R_(1560, 830)).buffer(8)]).intersection(DECK.buffer(-.6)).difference(unary_union([_B.buffer(1.2), _W, PLAY0.buffer(2.5), SG.buffer(1), GG.buffer(1)])).buffer(-1).buffer(1)
HRG = unary_union([DK1, DK2]); _H = unary_union([foot('hr201'), foot('hr202')])
PLANT2 = unary_union([HRG.buffer(-1.4).difference(HRG.buffer(-6)), _H.buffer(4.2)]).difference(unary_union([_H.buffer(1), PLAY1.buffer(9), RAMPW.buffer(7), WG.buffer(9), LineString(P_((1100, 1226), (1460, 1226))).buffer(1.2)])).intersection(HRG.buffer(-1.4)).buffer(-.8).buffer(.8)
# 주민센터 지하주차장 경사로와 앞마당 계단(건물 자리표: a = 긴 방향, b = 앞쪽)
JO = R_(618, 493); _ja = radians(-46.5); jw = lambda a, b: (JO[0] + (a * cos(_ja) + b * sin(_ja)) * S, JO[1] + (-a * sin(_ja) + b * cos(_ja)) * S)
def ja(x, z): u, v = (x - JO[0]) / S, (z - JO[1]) / S; return u * cos(_ja) - v * sin(_ja), u * sin(_ja) + v * cos(_ja)
def jlot_h(x, z):                                       # 앞마당: 보도 쪽 끝만 보도 높이까지 완만하게 올라간다
    p = Point(x, z); d = EDGE.distance(p)
    if d > 6.5: return LOT
    e = EDGE.interpolate(EDGE.project(p)); return LOT + max(0, edge_h(e.x, e.y) - LOT) * (1 - d / 6.5)
JR = lambda a0, a1, b0, b1: Polygon([jw(a0, b0), jw(a1, b0), jw(a1, b1), jw(a0, b1)])
def jramp_h(x, z): a, b = ja(x, z); o = edge_h(*jw(-18, min(1.8, max(-2.9, b)))); return float(np.interp(a, [-18, -15.2], [o, LOT - 3.0 * S]))
T0J = -15.05; JRAMP = JR(-20, -8, -2.95, 1.85); _js = edge_h(*jw(-18.2, 4.4))
JSTEP = [(JR(-20, -16.3, 3.7, 4.4), _js)] + [(JR(-17.95, -16.3, 4.4 + i * .42, 4.82 + i * .42), _js + (LOT - _js) * (i + 1) / 9) for i in range(8)]
# (이름, 다각형, 높이, 무늬) — 앞의 것이 우선
c = lambda v: (lambda x, z: v)
STAIR = []                                             # (이름, 시작(위), 끝(아래), 폭, 위 높이, 아래 높이)
reg = [('jramp', JRAMP, jramp_h, 'ramp'), ('grass', JR(-20, T0J, 2.1, 3.7), c(LOT - .8 * S), 'grass'), *[('jstair', p_, c(h_), 'curb') for p_, h_ in JSTEP], ('pin', PIN, c(PH), 'asphalt'), ('rampw', RAMPW.buffer(3.4, cap_style=2), rampw_h, 'yblock'), ('wgate', WG, tie(H1, 6.5), 'paver'), ('sgate', SG, tie(D, 8), 'paver'), ('ggate', GG, tie(D, 10), 'paver'), ('gate', GATEROAD, gate_h, 'asphalt'), ('gatewalk', GATEWALK, lambda x, z: gate_h(x, z) + .22, 'yblock'),
 ('house', HLOT, c(HOUSE), 'paver'), ('jlot', JLOT, None, 'redbrick'),
 ('play0', PLAY0, c(D), 'rubber'), ('lane', LANE.buffer(3.6, cap_style=2).intersection(DECK), c(D), 'paver'), ('plant', PLANT, c(D + .16), 'grass'), ('deck', DECK, c(D), 'deckpave'),
 ('play1', PLAY1, c(H1), 'rubberb'), ('plant', PLANT2.intersection(DK1.buffer(-.4)), c(H1 + .16), 'grass'), ('plant', PLANT2.intersection(DK2.buffer(-.4)), c(H2 + .16), 'grass'), ('dk1', DK1, c(H1), 'paver'), ('dk2', DK2, c(H2), 'paver')]
_jr = RD['무수막18길']; reg = [(n, p, jlot_h if n == 'jlot' else f, m) for n, p, f, m in reg]
used = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); eps = .005 if n == 'jstair' else .02; r = p if used is None else p.difference(used); r = r.buffer(-eps).buffer(eps); used = p if used is None else used.union(p)
    for g in geoms(r): REG.append((n, g.simplify(.02 if n == 'jstair' else .08), f, m))
# 주차장 문으로 내려가는 터널 안쪽 등은 build.py에서 그린다
FREE = geoms(SITE.difference(used).buffer(-.02).buffer(.02))
ST = 2; b0 = SITE.bounds; GX, GZ = floor(b0[0] / ST) * ST - 8, floor(b0[1] / ST) * ST - 8; NX, NZ = int((b0[2] - GX) / ST) + 6, int((b0[3] - GZ) / ST) + 6
prep = [(prepared.prep(g), f, g.bounds) for _, g, f, _ in REG]
def fixed(x, z):
    p = Point(x, z)
    for g, f, b in prep:
        if b[0] <= x <= b[2] and b[1] <= z <= b[3] and g.covers(p): return f(x, z)
H = np.zeros((NZ, NX)); free = np.zeros((NZ, NX), bool); ps = prepared.prep(SITE)
for j in range(NZ):
    for i in range(NX):
        x, z = GX + i * ST, GZ + j * ST
        if not ps.contains(Point(x, z)): H[j, i] = edge_h(x, z); continue
        h = fixed(x, z)
        if h is None: free[j, i] = True
        else: H[j, i] = h
# 화단이 데크·안길에 닿는 자리는 낭떠러지(옹벽)로 두려고, 빈 땅은 '둘레 쪽' 높이만 물려받는다: 데크보다 4 넘게 낮은 빈 땅은 데크와 끊는다
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, c_, v_ = [], [], []; b = np.zeros(len(fj)); inside = np.array([[ps.contains(Point(GX + i * ST, GZ + j * ST)) for i in range(NX)] for j in range(NZ)])
for k, (j, i) in enumerate(zip(fj, fi)):
    n = 1e-4; b[k] += 1e-4 * edge_h(GX + i * ST, GZ + j * ST)
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: w = 1.; r_.append(k); c_.append(ids[a, e]); v_.append(-w)
        else:
            w = 1.
            if inside[a, e] and abs(H[a, e] - edge_h(GX + i * ST, GZ + j * ST)) > 3.2: w = 0.   # 큰 단차 = 옹벽
            b[k] += w * H[a, e]
        n += w
    r_.append(k); c_.append(k); v_.append(n)
H[fj, fi] = sla.spsolve(sp.csr_matrix((v_, (r_, c_))), b)
def lap(x, z):
    u, w = min(max((x - GX) / ST, 0), NX - 1.001), min(max((z - GZ) / ST, 0), NZ - 1.001); i, j = int(u), int(w); p, q_ = u - i, w - j; V = []; W = []
    for a, e, t in ((j, i, (1 - p) * (1 - q_)), (j, i + 1, p * (1 - q_)), (j + 1, i, (1 - p) * q_), (j + 1, i + 1, p * q_)):
        if free[a, e] or not inside[a, e]: V.append(H[a, e]); W.append(t + 1e-6)
    return sum(v * t for v, t in zip(V, W)) / sum(W) if V else H[j, i]
for g in FREE: REG.append(('free', g, lap, 'grass'))
prep = [(prepared.prep(g), f, g.bounds) for _, g, f, _ in REG]
def gh(x, z):
    h = fixed(x, z)
    if h is not None: return h
    p = Point(x, z)
    if SITE.distance(p) > 1: return edge_h(x, z)
    return min(REG, key=lambda r: r[1].distance(p))[2](x, z)
def matat(x, z):
    p = Point(x, z)
    for n, g, f, m in REG:
        if g.covers(p): return n
def earcut(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if not P.intersects(k): continue
            g = k if P.contains(k) else poly.intersection(k)
            for t in (g.geoms if hasattr(g, 'geoms') else [g]):
                if t.geom_type == 'Polygon' and t.area > .01: yield t
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
    print('원점', OX, OZ, '터', [round(v) for v in SITE.bounds], round(SITE.area), 'J0', J0, 'GATE', GATE, 'SW', SW, 'SE', SE_); f, a = plt.subplots(figsize=(15, 17))
    im = Image.open('/mnt/user-data/uploads/4519b6cc-image.png').convert('RGB').resize((2408, 1525)); w, h = im.size
    c00, c10, c01 = R_(0, 0), R_(w, 0), R_(0, h); a.imshow(im, extent=[c00[0], c10[0], c01[1], c00[1]], alpha=.9)
    col = dict(plant='lime', jramp='k', jstair='w', pin='k', rampw='k', wgate='k', sgate='k', ggate='k', gate='k', gatewalk='orange', deck='cyan', lane='yellow', dk1='magenta', dk2='violet', house='brown', jlot='red', free='lime', play0='w', play1='w')
    for n, g, fn, m in REG: a.plot(*g.exterior.xy, color=col[n], lw=1.5); p = g.representative_point(); a.text(p.x, p.y, f'{n} {fn(p.x, p.y):.1f}', color='w', fontsize=7)
    a.plot(*SITE.exterior.xy, 'r-', lw=2)
    for r in ROADS:
        a.plot(*r.line.xy, 'w--')
        for d in np.arange(0, r.d[-1], 25): p = r.line.interpolate(d); a.text(p.x, p.y, f'{r.h(p.x, p.y):.1f}/{nat(p.x, p.y):.1f}', color='yellow', fontsize=8)
    for d in np.arange(0, SITE.exterior.length, 30): p = SITE.exterior.interpolate(d); a.text(p.x, p.y, f'{edge_h(p.x, p.y):.1f}', color='r', fontsize=8)
    a.set_xlim(-500, -10); a.set_ylim(640, 140); plt.tight_layout(); plt.savefig('/home/claude/w/plan.png', dpi=75)
