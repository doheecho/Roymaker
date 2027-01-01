# 바닥: 산책로·마당 구역을 나누고 나머지는 숲 바닥. 높이는 모두 layout.TF 한 장의 면이라 이음매가 없다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f, m))
for d in PD: add('pad', d['g'], TF, d['m'])
for p in PT: add('path', p['l'].buffer(p['w'] / 2), TF, p['m'])
add('yard', SITE, TF, 'forest')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
