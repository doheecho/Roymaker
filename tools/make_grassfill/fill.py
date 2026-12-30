# 원래 지형이 드러난 틈을 잔디로 덮는 GLB — python3 fill.py 재온자료.json 출력.glb 원점x 원점z  x0,z0,x1,z1 [x0,z0,x1,z1 …]
# 재온 자료(probe.js): 게임을 위에서 내려다본 높이와 "맨 위에 보이는 것"의 번호(0 없음, 1 원래 지형, 그 밖은 길·건물·모델)
# 네모 안에서 지형이 드러난 자리를 찾아, 둘레 길·보도·모델의 끝 높이를 잇는 매끈한 면을 만든다. 솟은 지형은 그 위로 덮는다.
import sys, os, json, base64, numpy as np
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('../make_xi', '../make_daehyun')]
from kit import *; import btex
from scipy import ndimage as nd
_t, _c = btex.textures(); TX.update(_t)
J = json.load(open(sys.argv[1]))[0]; ox, oz = map(float, sys.argv[3:5]); BOX = [tuple(map(float, a.split(','))) for a in sys.argv[5:]]; r = J['res']; S9 = 1.56
a = np.frombuffer(base64.b64decode(J['px']), np.uint8).reshape(J['h'], J['w'], 4)[::-1]; H = (a[..., 0] + a[..., 1] / 255.) / 255. * (J['top'] - J['bot']) + J['bot']; I = a[..., 2]
zz, xx = np.mgrid[0:J['h'], 0:J['w']]; xx = J['x0'] + (xx + .5) * r; zz = J['z0'] + (zz + .5) * r; IN = np.zeros(I.shape, bool)
for x0, z0, x1, z1 in BOX: IN |= (xx > x0) & (xx < x1) & (zz > z0) & (zz < z1)
bare = nd.binary_closing(I <= 1, iterations=2) & IN; lb_, n = nd.label(bare); sz = nd.sum(bare, lb_, range(1, n + 1)) * r * r; M = np.isin(lb_, 1 + np.where(sz > 3)[0]) & IN
tuck = nd.binary_dilation(M, iterations=3) & ~M & (I > 1); loc = nd.median_filter(H, 9); solid = tuck & (np.abs(H - loc) < 1.2)      # 길·보도 밑으로 살짝 밀어 넣을 띠
near = nd.distance_transform_edt(~M, return_indices=True)[1]; ST_ = np.isin(I, [2 + i for i, s_ in enumerate(J['names'][:250]) if s_.startswith('static-cell')]); hz = nd.maximum_filter(np.where(ST_, H, -99.), 33); solid &= ST_ | (H < hz + 1.5)   # 건물 벽·지붕은 기준으로 삼지 않는다
F = M | tuck; free = F & ~solid; V = np.where(solid, H - .07, np.nan); q = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); V = V[q[0], q[1]]
low = np.where(M & (I == 1), H + .08, -99.); near_e = nd.distance_transform_edt(M) * r; low = np.where(near_e < .45, -99., nd.maximum_filter(low, 3))      # 둘레 바로 옆은 길 높이를 따른다
W = F.astype(float)
for k in range(6000):                                    # 팽팽한 막: 이웃 평균, 지형보다 낮아지지 않게
    N = C = 0.
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): w = np.roll(W, d, ax); N = N + np.roll(V, d, ax) * w; C = C + w
    T = np.where(C > 0, N / np.maximum(C, 1), V); V = np.where(free, np.maximum(V + 1.6 * (T - V) if k < 0 else T, low), V)
_b = ~ (H < V + .02) & M & (I == 1); print('덮은 넓이', round(float(M.sum()) * r * r), '높이', round(float(V[M].min()), 1), round(float(V[M].max()), 1), '남은 지형이 더 높은 곳', int(((I == 1) & M & (H > V + .02)).sum()))
st = 2; G.clear(); t = TX['grass'][1]; vx = lambda i, j: ((J['x0'] + (j + .5) * r - ox) / S9, V[i, j] / S9, (J['z0'] + (i + .5) * r - oz) / S9)
FF = nd.binary_dilation(F, iterations=1); VV = np.where(F, V, np.nan); qq = nd.distance_transform_edt(~F, return_distances=False, return_indices=True); V = V[qq[0], qq[1]]; nt = 0
for i in range(0, J['h'] - st, st):
    for j in range(0, J['w'] - st, st):
        if not F[i:i + st + 1, j:j + st + 1].all(): 
            if not F[i:i + st + 1, j:j + st + 1].any() or F[i:i + st + 1, j:j + st + 1].mean() < .45: continue
        A, B, C_, D_ = vx(i, j), vx(i + st, j), vx(i + st, j + st), vx(i, j + st); uv = lambda p: ((p[0]) / t[0], (p[2]) / t[1])
        for T_ in ((A, B, C_), (A, C_, D_)): tri('grass', *T_, [uv(p) for p in T_]); nt += 1
# 이웃 삼각형끼리 빛이 이어지게 꼭짓점 법선을 고른다
P, Nn = G['grass'][0], G['grass'][1]; acc = {}
for p, n_ in zip(P, Nn): k = tuple(np.round(p, 3)); acc[k] = acc.get(k, 0) + np.array(n_)
G['grass'][1][:] = [tuple(acc[tuple(np.round(p, 3))] / np.linalg.norm(acc[tuple(np.round(p, 3))])) for p in P]
save(sys.argv[2], 'GrassFill'); print('삼각형', nt); i0, j0 = int((oz - J['z0']) / r), int((ox - J['x0']) / r); print('원점 땅', round(float(H[i0, j0]), 2), '번호', int(I[i0, j0]))
