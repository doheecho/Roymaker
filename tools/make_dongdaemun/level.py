# 둘레 큰길 높이를 다시 쟀을 때(natural_new.json: 이 블록 땅 자료를 끈 게임에서 뽑은 getTerrainY) 부지 가장자리를 새 길 높이에 잇고 안쪽 40 raw에 걸쳐 원래 땅으로 돌아가게 한다
import sys; from layout import *; from scipy.spatial import cKDTree
n = json.load(open(os.path.join(HERE, 'natural.json'))); a = np.array(n.get('r0', n['r'])).reshape(n['nz'], n['nx']); b = np.array(json.load(open(sys.argv[1]))['o']).reshape(a.shape)
gx, gz = np.meshgrid(n['x0'] + n['c'] * np.arange(n['nx']), n['z0'] + n['c'] * np.arange(n['nz'])); P = np.c_[gx.ravel(), gz.ravel()]
road = shapely.contains_xy(unary_union([r.buf(-1.5) for r in ROADS]), *P.T); T = cKDTree(P[road]); d = np.clip(b - a, -2, 2).ravel()[road]; dist_, i = T.query(P, k=6); w = 1 / (dist_ + .5) ** 2; e = (d[i] * w).sum(1) / w.sum(1)
out = np.where(road, (b.ravel()), a.ravel() + e * np.clip(1 - dist_[:, 0] / 40, 0, 1)); n['r0'] = a.ravel().round(2).tolist(); n['r'] = out.round(2).tolist(); n.pop('o', None); json.dump(n, open(os.path.join(HERE, 'natural.json'), 'w'), separators=(',', ':')); print('바뀐 폭', np.round(np.percentile(out - a.ravel(), [1, 50, 99]), 2))
