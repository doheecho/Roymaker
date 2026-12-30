# 센트라스 서쪽(101~110·127·128·131동) 배치 — 좌표는 게임 raw, 높이도 raw. px = 카카오 스카이뷰(px.py)
import json, os, re, sys, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); T1 = os.path.join(HERE, '../make_tenshill')
from px import D, D_, M
S = 1.56; OX, OZ = 65.0, -2090.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
def cut(f, a, b=None): s = open(os.path.join(T1, f), encoding='utf8').read(); i = s.index(a); return s[i:s.index(b, i) if b else None]     # 텐즈힐 1단지 코드에서 같이 쓰는 부분
exec(cut('layout.py', '_n = json.load', 'G_ = lambda'))                 # 원래 땅 높이(nat·nats), geoms, bez, sm
G_ = lambda *q: Polygon(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
IV = lambda p: np.linalg.solve(np.array([[M[1][0], M[2][0]], [M[1][1], M[2][1]]]), (p[0] - M[0][0], p[1] - M[0][1]))      # raw → px
R1 = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))
# ── 둘레 길: 난계로(서, 게임 길이 실제보다 10 raw 동쪽이라 옮긴다)·마장로(북)·왕십리로길(동)·왕십리로(남), 북서쪽과 남서쪽을 가르는 연결도로 ──
JN, JS = (-98.4, -2318.0), (-82.7, -1846.1); N15 = R1(D(169, 1082)); NX = R1(D(188, 1737)); X2 = (32.1, -1950.8); XE = (221.1, -1897.9); GE_, GS_ = (225, -2495.6), (220.6, -1828.5)
J = {'JN': JN, 'JS': JS, 'N15': N15, 'NX': NX, 'X2': X2, 'XE': XE}
MJ = ((219.7, -2252.6), JN); WL_ = (JS, GS_)
KEEP = [(LineString((JN, (-298.8, -2361))), 17.5), (LineString((JN, (-117.4, -2884.8))), 22.5), (LineString(MJ), 17.5), (LineString(((304.9, -2235.2), MJ[0])), 17.5), (LineString((GE_, XE)), 10), (LineString((XE, GS_)), 10), (LineString(WL_), 27.5), (LineString((JS, (-252.1, -1886.1))), 27.5), (LineString((XE, (457.6, -1884.2))), 12.5)]
ROADN = [('난계로 북', ['JN', (158, 560), (161, 830), 'N15'], 25, 10, {0: None, 1: -40.8, 2: -40.5, 3: -40.2}, 6),
         ('난계로 가운데', ['N15', (176, 1400), (183, 1600), 'NX'], 25, 10, {0: -40.2, 1: -39.9, 2: -39.65, 3: -39.5}, 6),
         ('난계로 남', ['NX', (194, 1900), (212, 2060), 'JS'], 25, 10, {0: -39.5, 1: -38.1, 2: -36.5, 3: None}, 6),
         ('센트라스 연결도로 서', ['NX', (430, 1738), 'X2'], 15, 5, {0: -39.5, 1: -39.5, 2: -39.3}, 4),
         ('센트라스 연결도로 동', ['X2', (930, 1846), (1160, 1909), 'XE'], 15, 5, {0: -39.3, 1: -38.5, 2: -36.9, 3: None}, 4)]
exec(cut('layout.py', 'class Road:', 'ROADS = '))
ROADS = [Road(*r) for r in ROADN]
exec(cut('layout.py', 'FALL = 14', '# ── 블록').replace('FALL = 14', 'FALL = 34'))
_in = Polygon([JN, MJ[0], (225, -2235), XE, GS_, JS, NX, N15])
EDGEK = [(l, 19.5 if i == 6 else h) for i, (l, h) in enumerate(KEEP)]      # 왕십리로 북쪽은 상가 앞 계단이 보도로 나오므로 단지 땅을 보도까지 넓힌다
BLOCKS = [Polygon(g.exterior).simplify(.12) for g in geoms(_in.difference(unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in EDGEK])).buffer(-1.6).buffer(1.6), 200)]
BLK = {k: next(g for g in BLOCKS if g.contains(Point(D(*p)))) for k, p in dict(n=(700, 1300), s=(700, 1980)).items()}; SITE = unary_union(list(BLK.values()))
# ── 상가 벽선(px, 바깥에서 보아 왼→오른) ──
WF = [(264, 560), (266, 800), (270, 1010), (281, 1080), (290, 1125), (291, 1442)]      # 난계로 쪽(북→남)
NF = [(576, 584), (430, 551), (292, 521)]                                               # 마장로 쪽(동→서)
NW_C = [(292, 521), (264, 560)]                                                          # 황학사거리 모서리(CENTLAS)
EX = 1290; EB = {'D': (788, 968), 'C': (1042, 1255), 'B': (1303, 1517), 'A': (1638, 1850)}; EW = 1214      # 왕십리로길 쪽 네 토막(110·109·108·107동 아래)
DP = [(1200, 743), (1242, 743), (1290, 788)]                                             # D동 모서리(안과·동물병원)
SF127 = [(314, 2029), (368, 2042), (480, 2070), (598, 2090)]; SF128 = [(626, 2099), (636, 2102), (862, 2102), (879, 2095), (890, 2080)]; SF131 = [(932, 2096), (1166, 2096)]
NF131 = [(1166, 1969), (1040, 1941), (932, 1911)]; NF128 = [(890, 1900), (862, 1887), (822, 1879), (780, 1881), (738, 1882), (712, 1877), (694, 1865), (688, 1850), (632, 1850)]; NF127 = [(592, 1802), (324, 1801), (304, 1807), (298, 1824)]; WF127 = [(298, 1824), (298, 1996), (299, 2010), (304, 2021), (314, 2029)]
# ── 동 자리: 스카이뷰 지붕 네모(x0, x1, y0, y1 px). 사진은 건물이 기울지 않은 정사영이라 지붕 자리가 곧 건물 자리다 ──
BB = {'103': (298, 546, 588, 783), '102': (304, 553, 870, 1062), '101': (311, 546, 1147, 1334), '104': (923, 1050, 1570, 1658), '105': (752, 1000, 1023, 1190), '106': (665, 1000, 597, 975),
      '107': (1053, 1290, 1638, 1850), '108': (1053, 1290, 1303, 1517), '109': (1053, 1290, 1042, 1255), '110': (1053, 1290, 717, 968), '127': (304, 526, 1804, 2034), '128': (648, 868, 1882, 2100), '131': (972, 1163, 1973, 2094)}
_fp = os.path.join(HERE, 'foot.json'); FT = json.load(open(_fp)) if os.path.exists(_fp) else {}
POD = re.compile(r'^(Pod_|Podium_South|Podium_SW|Podium_N|Podium_S|Sign_|Win_[SNEW]{1,2}_|Win_B\d|West_Pod|NE_Park|Terr_|South_Steps|MC_(B1F|Comm|Transfer|Trans|Core12|Pier|Fascia|Col|S_Low|N_Low|S_Louver|Span)|Shop_|Comm_|[NS]?Br_|NE2F|NE_(1F|2F|Vest)|ER_SouthLow|C\d_[SN]_12F|C3_B_Plate|C4_)')      # 동 GLB에서 뺄 상가 부분(glbs.py도 같이 쓴다)
def tris(k): return np.fromfile(f'/home/claude/work/tri/센트라스{k}.f32', np.float32).reshape(-1, 3, 3), json.load(open(f'/home/claude/work/tri/센트라스{k}.json'))
TOWER = ('127', '128', '131'); WING = ('107', '108', '109', '110')
def drop(k, n): return k in TOWER + WING and bool(POD.match(n))
for k in BB:
    if k in FT: continue
    A, J_ = tris(k); Q = np.concatenate([A[int(s):int(s + c)] for n, m, s, c in J_ if not drop(k, n)]); f = lambda T: unary_union([p for p in (Polygon(t).buffer(.05) for t in T[:, :, [0, 2]]) if p.area > .3]).buffer(.4).buffer(-.4)
    hi = Q[Q[:, :, 1].min(1) > (9 if k == '105' else 15.5)]; lo = Q[Q[:, :, 1].min(1) < (9 if k in TOWER else 3)]
    FT[k] = {w: [[[round(a, 2), round(b, 2)] for a, b in q.simplify(.15).exterior.coords] for q in geoms(f(T), 8)] for w, T in (('p', hi), ('base', lo))}
json.dump(FT, open(_fp, 'w'), separators=(',', ':'))
exec(cut('layout.py', 'def turn(', 'PL = {}'))
STRETCH = {}
for k, (x0, x1, y0, y1) in BB.items():
    q = np.array([p for r in FT[k]['p'] for p in r]); w = np.ptp(q, axis=0); a, b = (x1 - x0) * M[1][0] / S / w[0], (y1 - y0) * M[2][1] / S / w[1]; STRETCH[k] = tuple(1.0 if abs(v - 1) < .035 else round(float(np.clip(v, .8, 1.2)), 3) for v in (a, b))
for k, (a, b) in STRETCH.items(): FT[k] = {w: [[[p[0] * a, p[1] * b] for p in r] for r in R] for w, R in FT[k].items()}
PL = {}; ROT = {k: 0 for k in BB}; SC = {k: 1.0 for k in BB}
for k, (x0, x1, y0, y1) in BB.items():
    q = np.array([p for r in FT[k]['p'] for p in r]) * S; c = D((x0 + x1) / 2, (y0 + y1) / 2); PL[k] = (round(c[0] - (q[:, 0].min() + q[:, 0].max()) / 2, 1), round(c[1] - (q[:, 1].min() + q[:, 1].max()) / 2, 1))
exec(cut('layout.py', 'def foot(', '# ── 118~121동'))
# ── 부분 맞춤: 동 GLB의 본동·날개 간격이 스카이뷰와 다른 곳을 남북으로만 밀거나 줄인다. (노드 고르기, 기울기, x 마디, y 마디, 옮길 px 표[x][y]) — y는 y + 기울기·x로 잰다 ──
ALL = lambda n, b: True; _mb = lambda n, b: n.startswith('MB_') or b[0] > 1187 and b[1] < 1222 and b[3] - b[2] > 40; _mt = lambda V, d: (_mb, 0, [0, 1600], V, [d, d]); _ww = lambda n, b: b[0] < 750 and b[1] < 772 and b[3] < 812 or n.startswith('WCore'); _nw = lambda n, b: not _ww(n, b) and b[3] < 722 and b[1] < 922 and b[0] < 895
WARP = {'107': [_mt([1697, 1791], [-7, -21]), (ALL, 0, [1192, 1215], [0, 2000], [[-25, -25], [0, 0]])],
        '109': [_mt([1056, 1136], [-21, -17]), (ALL, 0, [1193, 1212], [1043, 1065, 1136, 1254], [[-18, -18, -15, -15], [-15, -15, -15, 0]])],
        '110': [_mt([764, 863], [9, -17]), (ALL, 0, [1196, 1212], [741, 828], [[0, -19], [0, 0]])],
        '108': [_mt([1364, 1451], [10, 4]), (ALL, 0, [1201, 1221], [1383, 1451], [[0, 4], [0, 0]])],
        '127': [(ALL, 0, [375, 378], [1980, 2033], [[0, -9], [0, 0]])],
        '106': [(_ww, 0, [0, 1600], [0, 2000], [[-20, -20]] * 2), (_nw, -.183, [0, 1600], [457, 553], [[12, 0]] * 2)]}
def _px(k, P): P = np.asarray(P, float); q = np.linalg.solve(np.array([[M[1][0], M[2][0]], [M[1][1], M[2][1]]]), np.stack([PL[k][0] + S * P[..., 0].ravel() - M[0][0], PL[k][1] + S * P[..., 1].ravel() - M[0][1]])); return q[0], q[1]
def shift(sp, x, y):                                     # px 자리에서 옮길 양(px)
    _, sh, U, V, T = sp; v = y + sh * x; R_ = np.array([np.interp(v, V, t) for t in T]); f = np.interp(x, U, np.arange(len(U))); i = np.minimum(f.astype(int), len(U) - 2); return R_[i, np.arange(len(x))] * (1 - f + i) + R_[i + 1, np.arange(len(x))] * (f - i)
def spec(k, i, n, q):                                    # i번째 조각(늘린 뒤 m 좌표 q)에 쓸 맞춤표
    x, y = _px(k, q); b = (x.min(), x.max(), y.min(), y.max()); return next((sp for sp in WARP.get(k, ()) if sp[0](n, b)), None)
_f2 = os.path.join(HERE, 'foot2.json')
if os.path.exists(_f2): FT.update(json.load(open(_f2)))
else:
    F2 = {}; NODES = {}
    for k in WARP:
        A, J_ = tris(k); kx, kz = STRETCH[k]; Q = []; NODES[k] = {}
        for i, (n, m, s, c) in enumerate(J_):
            if drop(k, n): continue
            t = A[int(s):int(s + c)].astype(float) * (kx, 1, kz); sp = spec(k, i, n, t[:, :, [0, 2]])
            if sp: x, y = _px(k, t[:, :, [0, 2]]); d = shift(sp, x, y).reshape(-1, 3); t[:, :, 0] += d * M[2][0] / S; t[:, :, 2] += d * M[2][1] / S; NODES[k][i] = sp[1:]
            Q.append(t)
        Q = np.concatenate(Q); f = lambda T: unary_union([p for p in (Polygon(t).buffer(.05) for t in T[:, :, [0, 2]]) if p.area > .3]).buffer(.4).buffer(-.4)
        F2[k] = {w: [[[round(a, 2), round(b, 2)] for a, b in q.simplify(.15).exterior.coords] for q in geoms(f(T), 8)] for w, T in (('p', Q[Q[:, :, 1].min(1) > 15.5]), ('base', Q[Q[:, :, 1].min(1) < (9 if k in TOWER else 3)]))}
    json.dump(F2, open(_f2, 'w'), separators=(',', ':')); json.dump(NODES, open(os.path.join(HERE, 'warp.json'), 'w'), separators=(',', ':')); FT.update(F2)
CH = dict(c=(562, 1601), r=0.0, s=1.0)                    # 왕십리교회(place_왕십리교회.glb) 자리: 가운데 px, 각도, 배율
if __name__ == '__main__':
    print(J, [round(g.area) for g in BLOCKS]); [print(k, 'GLB px', [round(v) for v in np.ptp(np.array([p for r in FT[k]['p'] for p in r]), axis=0) * S / .2636], '사진', (BB[k][1] - BB[k][0], BB[k][3] - BB[k][2]), '늘림', STRETCH[k], PL[k]) for k in BB]
    from PIL import Image, ImageDraw
    im = Image.open('/home/claude/work/csat.png').convert('RGB'); a = (np.asarray(im) / 255.) ** .6; im = Image.fromarray((a * 255).astype('uint8')); O_ = 160; K = 1.25; c = Image.new('RGB', (1600 + 2 * O_, 1920)); c.paste(im.crop((0, 400, 1600, 2320)), (O_, 0)); im = c.resize((int(c.width * K), int(c.height * K)), 3); d = ImageDraw.Draw(im); P = lambda p: ((p[0] + O_) * K, (p[1] - 400) * K); T = lambda g: [P(IV(c)) for c in g.coords]
    for k in BB:
        for w, c in (('p', 'red'), ('base', 'orange')):
            for g in geoms(foot(k, w)): d.line(T(g.exterior), fill=c, width=2)
        d.text(P(((BB[k][0] + BB[k][1]) / 2, (BB[k][2] + BB[k][3]) / 2)), k, fill='yellow')
    for g in BLOCKS: d.line(T(g.exterior), fill='cyan', width=2)
    for r in ROADS: d.line(T(r.line), fill='yellow', width=2); d.line(T(r.buf().exterior), fill='white', width=1)
    for L in (WF, NF, NW_C, DP, SF127, SF128, SF131, NF131, NF128, NF127, WF127, *[[(EX, a), (EX, b)] for a, b in EB.values()]): d.line([P(p) for p in L], fill='lime', width=3)
    im.save('/home/claude/work/lay3.jpg', quality=85)
