# 사용자 GLB(101~109동)를 스카이뷰 지붕 자리에 맞추는 값 → warp.json. AN = GLB 안에서 정면이 남쪽에서 돌아간 각도, BOX = 그 각도를 풀었을 때 몸통 x·z 범위(m)
from layout import *
AN = {'101': -1.3, '105': -1.3, '107': -1.3, '102': -90, '104': -90, '103': -43.8, '109': -43.8, '106': 44.2, '108': 43.3}
BOX = {**{k: (-16.2, 16.2, -6.95, 6.9) for k in ('101', '105', '107')}, **{k: (-24.1, 24.1, -6.7, 6.7) for k in ('102', '104')}, **{k: (-17.2, 17.2, -7.5, 7.7) for k in ('103', '109')}, '106': (-14.1, 14.1, -6.6, 6.7), '108': (-26.2, 26.2, -6.8, 7.1)}
o = {}
for k, q in RC.items():
    p = [np.array(v, float) for v in q]; u = p[1] - p[0]; L = np.hypot(*u) * KP / S; D_p = (np.hypot(*(p[3] - p[0])) + np.hypot(*(p[2] - p[1]))) / 2 * KP / S; x0, x1, z0, z1 = BOX[k]; c = sum(p) / 4; o[k] = dict(pre=0, an=AN[k], b=[round((x0 + x1) / 2, 2), round((z0 + z1) / 2, 2)], rot=round(degrees(atan2(u[1], u[0])), 3), sx=[round(L / (x1 - x0), 3)] * 2, sz=[round(D_p / (z1 - z0), 3)] * 2, at=[round(float(v), 2) for v in D(*c)], h=BASE[k])
    print(k, 'm', round(L, 1), round(D_p, 1), o[k])
json.dump(o, open(os.path.join(HERE, 'warp.json'), 'w'), indent=0)
