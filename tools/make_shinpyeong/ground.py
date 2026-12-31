# 바닥 구역(광장·주차장·화단). 이 블록은 단이 없어 모든 바닥이 둘레 길 높이(원래 지형)를 그대로 따른다
from layout import *
import mapbox_earcut as ec
from shapely import prepared
OUT = lambda x, z: outer(x, z) + .62                     # 게임 보도(+.45)와 겹치는 자리가 깜빡이지 않게 조금 높다
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
hp = lambda f, x, y: float(np.ravel(f(np.array([D(x, y)[0]]), np.array([D(x, y)[1]])))[0])
reg = []; add = lambda n, g, m: reg.append((n, g if g.is_valid else g.buffer(0), OUT, m))
for k, g in B.items(): add('bld', g.buffer(-.4), 'conc')
# 장충단로 앞 광장, 맥스타일 뒤뜰, 남평화 앞, 가운데 주차장, 가게 앞
PLANTER = [G_((840, 855), (863, 852), (875, 895), (873, 905), (853, 908))]
for g in PLANTER: add('lawn', g, 'grass')
RAMP = G_((1216, 860), (1240, 860), (1240, 945), (1216, 945)); add('ramp', RAMP, 'asphalt')
add('lawn', G_((1140, 822), (1176, 818), (1236, 812), (1238, 852), (1212, 858), (1212, 948), (1165, 916), (1120, 868)), 'grass')
add('plaza', G_((735, 575), (870, 575), (868, 680), (900, 830), (985, 1000), (1130, 1110), (1240, 1160), (1240, 1240), (1000, 1110), (735, 960)), 'dpave'); add('plaza', G_((1034, 812), (1140, 812), (1140, 850), (1090, 850), (1036, 860)), 'rbrickp2')
add('walk', BLK['max'], 'paver')
add('lot', G_((1262, 762), (1345, 756), (1345, 800), (1262, 800)), 'asphalt'); add('lot', G_((1455, 735), (1606, 728), (1606, 780), (1455, 795)), 'asphalt'); add('lot', G_((1648, 704), (1797, 698), (1797, 740), (1648, 765)), 'asphalt'); add('yard', G_((1602, 548), (1698, 562), (1760, 577), (1797, 584), (1797, 614), (1618, 618), (1602, 600)), 'asphalt')
add('front', G_((1020, 744), (1440, 736), (1440, 790), (1020, 800)), 'mall'); add('alley', G_((730, 532), (1440, 541), (1440, 566), (1015, 580), (1015, 760), (730, 560)), 'asphalt'); add('walk', BLK['north'], 'paver')
add('lot', G_((1282, 824), (1560, 816), (1572, 846), (1282, 854)), 'asphalt'); add('front', G_((1280, 850), (1600, 845), (1600, 900), (1280, 900)), 'conc'); add('walk', BLK['jeil'], 'paver'); add('walk', BLK['kh'], 'paver')
used = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); q = p if used is None else p.difference(used); q = q.buffer(-.03).buffer(.03); used = p if used is None else used.union(p)
    for g in geoms(q): REG.append((n, g.simplify(.08), f, m))
shapely.prepare(SITE)
def gha(x, z): return OUT(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)))
gh = lambda x, z: float(gha(x, z)[0])
def earcut(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if P.intersects(k): yield from geoms(k if P.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__': print(len(REG), round(SITE.difference(used).area, 2), {k: [round(float(v), 1) for v in np.percentile(gha(*np.array(g.exterior.coords).T), (0, 100))] for k, g in B.items()})
