# 바닥: 산책로·마당 구역을 나누고 나머지는 숲 바닥. 높이는 모두 layout.TF 한 장의 면이라 이음매가 없다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f, m))
turf = FIELD; dt = Point(HOME[0] + 14 * S * cos(pi / 4), HOME[1] + 14 * S * sin(pi / 4)); BS = 18.29 * S; _sq = lambda a, b: Polygon([(HOME[0] + a, HOME[1] + a), (HOME[0] + b, HOME[1] + a), (HOME[0] + b, HOME[1] + b), (HOME[0] + a, HOME[1] + b)])
add('mound', dt.buffer(2.6 * S), TF, 'clay'); add('home', Point(HOME).buffer(3.4 * S).intersection(FIELD), TF, 'clay'); add('infield', _sq(3, BS - 3).difference(dt.buffer(2.7 * S)).buffer(-3).buffer(3), TF, 'grass')
add('dirt', dt.buffer(15.2 * S).intersection(Polygon([(HOME[0] - 4, HOME[1] - 4), (HOME[0] + 200, HOME[1] - 4), (HOME[0] + 200, HOME[1] + 200), (HOME[0] - 4, HOME[1] + 200)])).intersection(FIELD), TF, 'clay'); add('turf', FIELD.buffer(-5), TF, 'grass')
add('lawn', LAWN, TF, 'grass'); add('gate', GATEB, TF, 'sand'); add('bed', WATER.buffer(4.6), TF, 'dirt')
for d in PD: add('pad', d['g'], TF, d['m'])
for p in PT: add('path', p['l'].buffer(p['w'] / 2), TF, p['m'])
add('yard', SITE, TF, 'forest')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
