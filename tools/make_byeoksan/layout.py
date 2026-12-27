# 금호동 벽산아파트 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 네이버 지도 캡처(폭 2352)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from px import R, R_, P_, K as KK
K = KK
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.585; OX, OZ = 370.0, 400.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['o']).reshape(_n['nz'], _n['nx'])
def nat(x, z):                                          # 원래 지형(배열도 됨)
    x, z = np.asarray(x, float), np.asarray(z, float); u = np.clip((x - _n['x0']) / _n['c'], 0, _n['nx'] - 1.001); v = np.clip((z - _n['z0']) / _n['c'], 0, _n['nz'] - 1.001); i, j = u.astype(int), v.astype(int); p, q = u - i, v - j; A = _G
    return (A[j, i] * (1 - p) + A[j, i + 1] * p) * (1 - q) + (A[j + 1, i] * (1 - p) + A[j + 1, i + 1] * p) * q
from scipy.ndimage import gaussian_filter, map_coordinates
_GS = gaussian_filter(_G, 1.6)
def nats(x, z): return map_coordinates(_GS, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')     # 조금 고른 지형
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
class raw(tuple): pass
_w = lambda *q: [raw(p) for p in q]
k_ = lambda m, *q: [raw(K(m, *p)) for p in q]            # 카카오 캡처 px로 적은 마디
r1_ = lambda p: tuple(round(v, 1) for v in p)
J = dict(A=(156.1, -85.6), W0=(116.5, -37), K=(146.8, 402.9), H=(131.5, -189.9), N1=(77.6, -126.1), D=(247.6, 473.7))   # 이미 있는 길에 잇는 점
for n, p in dict(S=('B', 602, 692), R=('B', 533, 425), T=('B', 612, 120), C=('B', 752, 692), X=('A', 632, 728), W=('A', 168, 620)).items(): J[n] = r1_(K(*p))
J.update(Q=r1_(R_(1208, 1296)), G=(511.5, 860.5), SP=(483, 873), E1=(607, 966), E2=(630, 994), X5=(655, 1021), X7=(702, 990), XS=(855, 889), DE=(1177, 309.4), DW=(308.5, 1135.3), J6=(413.6, 43.9), J3=(566, 319), JE=(752.9, 245.1), J57=(648, 336), P57=(697, 738), Y1=(790, 832), Y2=(812, 610))
# 독서당로51길이 난계로(281번 토막)와 만나는 점: 그 토막을 둘로 나눈다. 난계로 옆길 끝은 11번 토막 가운데
_a, _b, _c = [np.array(v, float) for v in ((177.7, 545), (228.9, 713.3), (187, 619.4))]; _q = bez(_a, _b, _c, 400); _k = int(np.argmin(np.hypot(*(_q - np.array(R_(1040, 1206))).T))); _t = _k / 399; J['N3'] = tuple(np.round(_q[_k], 1)); SPLIT = [(_a, J['N3'], _a + (_c - _a) * _t), (J['N3'], _b, _c + (_b - _c) * _t)]
_q = bez((76.1, 198.4), (146.8, 402.9), (123.8, 263.5), 400); J['N2'] = r1_(_q[int(np.argmin(abs(_q[:, 1] - 326)))])
# 도로: 이름, 마디(네이버 px · J 이름 · raw 좌표), 폭, 보도, 높이{마디 번호: raw}, 새로 그리는지
NEW = [
 ('북쪽 진입로', ['H', raw((141, -136.2)), 'A'], 14, 4, {0: None, 1: -1.0, 2: 1.2}, 0),
 ('북쪽 진입로 서쪽', [raw((151, -87.5)), *_w((139, -76), (125, -56)), 'W0'], 8.5, 2.2, {0: 1.2, 3: 1.6}, 1),
 ('북동 순환로', ['A', *k_('A', (290, 293), (350, 318), (415, 341), (460, 361), (479, 393), (480, 440), (480, 485), (500, 518), (541, 551), (583, 600), (608, 663)), 'X'], 11, 2.4, {0: 1.2, 2: 4.2, 5: 6.2, 8: 7.0, 10: 6.4, 12: 5.0}, 1),
 ('북동 순환로2', ['X', *k_('A', (646, 785), (656, 850), (652, 905)), 'T'], 11, 3, {0: 5.0, 2: 2.6, 4: -1.0}, 1),
 ('중앙길', ['T', *k_('B', (655, 138), (712, 164), (744, 190), (751, 235), (752, 480)), 'C'], 11, 3, {0: -1.0, 2: -3.2, 4: -6.4, 5: -12.4, 6: -16.0}, 1),
 ('중앙길2', ['C', *k_('B', (760, 735), (800, 765), (850, 790), (873, 822), (878, 880)), *k_('C', (451, 60), (451, 150), (451, 200)), 'G'], 11, 3, {0: -16.0, 3: -16.4, 7: -16.0, 9: -14.2}, 1),
 ('서쪽 순환로', ['T', *k_('B', (590, 180), (558, 255), (538, 300), (534, 360)), 'R'], 11, 3, {0: -1.0, 2: -8.4, 5: -16.4}, 1),
 ('서쪽 순환로2', ['R', *k_('B', (538, 480), (549, 540), (584, 585), (599, 615), (601, 655)), 'S'], 10, 2.4, {0: -16.4, 3: -19.0, 6: -23}, 1),
 ('서쪽 순환로3', ['S', *k_('B', (601, 740), (601, 850)), *k_('C', (180, 26), (202, 60), (256, 103), (316, 148), (396, 200), (432, 224)), 'G'], 10, 2.4, {0: -23, 2: -23.4, 5: -21.6, 7: -18.0, 9: -14.2}, 1),
 ('서쪽 진입로', ['W0', *k_('A', (136, 400), (160, 455), (172, 505), (171, 560)), 'W'], 8.5, 2.2, {0: 1.6, 1: 3.4, 2: 5.8, 5: 8.6}, 1),
 ('서쪽 진입로2', ['W', *k_('A', (161, 675), (156, 745), (166, 800), (195, 842), (222, 885)), *k_('B', (244, 90), (243, 180), (246, 236), (264, 286), (308, 327), (377, 359), (441, 389), (497, 414)), 'R'], 8.5, 1.4, {0: 8.6, 2: 3.6, 4: -4.4, 6: -10.6, 8: -15.4, 11: -18.6, 13: -17.6, 14: -16.4}, 1),
 ('503·303동 사잇길', ['W', *k_('A', (240, 652), (340, 700), (440, 753), (490, 777), (532, 774), (590, 746)), 'X'], 10, 2.6, {0: 8.6, 3: 7.0, 5: 5.6, 7: 5.0}, 1),
 ('가로길', ['C', 'S'], 11, 3, {0: -16.0, 1: -23}, 1),
 ('상가 뒷길', ['D', *k_('B', (372, 393), (420, 408), (466, 428), (497, 452), (508, 486), (510, 560), (507, 640), (517, 678), (555, 697)), 'S'], 7, 1.2, {0: -30.6, 3: -28.6, 6: -26.0, 8: -24.0, 10: -23}, 1),
 ('독서당로55길', ['K', raw(tuple(np.add(R_(1026, 910), (-2, 5)))), raw(tuple(np.add(R_(1066, 950), (-3, 3)))), 'D'], 13, 2.4, {0: None, 3: -30.6}, 1),
 ('독서당로55길2', ['D', (1112, 1040), (1120, 1120), (1160, 1182), (1202, 1238), 'Q'], 13, 3.2, {0: -30.6, 2: -32.4, 5: -33.4}, 1),
 ('독서당로55길3', ['Q', (1213, 1322), (1250, 1354), (1325, 1410), raw((455, 850)), 'SP'], 13, 3.2, {0: -33.4, 2: -32.6, 3: -30.0, 5: -25.0}, 1),
 ('55길 고가 밑 차로', ['E1', *_w((606, 951), (593, 932), (573, 911), (552, 894), (522, 884), (500, 878)), 'SP'], 7, 1.6, {0: -16.2, 2: -17.6, 4: -21.8, 5: -23.8, 7: -25.0}, 1),
 ('55길 남쪽 차로', ['SP', *_w((506, 895), (535, 919), (563, 945), (590, 971), (612, 988)), 'E2'], 7, 1.6, {0: -25.0, 2: -22.4, 3: -19.6, 4: -17.2, 6: -16.2}, 1),
 ('독서당로55길 끝', ['E1', 'E2', 'X5'], 14, 3, {0: -16.2, 1: -16.2, 2: None}, 1),
 ('독서당로51길', ['N3', (1064, 1220), (1110, 1255), (1155, 1291), 'Q'], 9, 1.8, {0: None, 1: -22.6, 2: -27.4, 3: -31.8, 4: -33.4}, 1),
 ('난계로 옆길', ['N1', *_w((94, -114), (101, -88), (102.5, -55), (103, -20), (106, 12), (113.5, 36), (120.5, 58), (122, 85), (121.5, 112), (119.5, 140), (118.5, 166), (118.5, 192), (122, 214), (128, 236), (139, 262), (147, 288), (146, 308)), 'N2'], 7.5, 1.8, {0: None, 1: -4.0, 2: -1.2, 4: 5.0, 6: 9.6, 7: 10.8, 9: 10.8, 11: 7.6, 13: .4, 15: -8.6, 17: -17.4, 18: None}, 1)]
# 둘레 산비탈·독서당로 쪽 길: 높이는 원래 지형을 따라간다
NAT = [
 ('독서당로', ['DW', *_w((380, 1158), (447, 1158), (505, 1119), (575, 1074)), 'X5'], 30, 7), ('독서당로2', ['X5', 'X7'], 30, 7), ('독서당로3', ['X7', *_w((760, 952), (820, 912)), 'XS'], 30, 7),
 ('독서당로4', ['XS', *_w((900, 860), (945, 832), (992, 794), (1032, 750), (1063, 704), (1087, 655), (1107, 605), (1131, 520), (1158, 400)), 'DE'], 30, 7),
 ('독서당로63길', ['J6', *_w((420, 85), (433, 128), (452, 160), (474, 180), (498, 199), (511, 226), (535, 270), (554, 303)), 'J3'], 9, 2.4), ('독서당로63길 동쪽', ['J3', *_w((582, 325), (605, 331), (630, 334)), 'J57'], 10, 2.4), ('독서당로63길 동쪽2', ['J57', *_w((664, 318), (690, 292)), 'JE'], 10, 3),
 ('독서당로57가길', ['J3', *_w((572, 352), (582, 388), (592, 412), (599, 440), (599, 466), (598, 484), (596, 502), (598, 522), (606, 538), (617, 558), (632, 575), (652, 588), (668, 602), (675, 630), (676, 660), (680, 692), (690, 716)), 'P57'], 7, 1.6),
 ('독서당로57길 북쪽', ['J57', *_w((653, 365), (669, 405), (681, 442), (693, 480), (704, 508), (719, 540), (721, 562), (716, 590), (711, 625), (707, 660), (702, 700)), 'P57'], 9, 2), ('독서당로57길', ['P57', *_w((698, 780), (691, 810), (675, 838), (657, 866), (646, 890), (639, 920), (638, 944), (644, 964), (660, 980)), 'X7'], 9, 2),
 ('신동아 단지 정문길', ['XS', *_w((826, 872), (802, 858)), 'Y1'], 12, 3), ('신동아 단지길 동쪽', ['Y1', *_w((788, 790), (788, 740), (792, 690), (797, 650)), 'Y2'], 10, 2.4), ('신동아 단지길 서쪽', ['Y1', *_w((772, 838), (762, 812), (761, 770), (767, 710), (773, 655), (780, 620), (795, 608)), 'Y2'], 9, 2), ('신동아 놀이터 둘레길', [raw((772, 838)), *_w((748, 866), (718, 876), (694, 894), (694, 910), (712, 920), (740, 905), (778, 884)), raw((802, 858))], 8, 1.6)]
KIND = {'독서당로57가길': 'alley'}
class Road:
    def __init__(s, name, nodes, w, sw, hs, new, nat_=False):
        s.nat = nat_; s.name, s.w, s.sw, s.new = name, w, sw, new; N = [np.array(J[n] if isinstance(n, str) else n if isinstance(n, raw) else R_(*n), float) for n in nodes]
        if len(N) == 2: s.segs = [(N[0], N[1], None)]
        else:                                           # 가운데점끼리 잇는 매끈한 곡선
            m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; s.segs = [(m[i], m[i + 1], N[i + 1]) for i in range(len(m) - 1)]
        s.segs = [tuple(None if q is None else np.round(q, 1) for q in g) for g in s.segs]
        s.line = LineString(np.vstack([bez(*g, 16)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        if nat_: m = max(3, round(s.L / 26)); d = np.linspace(0, s.L, m); q = [s.line.interpolate(v) for v in d]; s.f = PchipInterpolator(d, nats([p.x for p in q], [p.y for p in q]))
        else: d = [s.line.project(Point(N[k])) for k in hs]; d[0] = 0; s.f = PchipInterpolator(d, [float(nats(*N[k])[0]) if v is None else v for k, v in hs.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=1)
ROADS = [Road(*n) for n in NEW]; ROADS2 = [Road(n, q, w, sw, None, 1, True) for n, q, w, sw in NAT]; RD = {r.name: r for r in ROADS + ROADS2}; ALLB = unary_union([r.buf() for r in ROADS]); ALLB2 = unary_union([r.buf() for r in ROADS2])
# 남문 고가: 단지 정문(G)에서 옛 55길 위를 넘어 E1로 내려앉는다. 게임의 다리(bridge) 도로로 그리고 옹벽·기둥은 GLB에 넣는다
ELN = [np.array(p, float) for p in (J['G'], (516, 872), (528, 888), (546, 907), (567, 927), (588, 948), J['E1'])]; EL = Road('남문 고가', [raw(p) for p in ELN], 12, 0, {0: -14.2, 3: -14.4, 5: -15.6, 6: -16.2}, 1); ABUT = (8.0, 62.0)      # 앞뒤 옹벽이 끝나는 자리(시작에서 잰 거리): 그 사이가 뚫린 다리
MAP = json.load(open(os.path.join(HERE, 'old_roads.json')))      # 그대로 두는 둘레 도로(번호는 처음 map_data.js 기준)
SW10 = {22, 11}                                         # 난계로 도서관·아이사랑 앞: 보도 15 → 10(옹벽 자리)
DROP = [tuple(map(tuple, q)) for q in json.load(open(os.path.join(HERE, 'drop_roads.json')))]; MAP = [r for r in MAP if (tuple(r['a']), tuple(r['b'])) not in DROP or r['i'] == 281]
KEEP = [(LineString(bez(r['a'], r['b'], r.get('curve'), 24)), r['width'] / 2 + (10 if r['i'] in SW10 else r.get('sidewalk', 0))) for r in MAP]
KL = unary_union([l.buffer(h) for l, h in KEEP]); _NG = [LineString(bez(r['a'], r['b'], r.get('curve'), 24)) for r in MAP if r['i'] in (72, 97, 95, 22, 11)]
# ── 터 ──
EAST = [(280, -23), (303, -21), (311, 27), (336, 58), (369, 96), (386, 139), (395, 190), (397, 232), (440, 243), (478, 258), (492, 300), (506, 330), (521, 374), (546, 398), (562, 410), (567, 460), (576, 495), (578, 535), (586, 567), (597, 610), (597, 653), (608, 700), (616, 750), (621, 809), (619, 872), (614, 925), (612, 944)]
HILL = Polygon(EAST + [(900, 944), (900, -40), (303, -40)]).buffer(0)
OUTL = Polygon(EAST + [*[tuple(p) for p in np.vstack([list(RD['55길 남쪽 차로'].line.coords)[::-1], list(RD['독서당로55길3'].line.coords)[::-1], list(RD['독서당로51길'].line.coords)[::-1]])], (178, 545), (146.8, 402.9), (110, 262), (76, 198), (62, 81), (68, -10), (75, -95), (110, -95), (156, -85), (240, -60)]).buffer(0)
BLOCKS = [Polygon(g.exterior).simplify(.15) for g in geoms(OUTL.difference(unary_union([ALLB, KL])).buffer(-1.4).buffer(1.4), 60)]
SEED = dict(b5=(240, 30), b3=(280, 330), b2=(395, 480), b22=(430, 745), b1=(490, 480), bm=(300, 560), bp=(345, 575), bk=(160, 292), bl=(290, 462), bt=(225, 560), bw1=(100, 90), bw2=(131, 180), bw3=(152, 340), bi=(545, 912), bs=(395, 805))
BLK = {}
for k, p in SEED.items():
    for g in BLOCKS:
        if g.contains(Point(p)): BLK[k] = g
SITE = unary_union(list({id(g): g for g in BLK.values()}.values()))
FALL = 44; sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
_ends = MultiPoint([J[k] for k in ('H', 'K', 'N1', 'N2', 'N3', 'X5')])
PARKS_ = dict(장미원=Polygon([(609, 366), (644, 372), (661, 410), (674, 450), (686, 487), (697, 512), (712, 544), (713, 562), (708, 590), (704, 640), (690, 640), (682, 604), (664, 584), (640, 570), (622, 550), (611, 530), (605, 514), (604, 484), (606, 440), (598, 406), (592, 380)]), 독서당공원=Polygon([(604, 552), (622, 572), (646, 596), (664, 612), (668, 640), (670, 672), (678, 704), (688, 728), (689, 780), (682, 808), (666, 836), (648, 864), (637, 890), (630, 918), (629, 946), (633, 964), (622, 962), (617, 930), (622, 872), (624, 809), (619, 750), (611, 700), (600, 653), (600, 610), (589, 567)]))
PK = unary_union(list(PARKS_.values()))
def _idw(L, x, z, P):
    num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in L:
        q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    return num / den, d0
def blend(x, z):                                        # 단지 밖 땅: (높이, 원래 지형을 얼마나 덮는지)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z)
    dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); de = shapely.distance(_ends, P)
    o, d0 = _idw(ROADS2, x, z, P); p = sm(shapely.distance(PK, P) / -10 + 1); H = n + (nats(x, z) - n) * p; w = sm(1 - (d0 - 1.5) / 16) * np.where(dk < 0, .0, 1) * sm(dk / 8); H = H + (o - H) * w; W = 1 - (1 - p) * (1 - w)
    o, d0 = _idw(ROADS, x, z, P)
    w = sm(1 - (d0 - 2) / (FALL - 4)) * sm(dk / 14); w = w * (1 - shapely.contains(HILL, P) * sm((z + 40) / 45)); w = w * sm((z + 100) / 14) * (1 - sm((x - 632) / 8)) * (1 - shapely.contains(PK, P) * 1.)
    on = sm(1 - d0 / 2.5) * np.where(de < 46, sm(np.maximum(dk / 12, 0) + np.maximum(de - 34, 0) / 12), 1); w = np.maximum(w, on * np.where((z < -95) & (x > 112), 0, 1))
    return H + (o - H) * w, 1 - (1 - W) * (1 - w)
def road_ow(x, z):                                      # 게임 자료: 원래 지형 + (O − 원래 지형) × W
    H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
def edge_h(x, z): return float(outer(x, z)[0]) + .45     # 둘레 보도 윗면
# ── 동 자리: 이름 → (지도에서 읽은 가로 x0,x1 세로 y0,y1) ──
# 카카오맵 지도에서 읽은 동 윤곽(캡처, x0, x1, y0, y1 — px.py의 K로 바꾼다)
BB = {'501':('A',150,312,283,396),'502':('A',350,458,345,510),'503':('A',212,324,448,606),'505':('A',437,549,538,694),'303':('A',193,381,752,848),'305':('B',417,585,-12,190),'302':('B',281,384,22,191),'301':('B',274,508,238,396),
      '207':('B',557,687,265,317),'206':('B',686,724,338,465),'205':('B',557,687,482,521),'203':('B',626,723,550,680),'202':('B',629,727,737,893),'201':('C',300,429,30,68),'111':('B',682,846,78,115),'110':('B',843,897,165,246),'109':('B',781,865,286,323),'108':('B',934,988,332,430),'107':('B',785,949,488,526),'106':('B',952,1007,554,651),'105':('B',786,950,689,727),'103':('B',981,1041,766,861),'102':('C',480,562,33,70),'101':('C',562,601,89,215)}
def tris(k): return np.fromfile(f'/home/claude/w/bs/m/{k}.f32', np.float32).reshape(-1, 3, 3)
_fp = os.path.join(HERE, 'foot.json')
if not os.path.exists(_fp):
    o = {}
    for k in BB:
        T = tris(k); T = T[T[:, :, 1].max(1) < 12][:, :, [0, 2]]; g = unary_union([t for t in (Polygon(t).buffer(.02) for t in T) if t.area > .05]).buffer(.3).buffer(-.3); g = max(geoms(g), key=lambda q: q.area); A = tris(k); A = A[A[:, :, 1].min(1) > 18]
        o[k] = dict(p=[[round(a, 2), round(b, 2)] for a, b in Polygon(g.exterior).simplify(.15).exterior.coords], b=[float(v) for v in (A[:, :, 0].min(), A[:, :, 0].max(), A[:, :, 2].min(), A[:, :, 2].max())])
    json.dump(o, open(_fp, 'w'))
FT = json.load(open(_fp)); PL = {}
for k, (m, x0, x1, y0, y1) in BB.items(): c = K(m, (x0 + x1) / 2, (y0 + y1) / 2); b = FT[k]['b']; PL[k] = (round(c[0] - S * (b[0] + b[1]) / 2, 1), round(c[1] - S * (b[2] + b[3]) / 2, 1))
SHIFT = {}                                              # 길과 맞추느라 조금 민 동
for k, (a, b) in SHIFT.items(): PL[k] = (round(PL[k][0] + a, 1), round(PL[k][1] + b, 1))
def foot(k): return Polygon([(PL[k][0] + S * a, PL[k][1] + S * b) for a, b in FT[k]['p']]).buffer(0)
bx = lambda a, b, c, d: Polygon(P_((a, c), (b, c), (b, d), (a, d)))
EMPTY = {}
