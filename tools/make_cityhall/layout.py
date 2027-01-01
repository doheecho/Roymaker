"""서울시청·서울광장 둘레 도로와 블록 안 바닥 자리. 좌표는 모두 raw.
카카오 스카이뷰 캡처(폭 2448px)를 맵 에디터의 네이버 위성(img/editor_naver/sat_wide.webp)에 겹쳐 맞춘 식:
  x = -6749.7246 + 0.2971833 px - 0.0008717 py,  z = -2219.0584 + 0.0001914 px + 0.2999199 py   (상관 0.67, 1raw 안팎)"""
import json, os
import shapely, shapely.affinity as sa
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import shapely.ops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE + '/../../'
def px(x, y): return (-6749.7246 + .2971833 * x - .0008717 * y, -2219.0584 + .0001914 * x + .2999199 * y)
LEVEL = -30.3                                    # 시청 블록과 둘레 길의 땅 높이(실제 서울광장 둘레는 거의 평평하다)
# ── 도로 ──
# AE = 삼성본관 구역이 놓은 서소문로 사거리
A0 = (-6497.2, -2504.2); A1 = (-6500, -2156); A19 = (-6497.5, -2089); A2 = (-6497, -1990); A3 = (-6487, -1895); J = (-6490, -1795); AE = (-6457, -1633.8)
K = (-6240, -1982); E1 = (-6147.5, -1981.7); E2 = (-5737.3, -1991); L = (-6308, -1794); M = (-6222, -2146); P = (-6130, -2137.5); N0 = (-6181.8, -2483.2)
R = []
def road(n, a, b, w, s, ln, **o): R.append(dict(name=n, a=a, b=b, width=w, sidewalk=s, lanes=ln, **o))
NO = dict(signalA=False, crosswalkA=False); NB = dict(signalB=False, crosswalkB=False)
road('세종대로', A0, A1, 44, 16, 8, **NB); road('세종대로', A1, A2, 43, 16, 8); road('세종대로(서울광장 앞)', A2, (-6492, -1943), 48, 16, 10, curve=(-6496.4, -1966)); road('세종대로(서울광장 앞)', (-6492, -1943), A3, 50, 15, 10, curve=(-6487.6, -1920)); road('세종대로(서울광장 앞)', A3, J, 52, 14, 10, curve=(-6486.5, -1850)); road('세종대로', J, AE, 50, 12, 8, curve=(-6488, -1715), **NO)
road('서울광장 남쪽 길', J, L, 49, 10, 10, **NB); road('을지로(서울광장 동쪽)', L, K, 41, 10, 8, curve=(-6281, -1882), **NB); road('을지로', K, E1, 31, 12, 6); road('을지로', E1, E2, 30, 12, 6, **NO)
road('소공로', L, (-6181.2, -1616.2), 30, 10, 6, **NO)
road('무교로', N0, (-6193, -2400), 14, 6, 3, oneway=-1); road('무교로', (-6193, -2400), (-6207, -2290), 15, 6, 3, oneway=-1); road('무교로', (-6207, -2290), M, 16, 7, 3, oneway=-1, curve=(-6214, -2220)); road('무교로', M, K, 17, 8, 3, oneway=-1, curve=(-6226, -2050))
road('세종대로20길', A1, (-6320, -2156), 15, 5, 4); road('세종대로20길', (-6320, -2156), M, 14, 5, 4, curve=(-6262, -2152)); road('남대문로9길', M, P, 13, 5, 2, crosswalkA=True, signalA=True)
road('남대문로9길', P, (-6020, -2128.5), 11, 5, 2); road('남대문로9길', (-6020, -2128.5), (-5735, -2104), 11, 5, 2, curve=(-5880, -2112))
road('을지로1길', P, (-6129, -2084), 9, 2, 2, oneway=-1); road('을지로1길', (-6129, -2084), (-6146, -2050), 9, 2, 2, oneway=-1, curve=(-6130, -2064)); road('을지로1길', (-6146, -2050), E1, 9, 2.5, 2, oneway=-1); road('을지로 남쪽 골목(프레지던트호텔 옆)', E1, (-6146, -1862), 9, 3, 2)
W19 = [A19, px(521, 438), px(226, 445), px(70, 412)]
for a, b in zip(W19, W19[1:]): road('세종대로19길', a, b, 8, 4, 2)
DS = [(-6489, -1766), px(385, 1446), px(284, 1428), px(205, 1429), px(20, 1447)]
for a, b in zip(DS, DS[1:]): road('덕수궁길', a, b, 8, 4, 1, oneway=1)
OLD = [((-6498.3, -1925.9), (-6504.1, -1788.7)), ((-6282.9, -1759.6), (-6316.1, -1776.3)), ((-6504.1, -1788.7), (-6573.7, -1471.2)), ((-6504.1, -1788.7), AE), ((-6229.1, -1980.9), (-6316.1, -1776.3)), ((-6316.1, -1776.3), (-6504.1, -1788.7)), ((-6181.8, -2483.2), (-6171.6, -2357.3)), ((-6171.6, -2357.3), (-6167.6, -2172.1)), ((-6167.6, -2172.1), (-6183.7, -1981.8)),
       (A0, (-6498.3, -1925.9)), ((-6229.1, -1980.9), (-6183.7, -1981.8)), ((-6183.7, -1981.8), E2), ((-6181.2, -1616.2), (-6282.9, -1759.6))]
def line(o):
    a, b, c = o['a'], o['b'], o.get('curve')
    return LineString([a, b]) if not c else LineString([tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in (0, 1)) for t in [k / 24 for k in range(25)]])
# ── 땅: 가운데는 평평하게, 둘레 띠에서 원래 땅으로 이어진다(높이를 안 적은 꼭짓점 = 원래 땅) ──
def shapes():
    x0, x1, z0, z1 = -6530, -6205, -2182, -1750; X0, X1, Z0, Z1 = -6640, -6120, -2275, -1660; n = 6; S = []
    S.append(('서울시청 터', [[x0, z0, LEVEL], [x1, z0, LEVEL], [x1, z1, LEVEL], [x0, z1, LEVEL]]))
    lp = lambda a, b, t: round(a + (b - a) * t, 1)
    def side(nm, i0, i1, o0, o1):
        for k in range(n):
            t, u = k / n, (k + 1) / n; f = lambda p, q, t: [lp(p[0], q[0], t), lp(p[1], q[1], t)]
            S.append((f'서울시청 둘레 {nm}{k + 1}', [[*f(i0, i1, t), LEVEL], [*f(i0, i1, u), LEVEL], f(o0, o1, u), f(o0, o1, t)]))
    side('북', (x0, z0), (x1, z0), (X0, Z0), (X1, Z0)); side('동', (x1, z0), (x1, z1), (X1, Z0), (X1, Z1)); side('남', (x1, z1), (x0, z1), (X1, Z1), (X0, Z1)); side('서', (x0, z1), (x0, z0), (X0, Z1), (X0, Z0)); return S
# ── 시청 GLB 자리: 신청사를 스카이뷰 자리에 놓고, 서울광장 묶음만 실제 자리(신청사보다 서쪽)로 옮긴다 ──
SC, CX, CZ = 1.46, -6340.3, -2010.0                # 배율, GLB 원점
LIFT = .45                                            # 블록 바닥을 땅에서 띄우는 높이(보도 윗면과 같게)
EXIT5 = (-6464, -1988, -4.3)                          # 시청역 5번 출구 자리와 방향
LAWN = (-6381.0, -1909.6)                             # 잔디 타원 가운데(스카이뷰)
DX, DZ = (LAWN[0] - CX) / SC - 4, (LAWN[1] - CZ) / SC - 54         # GLB 안에서 광장 묶음을 옮기는 양(원래 가운데 4, 54)
mb = lambda x0, z0, x1, z1: box(CX + SC * x0, CZ + SC * z0, CX + SC * x1, CZ + SC * z1)          # 모델 좌표 네모 → raw
BLD = unary_union([mb(-54, -90, 62, -7), mb(-58, -32, 22, 7), mb(24, -7, 48, 6)])
el = lambda x, z, a, b: sa.scale(Point(x, z).buffer(1, 24), a, b)
OVAL = el(*LAWN, 33.8 * SC, 40.8 * SC)
def hole(under):                                        # 둘레 길 안쪽 블록. under = 보도 밑으로 파고드는 폭
    corr = unary_union([line(o).buffer(o['width'] / 2 + o['sidewalk'] - under, cap_style='round' if o['width'] > 12 else 'flat') for o in R])
    return min((Polygon(h) for g in getattr(corr, 'geoms', [corr]) for h in g.interiors if Polygon(h).contains(Point(CX, CZ))), key=lambda g: g.area)
block = hole(.3)
# ── 화단(스카이뷰의 나무·풀 자리). 나머지는 돌바닥 ──
BEDS = [el(-6441, -1868, 11, 17), box(-6462, -2139, -6430, -2086), box(-6415, -1846, -6325, -1832), Polygon([(-6303, -1948), (-6284, -1951), (-6290, -1905), (-6300, -1870), (-6324, -1870), (-6312, -1915)]), box(-6296, -2000, -6262, -1982), box(-6436, -1996, -6404, -1982), box(-6378, -1996, -6346, -1982)]
KIOSK = mb(-30.3 + DX, 81.8 + DZ, -21.8 + DX, 86.2 + DZ)
pave = block.difference(OVAL.buffer(3)).difference(KIOSK.buffer(3)).difference(BLD.buffer(1.5)).buffer(-1.6); beds = []
for b in BEDS:
    q = b.intersection(pave).buffer(-1.5).buffer(1.5); beds += [g for g in getattr(q, 'geoms', [q]) if not g.is_empty and g.area > 25]
tree = block.buffer(-4).difference(OVAL.buffer(5)).difference(BLD.buffer(4))          # 광장 나무·볼라드가 설 수 있는 자리
TREES = [(-6452, -2130), (-6440, -2122), (-6451, -2110), (-6439, -2102), (-6452, -2093), (-6446, -1872), (-6441, -1860), (-6398, -1839), (-6362, -1839), (-6335, -1839)]      # 스카이뷰에서 나무가 우거진 화단
mo = lambda p: [round((p[0] - CX) / SC, 3), round((p[1] - CZ) / SC, 3)]
def tri(g): return [[mo(p) for p in t.exterior.coords[:3]] for t in shapely.constrained_delaunay_triangles(g).geoms]
def rings(g): return [[mo(p) for p in r.coords[:-1]] for r in [g.exterior, *g.interiors]]
if __name__ == '__main__':
    # 시청삼거리 서쪽 모퉁이: 게임 도로는 거의 곧게 이어지는 모퉁이에 보도를 안 깔아서 바닥판으로 메운다
    a, c, b = (-6244.8, -2002), (-6250.5, -1989.5), (-6263.1, -1980.3); q = [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in (0, 1)) for t in [k / 10 for k in range(11)]]
    block = hole(3).union(Polygon(q + [(-6273, -1983), (-6285, -2000), (-6262, -2012), (-6249, -2008)])); g = block.difference(unary_union(beds))
    tr = []
    for x, z in json.load(open(HERE + '/plaza_trees.json')):           # [원래 모델 x, z] → 옮긴 뒤 보도·잔디에 걸리면 가까운 빈자리로
        p = Point(CX + SC * (x + DX), CZ + SC * (z + DZ)); q = p if tree.contains(p) else shapely.ops.nearest_points(tree, p)[0]; tr.append([round((q.x - p.x) / SC, 2), round((q.y - p.y) / SC, 2)])
    json.dump(dict(DX=DX, DZ=DZ, ground=tri(g), edge=rings(block), beds=[dict(t=tri(b), r=rings(b), i=tri(b.buffer(-.5)), ir=rings(b.buffer(-.5))) for b in beds], trees=tr), open(HERE + '/layout.json', 'w'))
    print('블록', [round(v) for v in block.bounds], '건물이 보도에 걸친 넓이', round(BLD.difference(block).area, 1), '잔디', round(OVAL.difference(block).area, 1), '화단', [round(b.area) for b in beds], '옮긴 나무', sum(map(any, tr)))
