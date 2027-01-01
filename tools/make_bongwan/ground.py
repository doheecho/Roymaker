# 땅 높이(raw)와 바닥 구역. natural.json = 새 길까지 놓은 게임의 땅 높이(4 raw 격자)
from layout import *
from math import *
from scipy.ndimage import map_coordinates
_n = json.load(open(HERE + '/natural.json')); _G = np.array(_n['o']).reshape(_n['nz'], _n['nx'])
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
H0 = float(nat(OX, OZ)[0]); LIFT = .42
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: (h - H0) / S
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
KC = unary_union([B[k] for k in ('kcA', 'kcB', 'kcC', 'kcD')]).buffer(.3).buffer(-.3)
PAD = {k: dict(g=B[k]) for k in ('main0', 'tpr', 'city', 'ena', 'yuwon', 'hana', 'bt0', 'woo', 'shin', 'pac', 'by', 'by2', 'jumin', 'kb', 'emart', 's1', 'hsbc', 'church')}
for k, v in PAD.items(): x, z = np.array(v['g'].buffer(1).exterior.segmentize(3).coords).T; v['h'] = float(np.percentile(nat(x, z), 75))
PAD['by2']['h'] = PAD['by']['h']
for i, (n, f, m, p) in enumerate(LOW): x, z = np.array(p.exterior.segmentize(3).coords).T; PAD['L%d' % i] = dict(g=p, h=float(np.percentile(nat(x, z), 70)), low=1)
_sb = unary_union([g.exterior for g in SITE])
def ghv(x, z):                                          # 부지 안 바닥: 땅 위에 건물 둘레만 평평하게(길가에서는 원래 높이)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); t = nat(x, z); num = np.zeros_like(t); den = np.zeros_like(t); W = np.zeros_like(t)
    for v in PAD.values():
        r = 5 if v.get('low') else 13; d = shapely.distance(v['g'], P); w = 1 - sm((d - 1) / r); num += w * v['h']; den += w; W = np.maximum(W, w)
    e = sm(shapely.distance(_sb, P) / 7); W = W * e; return np.maximum(t, t + W * (np.where(den > 0, num / np.maximum(den, 1e-6), t) - t)) + LIFT
gh = lambda x, z: float(ghv(x, z)[0])
# ── 상공회의소 돌담 위 마당(실제로도 길보다 높다) ──
TERH = -19.6
_kcs = max(SITE, key=lambda g: g.intersection(KC).area)
TER = max(geoms(Polygon(D_((20, 440), (150, 380), (395, 455), (540, 545), (620, 575), (585, 628), (540, 668), (470, 712), (392, 742), (300, 768), (262, 740), (150, 592))).buffer(0).intersection(_kcs.buffer(-1.4))), key=lambda g: g.area)
POND = Point(D(497, 777)).buffer(18, 24)
ZN = []                                                 # (재질, 모양, 높이 함수) — 먼저 넣은 것이 위
def zone(m, g, f=None): ZN.append((m, g if g.is_valid else g.buffer(0), f or ghv))
_at = lambda *p: at(D(*p)); CS = _at(-60, 60)           # 공사장
FP = unary_union([v['g'] for v in PAD.values()])
zone('water', POND.buffer(-1.6), lambda x, z: np.full(np.shape(x), gh(*D(497, 777)) + 1.15))
zone('grass', TER.difference(KC.buffer(7)), lambda x, z: np.full(np.shape(x), TERH + LIFT)); zone('gran', TER, lambda x, z: np.full(np.shape(x), TERH + LIFT))
GR = [Polygon(D_(*q)).buffer(0) for q in (((655, 505), (700, 530), (760, 545), (775, 420), (835, 300), (865, 330), (800, 520), (790, 560), (700, 556), (640, 520)), ((690, -118), (770, -140), (800, -120), (762, -30), (690, -36)), ((800, -247), (898, -318), (900, -262), (815, -252)), ((560, 300), (600, 262), (640, 262), (700, 300), (690, 318), (560, 284)), ((300, 800), (335, 790), (340, 845), (318, 850)), ((560, 745), (650, 660), (700, 625), (700, 640), (650, 690), (585, 752)), ((640, 606), (700, 600), (770, 612), (720, 622)))]
for g in GR: zone('grass', g.difference(FP.buffer(5)).intersection(unary_union(SITE).buffer(-2)).buffer(-2).buffer(2))
DR = [(D, 3.6, ((262, 154), (308, 270), (320, 288), (342, 296), (395, 296), (437, 290), (466, 276), (484, 240))), (D, 3.6, ((408, 294), (420, 362), (416, 385))), (D, 3, ((462, 0), (472, 105), (622, 80))), (d_, 8, ((888, 560), (893, 470), (860, 430))), (D, 6, ((1018, -560), (1012, -470), (1000, -395)))]
for f, w, q in DR: zone('asph', LineString([f(*p) for p in q]).buffer(w, join_style=1, cap_style=2).difference(FP))
zone('dirt', CS.buffer(-3))
for k, m, r in (('main0', 'gran', 14), ('bt0', 'plaza', 40), ('shin', 'gran', 16), ('tpr', 'gran', 14), ('city', 'plaza', 16), ('ena', 'gran', 8), ('pac', 'gran', 9), ('woo', 'plaza', 20)): zone(m, B[k].buffer(r))
zone('plaza', Polygon(D_((300, 760), (700, 560), (720, 640), (560, 800), (330, 890), (290, 830))))
for g in SITE: zone('paver' if g.area > 9000 else 'conc', g)
_ends = {}
for _v in SEG:
    for _p, _q in ((_v['line'].coords[0], _v['line'].coords[1]), (_v['line'].coords[-1], _v['line'].coords[-2])): _d = np.array(_q) - _p; _m = np.array([-_d[1], _d[0]]) / hypot(*_d) * (_v['w'] / 2 - .6); _ends.setdefault(r1(_p), []).extend([tuple(_p + _m), tuple(_p - _m)])
CWJ = unary_union([v['line'].buffer(v['w'] / 2 + 1.2, cap_style=2) for v in SEG] + [shapely.MultiPoint(q).convex_hull for q in _ends.values()])      # 차도: 끝은 반듯하게, 네거리는 길 끝 모서리를 이은 모양(게임과 같게)
SKIRT = unary_union([g.buffer(13) for g in SITE]).difference(CWJ).difference(unary_union(SITE)).intersection(unary_union([OUT] + [g.buffer(3) for g in SITE])); zone('paver', SKIRT, lambda x, z: nat(x, z) + .24)      # 네거리 모퉁이에서 보도와 부지 사이 틈 메우기
def tiles(cell=7):
    up = Polygon(); O = unary_union(SITE + [SKIRT])
    for m, g, f in ZN:
        v = g.intersection(O).difference(up).buffer(-.03).buffer(.03); up = unary_union([up, g.buffer(.001)])
        if v.is_empty: continue
        b = v.bounds; q = shapely.prepared.prep(v); T = []
        for i in range(floor(b[0] / cell), floor(b[2] / cell) + 1):
            for j in range(floor(b[1] / cell), floor(b[3] / cell) + 1):
                c = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
                if not q.intersects(c): continue
                for w in geoms(c if q.contains(c) else v.intersection(c), .02): T += [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(w).geoms]
        yield m, np.array(T, float)[:, :, :2], f
if __name__ == '__main__': print('원점 높이', H0, '돌담 마당', round(TER.area / S / S), [(k, round(v['h'], 1)) for k, v in PAD.items()][:18])
