"""광화문광장 블록 배치 — 카카오맵(확대 1단계) 화면에서 읽은 자리를 게임 raw 좌표로 옮기고, 도로·지하차도·바닥 조각을 정한다.
결과: layout.json (build.mjs가 읽는다), roads.json (apply_map.py가 읽는다).  쓰는 법: python3 layout.py
화면 자리 = (화면 이름, px, py). A1~A5 = 동쪽 줄(북→남), B1~B4 = 서쪽 줄. 1px = 0.2114m = 0.33 raw"""
import json, math, os
import shapely, shapely.ops as so
from shapely.geometry import Polygon, LineString, Point, box
HERE = os.path.dirname(os.path.abspath(__file__))
# ── 카카오 좌표 → raw (경복궁 광화문·용성문·협생문 자리로 맞춘 차이 D를 더한다) ──
U = .625 * 1024 / 1211; D = (-25.0, 5.5)
CX = {'A': 494860, 'B': 494380}; CY = {'A1': 1132350, 'A2': 1131950, 'A3': 1131550, 'A4': 1131150, 'A5': 1130750, 'B1': 1132150, 'B2': 1131750, 'B3': 1131350, 'B4': 1130950}
_R = 6378137.0; _WX, _WY = 14140452.565, 4516947.625
def k2raw(x, y):
    dy, dx = y - 1132350, x - 494860; la = 37.57600497940475 + dy * 3.6039794e-6 + dx * .9e-9; lo = 126.97672516236837 + dx * 4.527818e-6 - dy * 1.1e-9
    return (math.radians(lo) * _R - _WX) * 1.2367 + 227.09 + D[0], (_WY - math.log(math.tan(math.pi / 4 + math.radians(la) / 2)) * _R) * 1.2367 - 302.86 + D[1]
def P(f, x, y): return k2raw(CX[f[0]] + (x - 836) * U, CY[f] - (y - 454) * U)
def Q(f, *pts): return [P(f, *p) for p in pts]
def N(nx, ny): return k2raw(494363.6 + (nx - 1012) * .86, 1131822 - (ny - 935) * .86)      # 네이버 일반지도 캡처(2420px 기준)
G = json.load(open(HERE + '/base_terrain.json'))       # 지하차도를 파기 전 게임 땅 높이(6raw 격자)
def H(x, z):
    u, v = (x - G['x0']) / G['c'], (z - G['z0']) / G['c']; i, j = max(0, min(G['nx'] - 2, int(u))), max(0, min(G['nz'] - 2, int(v))); u -= i; v -= j; a = lambda p, q: G['a'][(j + q) * G['nx'] + i + p]
    return (a(0, 0) * (1 - u) + a(1, 0) * u) * (1 - v) + (a(0, 1) * (1 - u) + a(1, 1) * u) * v
r1 = lambda p: [round(p[0], 1), round(p[1], 1)]
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
# ── 지하차도(중앙지하차도) ──
JW, PW, PE = P('A2', 356, 636), P('A2', 655, 607), P('A2', 1128, 563); JE = N(1893, 846); ROT = (-6312.8, -3429.4)
_d = math.dist(PW, PE); UD = ((PE[0] - PW[0]) / _d, (PE[1] - PW[1]) / _d); UN = (-UD[1], UD[0])                   # 앞(동쪽), 오른쪽(남쪽)
def up(s, o): return (PW[0] + UD[0] * s + UN[0] * o, PW[1] + UD[1] * s + UN[1] * o)                                    # 서쪽 입구에서 s, 남쪽으로 o
def us(p): return (p[0] - PW[0]) * UD[0] + (p[1] - PW[1]) * UD[1]
SW0, SE1 = us(JW), us(JE); JW, JE = up(SW0, 0), up(SE1, 0)
HW, DEEP, FO = 7.2, 8.0, 12.2            # 터널 반폭, 깊이, 옆 차로 가운데까지
# ── 도로 ──
SJ = (-6512.0, -3561.0); K1 = P('A3', 1030, 652); K2 = P('A4', 1050, 541); X = (-6497.0, -2697.9); X9 = (-6582.0, -2697.0); S5 = (-6792.7, -2695.5); W8 = P('B2', 805, 318); W5N = (-6894.6, -3670.7); W23 = P('B3', 945, 850); J9 = P('A4', 303, 487)
def cross(o):         # 지하차도 옆 차로가 세종대로 가운데 선과 만나는 점
    a, b = SJ, K1; best = min((abs((q[0] - PW[0]) * UN[0] + (q[1] - PW[1]) * UN[1] - o), q) for q in (lerp(a, b, i / 4000) for i in range(4001))); return best[1]
NN, NS = cross(-FO), cross(FO); JN = P('A2', 690, 566); ST = (-6612.0, -3586.5); SM = (-6604.2, -3525.4); LP = P('A2', 688, 648)
R = []          # (이름, a, b, 옵션)
def road(n, a, b, **o): R.append(dict(name=n, a=r1(a), b=r1(b), **{k: (r1(v) if isinstance(v, tuple) else v) for k, v in o.items()}))
SD = dict(width=44, sidewalk=5, lanes=8); SE = dict(width=40, sidewalk=5, lanes=8)
road('세종대로', NN, SJ, **SD); road('세종대로(중앙지하차도 위)', NS, NN, **SD, noPier=True, noWall='LR', crosswalkA=False, crosswalkB=False, signalA=False, signalB=False)
road('세종대로', K1, NS, **SD); road('세종대로', K2, K1, **SE); road('세종대로', X, K2, **SE)
road('새문안로5길', W5N, W8, width=16, sidewalk=7, lanes=2)
road('새문안로5길', W8, P('B3', 872, 300), width=16, sidewalk=7, lanes=2, curve=P('B3', 850, 40)); road('새문안로5길', P('B3', 872, 300), W23, width=16, sidewalk=7, lanes=2, curve=P('B3', 905, 570))
road('새문안로5길', W23, P('B4', 991, 500), width=15, sidewalk=4, lanes=2, curve=P('B4', 975, 300)); road('새문안로5길', P('B4', 991, 500), S5, width=15, sidewalk=4, lanes=2)
road('사직로8길', W8, JW, width=33, sidewalk=6, lanes=6, signalB=False, crosswalkB=False)
road('중앙지하차도(서쪽 내리막)', JW, PW, width=12.5, lanes=2, noLamp=True, crosswalkA=False); road('중앙지하차도', PW, PE, width=12.5, lanes=2, noLamp=True); road('중앙지하차도(동쪽 오르막)', PE, JE, width=12.5, lanes=2, noLamp=True, crosswalkB=False)
road('사직로8길 북쪽 옆 차로', JN, up(SW0 - 5, -FO), width=8, lanes=1, oneway=1, nodeB=JW, crosswalkB=False); road('사직로8길 남쪽 옆 차로', up(SW0 - 5, FO), LP, width=8, lanes=1, oneway=1, nodeA=JW, crosswalkA=False)
road('사직로8길 돌아 나오는 길(지하차도 위)', LP, JN, width=8, lanes=1, oneway=1, curve=P('A2', 745, 606), noPier=True, noWall='LR')
road('세종로공원 옆길', ST, SM, width=10, sidewalk=4, lanes=2, oneway=1, curve=(-6617.0, -3550.0)); road('세종로공원 옆길', SM, JN, width=10, sidewalk=4, lanes=2, oneway=1, curve=P('A2', 698, 420))
road('종로1길 북쪽 옆 차로', up(SE1 + 5, -FO), NN, width=8, lanes=1, oneway=1, nodeA=JE, crosswalkA=False); road('종로1길 남쪽 옆 차로', NS, up(SE1 + 5, FO), width=8, lanes=1, oneway=1, nodeB=JE, crosswalkB=False)
road('종로1길(지하차도 동쪽)', JE, ROT, width=33, sidewalk=6, lanes=6, crosswalkA=False, signalA=False)
road('삼봉로', (-6306.3, -3140.7), K1, width=15, sidewalk=10, signalB=False); road('종로3길', (-6299.0, -2936.5), K2, width=15, sidewalk=15)
road('세종대로23길', W23, J9, width=11, sidewalk=6, lanes=2)
_9 = [J9, P('A4', 346, 570), P('A4', 390, 652), P('A4', 444, 757), P('A5', 494, 100), P('A5', 564, 200), P('A5', 655, 300), P('A5', 764, 402)]
for i, (a, b) in enumerate(zip(_9, _9[1:])): road('새문안로9길', a, b, width=8.4, sidewalk=1, lanes=1, oneway=-1)
road('새문안로9길', _9[-1], X9, width=8.4, sidewalk=1, lanes=1, oneway=-1)
road('새문안로', X, X9, width=50, sidewalk=10, lanes=8); road('새문안로', X9, S5, width=50, sidewalk=10, lanes=8); road('새문안로', S5, (-7127.2, -2692.8), width=42, sidewalk=12, lanes=8)
road('종로', (-6313.9, -2699.4), X, width=36, sidewalk=12, lanes=8)
AL = [P('B3', 853, 156), P('A3', 250, 524), P('A3', 520, 508)]; road('세종문화회관 뒷길(막힌 길)', AL[0], AL[1], width=10, lanes=2); road('세종문화회관 뒷길(막힌 길)', AL[1], AL[2], width=10, lanes=2)
# ── 땅 파기 ──
T = []
def quad(n, s0, s1, h0, h1, hw=HW):
    q = [(s0, -hw, h0), (s1, -hw, h1), (s1, hw, h1), (s0, hw, h0)]; T.append(dict(name=n, pts=[[*r1(up(s, o)), round(h, 2)] for s, o, h in q]))
Y0, Y1 = H(*JW), H(*JE); FL = min(H(*PW), H(*PE)) - DEEP
quad('광화문 지하차도 서쪽 내리막', SW0, 0, Y0, FL); quad('광화문 지하차도', 0, us(PE), FL, FL); quad('광화문 지하차도 동쪽 오르막', us(PE), SE1, FL, Y1)
# 해치마당: 광장에서 지하(광화문역)로 내려가는 넓은 비탈
HA = [P('A4', 906, 285), P('A4', 960, 285), P('A4', 961, 632), P('A4', 907, 632)]; hy = H(*HA[0]) ; HD = 6.4
T.append(dict(name='광화문 지하차도식 해치마당', pts=[[*r1(HA[0]), round(H(*HA[0]) + .3, 2)], [*r1(HA[1]), round(H(*HA[1]) + .3, 2)], [*r1(HA[2]), round(hy - HD, 2)], [*r1(HA[3]), round(hy - HD, 2)]]))
# ── 바닥 조각: 블록 전체에서 길·보도 자리를 뺀다 ──
def cl(o):
    a, b = o['a'], o['b']; c = o.get('curve')
    return LineString([a, b]) if not c else LineString([((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]) for t in [i / 20 for i in range(21)]])
OLD = [((-6612, -3586.5), (-6512, -3561), (-6565.4, -3563.5), 46, 14), ((-6612, -3586.5), (-6733.3, -3651.9), (-6661.9, -3641.1), 47, 7), ((-6733.3, -3651.9), (-6894.6, -3670.7), None, 47, 7)]
allr = R + [dict(name='사직로', a=a, b=b, width=w, sidewalk=s, **({'curve': c} if c else {})) for a, b, c, w, s in OLD]
corr = []
for o in allr:
    if '지하차도' in o['name'] and '위' not in o['name'] and '종로1길' not in o['name']: continue
    corr.append(cl(o).buffer(o['width'] / 2 + o.get('sidewalk', 0) - .25, cap_style='flat' if o.get('sidewalk') else 'flat', join_style='mitre'))
    for e in ('a', 'b'):
        if o['width'] > 12 or '돌아' in o['name'] or '새문안로9길' in o['name'] or '뒷길' in o['name']: corr.append(Point(o[e]).buffer(o['width'] / 2 + min(o.get('sidewalk', 0), 2) - .25))
corr = so.unary_union(corr)
ring = [W5N, (-6733.3, -3651.9), (-6661.9, -3635), ST, (-6565.4, -3563.5), SJ, NN, NS, K1, K2, X, X9, S5, P('B4', 991, 500), P('B4', 975, 300), W23, P('B3', 905, 570), P('B3', 872, 300), P('B3', 850, 40), W8]
block = Polygon(ring); ramp = Polygon([up(SW0, -HW - .3), up(0, -HW - .3), up(0, HW + .3), up(SW0, HW + .3)]); hae = Polygon(HA)
ground = block.difference(corr).difference(ramp).difference(hae).buffer(-.01).buffer(.01)
ground = so.unary_union([g for g in getattr(ground, 'geoms', [ground]) if g.area > 12])
eramp = Polygon([up(us(PE) - 0, -HW - .3), up(SE1, -HW - .3), up(SE1, HW + .3), up(us(PE), HW + .3)])
east = Polygon([up(us(PE) - 30, -22), up(SE1 + 2, -22), up(SE1 + 2, 22), up(us(PE) - 30, 22)]).difference(corr).difference(eramp); east = so.unary_union([g for g in getattr(east, 'geoms', [east]) if g.area > 8])

# ── 바닥 재질 구역(뒤에 적은 것이 위) : (재질, 다각형, 땅에서 뜬 높이) ──
def pg(f, *p): return Polygon(Q(f, *p))
def join(*q): return Polygon([P(*a) for a in q])
FLOOR = .42
gN = max(ground.geoms, key=lambda g: -g.centroid.y)                      # 정부청사 본관 터
gS = [g for g in ground.geoms if g is not gN]
Zn = [('granite', ground, FLOOR)]
def z(m, g, dy=FLOOR, on=None): Zn.append((m, g.intersection(on or ground), dy))
comp = gN.buffer(-1.6)
z('granite2', gN); z('asphalt', join(('A2', 262, 120), ('A2', 660, 140), ('A2', 655, 545), ('A2', 262, 552)), FLOOR + .02, comp); z('asphalt', join(('A1', 20, 760), ('A1', 330, 772), ('A2', 300, 150), ('A2', 0, 140)), FLOOR + .02, comp); z('asphalt', join(('A2', -60, 420), ('A2', 95, 425), ('A2', 90, 560), ('A2', -60, 575)), FLOOR + .02, comp)
LAWN = [join(('A2', 262, 135), ('A2', 340, 135), ('A2', 340, 182), ('A2', 262, 182)), join(('A2', 385, 185), ('A2', 560, 180), ('A2', 600, 290), ('A2', 385, 292)), join(('A2', 262, 360), ('A2', 335, 360), ('A2', 335, 545), ('A2', 262, 545))]
hedge = comp.difference(comp.buffer(-11)); hedge = hedge.difference(join(('A2', 620, 300), ('A2', 720, 300), ('A2', 720, 362), ('A2', 620, 362))).difference(join(('A2', -120, 100), ('A2', 60, 100), ('A2', 60, 175), ('A2', -120, 175)))
for q in LAWN: z('grass', q, FLOOR + .35, comp)
z('grass', hedge, FLOOR + .35)
# 별관 뒤 마당·막힌 길 남쪽
z('asphalt', pg('A3', (30, 385), (262, 388), (262, 500), (30, 503)), FLOOR + .02); z('asphalt', pg('A3', (296, 20), (330, 20), (330, 500), (296, 500)), FLOOR + .02)
# 세종로공원
z('grass', join(('A2', 330, 712), ('A2', 430, 706), ('A2', 470, 800), ('A3', 470, 95), ('A3', 440, 190), ('A3', 440, 290), ('A3', 485, 320), ('A3', 485, 480), ('A3', 340, 488)), FLOOR + .5)
z('deck', pg('A3', (556, 356), (632, 356), (632, 478), (556, 478)), FLOOR + .06); z('grass', Point(P('A3', 616, 182)).buffer(10.5), FLOOR + .5)
# 예술의정원
z('brickP', pg('A4', (128, 250), (300, 235), (318, 300), (318, 415), (190, 425), (165, 400), (135, 330)), FLOOR + .03); z('grass', pg('A4', (48, 160), (108, 165), (130, 260), (160, 330), (150, 400), (95, 430), (60, 420)), FLOOR + .5)
# 광장 잔디·화단
PLANT = [join(('A2', 713, 225), ('A2', 750, 225), ('A2', 750, 405), ('A2', 713, 405)), join(('A2', 712, 435), ('A2', 742, 435), ('A2', 742, 560), ('A2', 712, 560)), join(('A2', 712, 655), ('A2', 806, 640), ('A2', 806, 772), ('A2', 700, 772)),
  pg('A3', (683, 165), (742, 165), (742, 345), (683, 345)), pg('A3', (752, 145), (820, 142), (820, 395), (778, 395), (778, 300), (752, 290)), pg('A3', (706, 470), (732, 470), (732, 540), (706, 540)), pg('A3', (745, 470), (815, 470), (815, 655), (735, 655), (735, 560)), join(('A3', 728, 760), ('A3', 815, 760), ('A4', 815, 145), ('A4', 728, 145)),
  pg('A4', (725, 340), (760, 340), (760, 600), (725, 600)), pg('A4', (780, 330), (815, 330), (815, 600), (780, 600)), pg('A4', (858, 310), (886, 310), (886, 575), (858, 575)),
  join(('A4', 728, 738), ('A4', 780, 738), ('A5', 782, 215), ('A5', 730, 215)), join(('A4', 800, 738), ('A4', 846, 738), ('A5', 848, 310), ('A5', 802, 310))]
for q in PLANT: z('plant', q, FLOOR + .55)
z('grassL', join(('A2', 800, 345), ('A2', 880, 345), ('A2', 874, 545), ('A2', 798, 545)), FLOOR + .08)
z('stoneD', pg('A4', (730, 612), (832, 612), (832, 708), (730, 708)), FLOOR + .02); z('granite', Point(P('A4', 782, 660)).buffer(12.6), FLOOR + .04)
for q in (pg('A3', (816, 360), (830, 360), (835, 735), (821, 735)), pg('A4', (818, 158), (832, 158), (848, 605), (836, 605))): z('stoneD', q.buffer(1.1, join_style='mitre'), FLOOR + .02); z('water', q, FLOOR + .05)
AF = {f: [P(f, 0, 0), P(f, 1000, 0), P(f, 0, 1000)] for f in CY}
g2 = lambda g: [[[list(map(lambda v: round(v, 2), c)) for c in q.exterior.coords[:-1]], [[list(map(lambda v: round(v, 2), c)) for c in h.coords[:-1]] for h in q.interiors]] for q in getattr(g, 'geoms', [g])]
def tri(cell=11):
    """구역마다 위에 덮인 것을 뺀 나머지를 격자로 잘라 세모로 나눈다(땅 굴곡을 따라가게). 올라온 구역은 둘레선도 준다"""
    out = []; upper = Polygon()
    for m, g, dy in reversed(Zn):
        v = g.difference(upper).buffer(-.02).buffer(.02); upper = so.unary_union([upper, g.buffer(.001)])
        if v.is_empty: continue
        t = []; b = v.bounds; P_ = shapely.prepared.prep(v)
        i0, i1, j0, j1 = [int(math.floor(q / cell)) for q in (b[0], b[2], b[1], b[3])]
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                c = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
                if not P_.intersects(c): continue
                k = c if P_.contains(c) else v.intersection(c)
                for q in getattr(k, 'geoms', [k]):
                    if q.geom_type != 'Polygon' or q.area < .02: continue
                    for w in shapely.constrained_delaunay_triangles(q).geoms: t.append([round(a, 2) for p in w.exterior.coords[:3] for a in p])
        out.append(dict(m=m, dy=dy, t=t, ring=g2(shapely.segmentize(g, cell)) if dy > FLOOR + .2 else None))
    return out
if __name__ == '__main__':
    O = r1(P('A3', 560, 700))
    out = dict(O=O, base=round(H(*O), 3), aff=AF, U=dict(PW=PW, UD=UD, UN=UN, SW0=SW0, SPE=us(PE), SE1=SE1, HW=HW, FL=FL, Y0=Y0, Y1=Y1, FO=FO), hae=dict(pts=HA, y=[t for t in T if '해치' in t['name']][0]['pts']), zones=tri(), east=[[round(a, 2) for p in w.exterior.coords[:3] for a in p] for g in getattr(east, 'geoms', [east]) for w in shapely.constrained_delaunay_triangles(shapely.segmentize(g, 11)).geoms], fence=g2(comp.buffer(-.5)), corr=g2(corr.intersection(block.buffer(60)).simplify(.2)))
    json.dump(out, open(HERE + '/layout.json', 'w')); json.dump(dict(roads=R, shapes=T), open(HERE + '/roads.json', 'w'), ensure_ascii=False, indent=0)
    print('원점', O, '높이', out['base'], '지하차도', [round(v, 1) for v in (SW0, us(PE), SE1, FL, Y0, Y1)], '바닥 넓이', round(ground.area), [round(g.area) for g in getattr(ground, 'geoms', [ground])])
    for o in R: print(o['name'], o['a'], o['b'], o['width'])
