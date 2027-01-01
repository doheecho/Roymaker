# 바닥: 산책로·마당·철쭉밭을 나누고 나머지는 숲 바닥. 높이는 모두 layout.TF 한 장의 면이라 이음매가 없다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f, m))
PK = {p['n']: p for p in PT}; PG = lambda n: PK[n]['l'].buffer(PK[n]['w'] / 2)
LAWNH = KID((288, 294), (440, 202), (512, 268), (324, 364)); PGREEN = Point(PICT).buffer(12.2); BEDS = [G_(*A(*q)) for q in (((1062, 744), (1100, 738), (1112, 770), (1072, 800)), ((1120, 736), (1150, 732), (1150, 800), (1116, 788)), ((1162, 732), (1200, 736), (1204, 770), (1164, 806)))]
add('path', PG('피크닉 둘레길'), TF, 'bgpv'); add('lawn', LAWNH, TF, 'grass'); add('green', PGREEN, TF, 'rubberd'); [add('bed', b, TF, 'dirt') for b in BEDS]; add('pond', POND, TF, 'dirt')
for d in PD: add('pad', d['g'], TF, d['m'])
for p in PT: add('path', p['l'].buffer(p['w'] / 2), TF, p['m'])
for w in WATERS: add('creek', w['l'].buffer(w['w'] * .5 + 1.6), TF, 'rough' if w['n'] == '실개천' else 'dirt')
add('azal', FIELD, TF, 'azalea'); add('lawn', G_(*B((458, 96), (560, 90), (600, 250), (760, 250), (760, 400), (560, 430), (455, 440))).difference(FIELD), TF, 'grass'); add('lawn', G_(*A((50, 210), (290, 210), (420, 400), (400, 560), (330, 650), (255, 780), (200, 830), (50, 770))), TF, 'grass')
add('yard', SITE, TF, 'forest')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
