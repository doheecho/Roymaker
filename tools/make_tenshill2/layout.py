# 텐즈힐 2단지 배치 — 좌표는 게임 raw, 높이도 raw. px = 카카오 스카이뷰(../make_tenshill/px.py, 1단지와 같은 사진·같은 식)
import json, os, re, sys, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); T1 = os.path.join(HERE, '../make_tenshill'); sys.path.append(T1)
from px import D, D_, M
S = 1.56; OX, OZ = 60.0, -2560.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
def cut(f, a, b=None): s = open(os.path.join(T1, f), encoding='utf8').read(); i = s.index(a); return s[i:s.index(b, i) if b else None]     # 1단지 코드에서 같이 쓰는 부분
exec(cut('layout.py', '_n = json.load', 'G_ = lambda'))                 # 원래 땅 높이(nat·nats), geoms, bez, sm
G_ = lambda *q: Polygon(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
IV = lambda p: np.linalg.solve(np.array([[M[1][0], M[2][0]], [M[1][1], M[2][1]]]), (p[0] - M[0][0], p[1] - M[0][1]))      # raw → px
# ── 둘레 큰길: 난계로(서)·난계로24길(북)·마장로19길(동)·마장로(남). 단지 길이 붙는 두 곳에서 나눈다 ──
NK = ((-117.4, -2884.8), (-98.4, -2318.0)); NG = ((-83, -2871.4), (299.1, -2722.9)); M19 = ((299.1, -2722.9), (225, -2495.6)); MJ = ((219.7, -2252.6), (-98.4, -2318))
_on = lambda s, p: (lambda l: tuple(np.round(l.interpolate(l.project(Point(D(*p)))).coords[0], 1)))(LineString(s))
J = dict(S=_on(MJ, (684, 1240)), N=_on(NG, (819, 385)))
SPLIT = [(MJ, 'S', 'width: 25, sidewalk: 5, lanes: 6', None), (NG, 'N', 'width: 15, sidewalk: 10', 'width: 15, sidewalk: 6')]      # 24길 동쪽 토막은 교회 앞이라 보도를 좁힌다
KEEP = [(LineString(q), h) for q, h in ((NK, 22.5), (((-117.4, -2884.8), (-83, -2871.4)), 17.5), ((NG[0], J['N']), 17.5), ((J['N'], NG[1]), 13.5), (((198.4, -2801.2), (307, -2764.2)), 11), (M19, 10), ((M19[1], (221.1, -1897.9)), 10), (MJ, 17.5), ((MJ[0], (304.9, -2235.2)), 17.5), ((MJ[1], (-92.4, -2134.2)), 22.5))]
ROADN = [('텐즈힐2 정문길', ['S', (683, 1170), (680, 1090), (679, 1010), (681, 940), (684, 872), (688, 806), (697, 760), (712, 712), (727, 668), (741, 624), (754, 582), (766, 546), (781, 508), (797, 476), (809, 446), (815, 418), 'N'], 11, 3.4, None, 2)]
class _R: pass
exec(cut('layout.py', 'class Road:', 'ROADS = '))
ROADS = [Road(n, k, w, sw, {i: None for i in range(len(k))}, l) for n, k, w, sw, _, l in ROADN]; GR = ROADS[0]
exec(cut('layout.py', 'FALL = 14', '# ── 블록'))
_in = Polygon([NK[0], NG[0], NG[1], M19[1], (223.5, -2252.0), NK[1]])
BLOCKS = [Polygon(g.exterior).simplify(.12) for g in geoms(_in.difference(unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP])).buffer(-1.6).buffer(1.6), 200)]
BLK = {k: next(g for g in BLOCKS if g.contains(Point(D(*p)))) for k, p in dict(w=(560, 560), e=(760, 950)).items()}; SITE = unary_union(list(BLK.values()))
# ── 텐즈힐몰(201~205동 아래 상가) 앞면: 난계로를 따라 곧은 선. y px로 토막을 나눈다 ──
WX = lambda y: 296.5 + (y - 280) * .0392
SEG = {'R': (238, 262), 'A': (262, 398), 'E1': (398, 424), 'B': (424, 563), 'E2': (563, 588), 'C': (588, 705), 'D': (705, 775), 'E': (775, 1022)}
NW, NE_, NE2 = (326, 240), (470, 299), (428, 363)          # 북쪽 벽(24길), 북동 모서리, 주차장 입구 옆 끝
CORN = [NW, (314, 240), (304, 246), (298, 255), (WX(262), 262)]      # 북서 모서리 둥근 기둥 자리
# ── 동 자리: 스카이뷰 지붕 네모(x0, x1, y0, y1 px) → 원점, 돌리는 각, 배율, y=0 높이는 ground.py ──
BB = {'201': (307.5, 418, 271, 373), '202': (314, 428, 450, 548), '203': (325, 434, 611, 706), '204': (326, 440, 776, 869), '205': (329, 439, 924, 1017), '206': (513, 658, 987, 1179), '207': (517, 660, 842, 960), '208': (481, 630, 633, 712), '209': (640, 752, 530, 667), '210': (475, 625, 425, 499), '211': (633, 790, 391, 481), '212': (789, 911, 506, 642), '213': (731, 879, 654, 765), '214': (697, 823, 821, 1086)}
BB.update({'201': (308, 418, 274, 376), '207': (517, 660, 846, 964), '211': (630, 782, 400, 496), '212': (792, 914, 506, 642), '213': (737, 884, 658, 769), '214': (703, 828, 820, 1086)})
STRETCH = {'206': (1.0, 1.1), '211': (.94, .78)}                 # 가로·세로만 늘리고 줄여 저장하는 GLB(높이는 그대로)
def tris(k): return np.fromfile(f'/home/claude/work/tri/{k}.f32', np.float32).reshape(-1, 3, 3)
_fp = os.path.join(HERE, 'foot.json'); FT = json.load(open(_fp)) if os.path.exists(_fp) else {}
SKIP = re.compile(r'^(L1_TenshillMall|Mall\d|Mall_|Mall205|TensHill_|Bridge_|P6_|Sign_P6|Sign_Parking|Shop|Sign)')      # 윤곽에서 뺄 것
for k in [*BB, '정문2']:
    if k in FT: continue
    A = tris(k); J_ = json.load(open(f'/home/claude/work/tri/{k}.json')); Q = np.concatenate([A[int(s):int(s + c)] for n, m, s, c in J_ if not SKIP.match(n)]); f = lambda T: unary_union([p for p in (Polygon(t).buffer(.05) for t in T[:, :, [0, 2]]) if p.area > .3]).buffer(.4).buffer(-.4)
    hi = Q if k == '정문2' else Q[Q[:, :, 1].min(1) > 11]; lo = Q[(Q[:, :, 1].min(1) < 3)]
    FT[k] = {w: [[[round(a, 2), round(b, 2)] for a, b in q.simplify(.15).exterior.coords] for q in geoms(f(T), 8)] for w, T in (('p', hi), ('base', lo))}
json.dump(FT, open(_fp, 'w'), separators=(',', ':'))
for k, (a, b) in STRETCH.items(): FT[k] = {w: [[[p[0] * a, p[1] * b] for p in r] for r in R] for w, R in FT[k].items()}
exec(cut('layout.py', 'def turn(', 'PL = {}'))
ADJ = {'213': (0, .97), '214': (0, .96)}; PL = {}; ROT = {}; SC = {}
for k, (x0, x1, y0, y1) in BB.items():
    ROT[k], SC[k] = ADJ.get(k, (0, 1.0)); q = np.array([turn(p, ROT[k]) for r in FT[k]['p'] for p in r]) * S * SC[k]; c = D((x0 + x1) / 2, (y0 + y1) / 2); PL[k] = (round(c[0] - (q[:, 0].min() + q[:, 0].max()) / 2, 1), round(c[1] - (q[:, 1].min() + q[:, 1].max()) / 2, 1))
def place(k, x, z, r=0, s=1.0): PL[k], ROT[k], SC[k] = (round(x, 1), round(z, 1)), r, s
exec(cut('layout.py', 'def foot(', '# ── 118~121동'))
if __name__ == '__main__':
    print(J, [round(g.area) for g in BLOCKS], {k: (PL[k], [round(v) for v in np.ptp(np.array([p for r in FT[k]['p'] for p in r]), axis=0) * S / .5585], (BB[k][1] - BB[k][0], BB[k][3] - BB[k][2])) for k in BB})
    from PIL import Image, ImageDraw
    im = Image.open('/home/claude/work/sat.png').convert('RGB'); f = im.width / 2419; R = (230, 170, 960, 1260); K = 2.4; im = im.crop([int(v * f) for v in R]).resize((int((R[2] - R[0]) * K), int((R[3] - R[1]) * K)), 3); d = ImageDraw.Draw(im); T = lambda g: [((lambda p: ((p[0] - R[0]) * K, (p[1] - R[1]) * K))(IV(c))) for c in g.coords]
    for k in BB:
        for w, c in (('p', 'red'), ('base', 'orange')):
            for g in geoms(foot(k, w)): d.line(T(g.exterior), fill=c, width=2)
    for g in BLOCKS: d.line(T(g.exterior), fill='cyan', width=2)
    for r in ROADS: d.line(T(r.line), fill='yellow', width=2); d.line(T(r.buf().exterior), fill='white', width=1)
    d.line([((x - R[0]) * K, (y - R[1]) * K) for x, y in [NE2, NE_, *CORN, (WX(1022), 1022), (440, 1022)]], fill='lime', width=3); im.save('/home/claude/work/lay2.jpg', quality=85)
