# 바닥 구역: 성곽 순성길 밑 → 마당 → 산책로 → 성곽 옆 풀밭 → 숲 바닥. 모든 구역은 성곽 줄에서 안팎으로 나눠 높이가 섞이지 않게 한다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
reg = []
def add(n, g, m, sd=None, f=None):                      # sd: True 안 / False 밖 / None 둘 다(성곽 줄에서 나눔)
    g = g if g.is_valid else g.buffer(0)
    for i, h in ((True, TFI), (False, TFO)):
        if sd is None or sd == i: reg.append((n, g.intersection(INP) if i else g.difference(INP), f or h, m))
WB_ = unary_union(WALLS); GZ_ = unary_union([Point(p).buffer(GW / 2) for p in GP]); ENDS_ = [Point(w.coords[k]) for w in WALLS for k in (0, -1)]
# 에디터 성곽은 안쪽 0.7~3.8 raw에 화단·순성길이 딸려 있다 → 그 밑은 조금 낮춰 바닥이 비치지 않게
add('bed', WB_.buffer(3.7, cap_style=2).difference(GZ_), 'dirt', True, lambda x, z: TFI(x, z) - .35)
for p in PT:
    if p['i'] is None and p['w'] < 6: add('path', p['l'].buffer(p['w'] / 2), p['m'])
for d in PD:
    if d['n'] != '계단 아래': add('pad', d['g'], d['m'], d['i'])
for p in PT:
    if p['i'] is None and p['w'] >= 6: add('path', p['l'].buffer(p['w'] / 2), p['m'])
for m in ('asphalt', None):
    for p in PT:
        if p['i'] is not None and (p['m'] == 'asphalt') == (m == 'asphalt'): add('path', p['l'].buffer(p['w'] / 2), p['m'], p['i'])
add('pad', next(d['g'] for d in PD if d['n'] == '계단 아래'), 'paver', False)
# 큰길 옆 띠는 보도처럼 포장, 성곽 둘레와 흥인지문공원은 잔디
add('side', KEEPB.buffer(5).difference(INP.buffer(0)).intersection(box(-2099.4, -3005.4, -1979.6, -2905.2)), 'paver', False)
add('lawn', WB_.buffer(15), 'grass'); add('lawn', box(-2289.1, -3220.9, -1979.6, -2905.2), 'grass', True); add('lawn', box(-2158.9, -3306.1, -2039.6, -2905.2), 'grass', False)
_lawn = [(-2153.9, -3306.1), (-2119.1, -3230.9), (-2179.1, -3230.9)]
add('yard', SITE, 'forest')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']).replace('ST = 2;', 'ST = 4;'))
def FLR(x, z): return TF(x, z)                           # 걷는 바닥(성곽 밑 낮춘 자리는 빼고)
