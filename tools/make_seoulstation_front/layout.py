# 서울역 앞(서울스퀘어~숭례문~후암로) 배치 — 높이는 게임 raw, 자리는 K = 카카오맵 일반지도 캡처(0.625m/px) 화면 좌표
import json, os, re, base64, gzip, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); S = 1.56                # 실제 1m = raw 1.56
# K → raw: 사용자 위성 캡처를 게임 땅 위성사진에 27곳 맞춰(오차 1~5 raw) 구한 식
M = ((-7669.02, -424.4), (.97484, .00053), (.00143, .97543))
def D(x, y): return (M[0][0] + M[1][0] * x + M[2][0] * y, M[0][1] + M[1][1] * x + M[2][1] * y)
def D_(*q): return [D(*p) for p in q]
_i = np.linalg.inv(np.array(M[1:]).T)
def PXY(p): v = _i @ (np.array(p[:2]) - M[0]); return float(v[0]), float(v[1])
OX, OZ = -6950.0, -330.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['r']).reshape(_n['nz'], _n['nx'])
def _smp(A, x, z): return map_coordinates(A, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
outer = lambda x, z: _smp(_G, x, z)
nats = outer
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
G_ = lambda *q: Polygon(D_(*q)).buffer(0)
r1_ = lambda p: tuple(float(round(v, 1)) for v in p)
# ── 마디. raw = 게임에 이미 있던 마디, 나머지는 K ──
_raw = dict(N0=(-6773.4, -912.2), T0=(-7289.8, -880.4), R0=(-6467.5, -562.1), SM=(-6555.2, -1005.2), SG=(-6635.7, -1029.8), ND=(-6470.8, -1088.3), HE=(-6559.6, 259.5), HS=(-7207.4, 715.4), HF=(-6543.1, 303.8))
_k = dict(T1=(447, -118), X1=(545, 42), X2=(588, 22), X3=(594, 112), S1=(606, -80), A4=(780, -322), A2=(765, -262), A1=(678, -147), Z=(636, 236), E1=(716, 128), W2=(800, 57), E2=(800, 89), W3=(950, -14), E3=(968, 6), W4=(972, -25), Y1=(617, 528), Y2=(576, 655), Y3=(590, 452), H1=(724, 585), H0=(640, 474), G0=(692, 466), G1=(778, 430), G2=(832, 496), H2=(788, 606), H3=(945, 634), G3=(951, 494), HW=(1103, 653), L0=(1108, 496), L1=(1158, 190), L2=(1022, -350), L3=(1106, 412), L5=(1120, 316), Q1=(900, -184), Q2=(868, -208), Q3=(903, -296), P9=(1005, 142), T2=(437, -206), T3=(424, -256), A5=(838, -410))
J = {k: r1_(v) for k, v in _raw.items()}; J.update({k: r1_(D(*v)) for k, v in _k.items()})
JG = ()
# 이름, 마디, 폭, 보도, 차로, 덧붙임
OW = 'oneway: 1, '
ROADN = [
 ('세종대로 1', ['N0', (880, -462), 'A5'], 46, 8, 8, ''), ('세종대로 1-2', ['A5', 'A4'], 50, 8, 8, ''), ('세종대로 2', ['A4', 'A2'], 50, 8, 8, ''), ('세종대로 3', ['A2', (705, -210), 'A1'], 50, 8, 8, 'busway: true, '), ('세종대로 4', ['A1', (640, -125), 'S1'], 50, 8, 8, ''), ('세종대로 5', ['S1', 'X2'], 50, 0, 8, ''),
 ('통일로 1', ['T0', 'T3'], 50, 6, 8, ''), ('통일로 1-2', ['T3', 'T2'], 50, 6, 8, ''), ('통일로 1-3', ['T2', 'T1'], 50, 6, 8, ''), ('세종대로1길', ['A1', (640, -174), (600, -205), (560, -219), (510, -214), 'T2'], 9.5, 2.2, 2, ''), ('세종대로5길', ['A5', (790, -426), (705, -371), (625, -313), (565, -273), (515, -263), 'T3'], 9.5, 2.2, 2, ''), ('통일로 2', ['T1', (475, -45), 'X1'], 50, 0, 8, ''), ('통일로 우회전', ['T1', (500, -84), (545, -70), 'S1'], 13, 0, 2, OW),
 ('서울역교차로 1', ['X1', 'X2'], 44, 0, 8, ''), ('서울역교차로 2', ['X2', 'X3'], 50, 0, 8, ''),
 ('한강대로 남행', ['X1', (530, 110), (523, 200), (527, 330), (530, 440), (548, 560), 'Y2'], 26, 0, 4, OW), 
 ('환승센터 버스길', ['X3', (572, 165), (571, 260), (573, 380), 'Y3'], 19, 0, 4, ''), ('환승센터 북행', ['Y3', (603, 400), (602, 320), (599, 230), (594, 165), 'X3'], 13, 0, 2, OW),
 ('환승센터 남쪽', ['Y3', 'Y1'], 36, 0, 6, ''), ('한강대로 북행', ['Y1', (632, 500), 'H0'], 32, 0, 5, OW), ('한강대로 북행 2', ['H0', (638, 400), (637, 310), 'Z'], 32, 0, 5, OW), ('한강대로 북행 3', ['Z', (625, 170), 'X3'], 24, 0, 4, OW),
 ('퇴계로 진입', ['Z', (650, 176), (680, 146), 'E1'], 16, 0, 3, OW), ('퇴계로 진입 2', ['X3', (640, 128), (675, 132), 'E1'], 13, 0, 2, OW),
 ('한강대로 1', ['Y1', (596, 590), 'Y2'], 40, 0, 6, ''), ('한강대로 2', ['Y2', (562, 740), (548, 850), (520, 1000), (490, 1110), 'HS'], 56, 8, 8, ''),
 ('후암로 1', ['Y1', (660, 556), 'H1'], 36, 0, 6, ''), ('후암로 2', ['H1', 'H2'], 34, 6, 6, ''), ('후암로 3', ['H2', (860, 622), 'H3'], 28, 6, 6, ''), ('후암로 4', ['H3', (1020, 648), 'HW'], 24, 6, 4, ''), ('후암로 5', ['HW', 'HE'], 20, 5, 4, ''), ('후암로 우회전', ['H1', (684, 596), (640, 620), (612, 650), 'Y2'], 11, 0, 2, OW),
 ('퇴계로 서행 1', ['R0', (1160, -110), (1060, -66), 'W4'], 18, 4.5, 3, OW), ('퇴계로 서행 2', ['W4', 'W3'], 18, 4.5, 3, OW), ('퇴계로 서행 3', ['W3', (870, 25), 'W2'], 18, 4.5, 3, OW), ('퇴계로 서행 4', ['W2', (745, 78), (700, 84), (655, 78), 'X2'], 18, 0, 3, OW),
 ('퇴계로 동행 1', ['E1', (765, 106), 'E2'], 20, 4.5, 3, OW), ('퇴계로 동행 2', ['E2', (880, 51), 'E3'], 20, 4.5, 3, OW), ('퇴계로 동행 3', ['E3', (1060, -40), (1160, -84), 'R0'], 20, 4.5, 3, OW),
 ('남대문로 1', ['SG', 'SM'], 32, 9, 6, ''), ('남대문로 2', ['SM', 'ND'], 32, 9, 6, ''), ('소월로 1', ['SM', (1134, -490), (1098, -400), 'L2'], 32, 6, 6, ''), ('소월로 2', ['L2', (1035, -300), (1070, -210)], 30, 5, 4, ''), ('남산육교', [(1070, -210), (1098, -120), (1092, -30), (1108, 40)], 27, 4, 4, 'noPier: true, elevA: 2, elevB: 2, '), ('소월로 3', [(1108, 40), (1135, 125), 'L1'], 28, 5, 4, ''), ('소월로 4', ['L1', (1143, 250), 'L5'], 30, 5, 4, ''), ('소월로 4-2', ['L5', 'L3'], 30, 5, 4, ''), ('소월로 남산길', ['L5', (1190, 348), (1290, 418), (1385, 486), (1470, 545)], 22, 4, 4, ''), ('소파로', ['L1', (1240, 180), (1340, 168), (1440, 157), (1500, 186)], 24, 4, 4, ''), ('후암로 6', ['HE', 'HF'], 20, 5, 4, ''), ('소월로 5', ['L3', 'L0'], 30, 5, 4, ''), ('소월로 6', ['L0', (1105, 580), 'HW'], 28, 5, 4, ''),
 ('후암로60길 1', ['H0', 'G0'], 15, 3, 2, ''), ('후암로60길 2', ['G0', (738, 446), 'G1'], 11, 2.5, 2, ''), ('후암로58길 1', ['G1', (806, 460), 'G2'], 10, 2.5, 2, ''), ('후암로58길 2', ['G2', (900, 492), 'G3'], 10, 2.5, 2, ''), ('후암로58길 3', ['G3', 'L0'], 30, 5, 4, ''), ('후암로56길', ['G2', (812, 530), 'H2'], 11, 2.5, 2, ''), ('후암로50길', ['G3', (949, 560), 'H3'], 14, 3, 2, ''),
 ('퇴계로2길', ['E3', (982, 50), (997, 100), 'P9'], 11, 3, 2, ''), ('세종대로2길', ['W3', (860, -48), (800, -74), (730, -112), 'A1'], 9.5, 2.5, 1, OW), ('세종대로4길 1', ['W4', (955, -80), (925, -140), 'Q1'], 10, 2.5, 2, ''), ('세종대로4길 2', ['Q1', 'Q2'], 10, 2.5, 2, ''), ('세종대로4길 3', ['Q2', (820, -238), 'A2'], 10, 2.5, 2, ''), ('세종대로2나길', ['Q2', (888, -260), (925, -332), 'L2'], 9, 2, 1, OW)]
class Road:
    def __init__(s, name, nodes, w, sw, lanes, ex):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; N = [np.array(J[n] if isinstance(n, str) else r1_(D(*n)), float) for n in nodes]
        if len(N) == 2: s.segs = [(N[0], N[1], None)]
        else:
            m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=2 if s.sw == 0 or s.name == '퇴계로2길' else 1)      # 보도 없는 길은 끝을 반듯하게(교차로 밑까지 아스팔트를 깐다)
    def core(s, m=0): return s.line.buffer(s.w / 2 + m, cap_style=2)
ROADS = [Road(*r) for r in ROADN]
for _r in ROADS:
    _q = {'남대문로 1': (-6596.5, -990.6), '남대문로 2': (-6514.0, -1019.8)}.get(_r.name)
    if _q: _a, _b, _ = _r.segs[0]; _r.segs = [(_a, _b, np.array(_q))]; _r.line = LineString(bez(_a, _b, _q, 14)); _r.L = _r.line.length
RD = {r.name: r for r in ROADS}
FT = json.load(open(os.path.join(HERE, 'foot.json')))
YEL = unary_union([Polygon(D_(*e), [D_(*h) for h in H]).buffer(0) for e, H in FT['yellow'] if len(e) > 3])      # 지도에서 읽은 찻길 영역
SITE0 = G_((520, -468), (700, -480), (800, -486), (925, -505), (1000, -560), (1061, -618), (1140, -610), (1172, -560), (1166, -480), (1120, -390), (1050, -345), (1078, -240), (1112, -150), (1113, -50), (1124, 30), (1152, 120), (1180, 185), (1158, 262), (1136, 330), (1131, 410), (1132, 510), (1127, 668), (1060, 674), (950, 656), (850, 646), (793, 640), (765, 672), (650, 672), (616, 690), (598, 712), (545, 700), (545, 610), (540, 530), (522, 470), (494, 446), (471, 400), (471, 60), (478, 14), (455, -60), (425, -160), (402, -300), (398, -440))
_rd = unary_union([r.buf() for r in ROADS if r.name != '남산육교'] + [substring(RD['남산육교'].line, a, b).buffer(17.8, cap_style=2) for a, b in ((0, 44), (RD['남산육교'].L - 44, RD['남산육교'].L))])      # 육교 밑 가운데는 땅을 채운다
# 북쪽은 삼성본관 일대(tools/make_bongwan)가 놓은 길·부지와 맞닿는다
NB = [LineString(bez((-6773.4, -912.2), (-6907.5, -889.7), (-6842.2, -898.2))).buffer(22), LineString(bez((-6907.5, -889.7), (-7115.9, -897.1), (-6982.1, -856.3))).buffer(18), LineString([(-7115.9, -897.1), (-7289.8, -880.4)]).buffer(14.5), LineString(bez((-6635.7, -1029.8), (-6773.4, -912.2), (-6702.7, -982.7))).buffer(29)]
_rd = _rd.union(unary_union(NB + [Polygon(json.loads('[' + q + ']')).buffer(1) for q in re.findall(r'name: "삼성본관 일대"[^\n]*?pts: \[(.*?)\] \}', open(ROOT + 'map_data.js', encoding='utf8').read())]))
SITE = unary_union([Polygon(g.exterior, [h for h in g.interiors if Polygon(h).area > 6]).simplify(.12) for g in geoms(SITE0.difference(_rd).buffer(-.4).buffer(.4), 24)])
ISL = dict(P1=LineString(D_((513, 314), (513, 420))).buffer(4.4), P2=LineString(D_((545.5, 228), (547, 392))).buffer(4.2), P3=LineString(D_((556.5, 226), (558, 388))).buffer(3.4), P4=LineString(D_((583, 186), (587, 250), (588, 372))).buffer(4), P5=LineString(D_((609, 180), (613.5, 240), (616, 340))).buffer(4.2))
KEEP = []
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    im = Image.open('/root/w/KM.png').convert('RGB'); k = 2; im = im.crop((380, 0, 1260, 1381)).resize((880 * k, 1381 * k)); d = ImageDraw.Draw(im); f = lambda p: ((PXY(p)[0] - 380) * k, (PXY(p)[1] + 589) * k)
    for g in geoms(SITE): d.line([f(p) for p in g.exterior.coords], fill=(0, 160, 160), width=2)
    for r in ROADS: d.line([f(p) for p in r.line.coords], fill=(220, 0, 0), width=3); [d.line([f(p) for p in g.exterior.coords], fill=(0, 0, 220)) for g in geoms(r.core())]
    for k_, g in ISL.items(): d.line([f(p) for p in g.exterior.coords], fill=(200, 0, 200), width=2)
    for e in FT['small']: d.polygon([((x - 380) * k, (y + 589) * k) for x, y in e], outline=(0, 130, 0))
    im.crop((0, 0, 1760, 1150)).save('/root/w/r/lay.png'); print(len(geoms(SITE)), SITE.area)
