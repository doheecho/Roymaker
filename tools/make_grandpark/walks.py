# 관람객이 걷는 길: 포장된 길 위에서 들를 곳끼리 가장 가까운 길을 찾아 glb_walks.js에 넣는다
import heapq
from ground import *
from scipy.ndimage import distance_transform_edt
C = 2.; bx_ = SITE.bounds; gx0, gz0 = bx_[0], bx_[1]; GW_, GH_ = int((bx_[2] - gx0) / C) + 1, int((bx_[3] - gz0) / C) + 1
RG = regions() if callable(regions) else regions
_u = unary_union([g for n, g in RG if n in ('path', 'brick', 'gran', 'conc', 'play')]).difference(unary_union([g.buffer(1) for k, g in BL.items() if k != 'gate'])); _x, _z = np.meshgrid(gx0 + C * np.arange(GW_), gz0 + C * np.arange(GH_)); OKM = shapely.contains_xy(_u, _x, _z); DT = distance_transform_edt(OKM) * C
COST = np.where(OKM, 1 + 2.5 / np.maximum(DT, 1), 60.)                  # 길 가운데를 좋아하고, 잔디는 꼭 필요할 때만
def near(p): i, j = int(round((p[0] - gx0) / C)), int(round((p[1] - gz0) / C)); return j, i
def route(a, b):
    s, t = near(a), near(b); D = {s: 0.}; PR = {}; q = [(0., s)]
    while q:
        d, u = heapq.heappop(q)
        if u == t: break
        if d > D[u]: continue
        for dj, di, w in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            v = (u[0] + dj, u[1] + di)
            if not (0 <= v[0] < GH_ and 0 <= v[1] < GW_): continue
            n = d + w * (COST[v] + COST[u]) / 2
            if n < D.get(v, 1e18): D[v] = n; PR[v] = u; heapq.heappush(q, (n, v))
    P = [t]
    while P[-1] != s: P.append(PR[P[-1]])
    return [(gx0 + C * i, gz0 + C * j) for j, i in P[::-1]]
ST = dict(정문앞=(440, 1228), 정문=(524, 1222), 분수=(FTN[0] + 70, FTN[1] + 40), 상상나라=Z1((470, 560))[0], 꿈마루=Z1((700, 700))[0], 숲속의무대=Z1((800, 940))[0], 식물원=B((200, 720))[0], 팔각당=(1615, 1180), 열대동물관=B((330, 560))[0], 맹수마을=B((500, 720))[0], 바다동물관=D((495, 130))[0], 놀이동산=Z2((510, 420))[0], 후문=(2364, 842), 아차산역=(2700, 690), 아트센터=D((315, 330))[0], 구의문=Z4((694, 500))[0], 놀이터=Z3((950, 200))[0], 회전목마=Z2((470, 250))[0])
WAY = [('정문앞', '정문', 4), ('정문', '분수', 5), ('분수', '상상나라', 4), ('분수', '꿈마루', 4), ('꿈마루', '숲속의무대', 3), ('분수', '숲속의무대', 3), ('숲속의무대', '식물원', 3), ('식물원', '열대동물관', 3), ('열대동물관', '맹수마을', 4), ('맹수마을', '바다동물관', 3), ('숲속의무대', '팔각당', 3), ('팔각당', '열대동물관', 3), ('팔각당', '놀이동산', 4), ('놀이동산', '회전목마', 4), ('놀이동산', '후문', 4), ('후문', '아차산역', 4), ('바다동물관', '아트센터', 3), ('아트센터', '구의문', 3), ('맹수마을', '후문', 3), ('놀이터', '식물원', 3)]
def walks():
    out = []
    for a, b, w in WAY:
        P = LineString(route(L(*ST[a]), L(*ST[b]))).simplify(1.2); n = max(1, round(P.length / 10)); V = [P.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]; A_ = np.array(V); y = hgt(A_[:, 0], A_[:, 1]) / S; out.append(dict(name=f'{a}~{b}', kind='plaza', w=w, pts=[[round(float(x), 2), round(float(h), 2), round(float(z), 2)] for (x, z), h in zip(V, y)]))
    return out
if __name__ == '__main__':
    W_ = walks()
    for q in W_: p = np.array(q['pts']); L_ = LineString(p[:, [0, 2]]); print(q['name'], round(L_.length), 'm, 포장 밖', round(L_.difference(_u.buffer(1.5)).length, 1), '연못 위', round(L_.intersection(unary_union([g[0] if isinstance(g, tuple) else g for g in WAT.values()])).length, 1))
