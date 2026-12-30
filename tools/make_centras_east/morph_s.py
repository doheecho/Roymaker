# 남쪽 상가 GLB 3개(이미 게임에 있던 것)를 스카이뷰 외곽선에 맞춘다: python3 morph_s.py 풀어놓은폴더 출력폴더
# 벽 마디를 새 외곽선으로 옮기고, 간판·기둥·출입구는 가장 가까운 벽을 따라가게 한다. 무늬 폭은 새 길이에 맞춰 다시 센다
import sys; from morph import *; import mapbox_earcut as ec
def chain(V, A):                                         # 외곽선 마디 V와 닻 [(GLB점, E점)] → 새 외곽선. 닻 사이는 닻끼리 잇는 닮음으로
    V = np.asarray(V, float); ix = [int(np.argmin(np.hypot(*(V - a).T))) for a, _ in A]; T = W([b for _, b in A]); Q = np.zeros_like(V); n = len(V)
    for (i, a), (j, b) in zip(zip(ix, T), zip(ix[1:] + [ix[0] + n], np.r_[T[1:], T[:1]])):
        p, q_ = V[i], V[j % n]; u, v = q_ - p, b - a; z = complex(*v) / complex(*u)
        for k in range(i, j): w = z * complex(*(V[k % n] - p)); Q[k % n] = a + (w.real, w.imag)
    return Q
class Outline:
    def __init__(s, V, Q):
        s.V, s.Q = np.asarray(V, float), np.asarray(Q, float); n = len(V); s.N = n; s.U = np.r_[s.V[1:], s.V[:1]] - s.V; s.R = np.r_[s.Q[1:], s.Q[:1]] - s.Q; s.L = np.hypot(*s.U.T); s.M = np.hypot(*s.R.T); s.X = aff(s.V, s.Q); s.path = Path(s.V)
    def near(s, p):
        d = p - s.V; t = np.clip((d * s.U).sum(1) / np.maximum(s.L ** 2, 1e-9), 0, 1); e = np.hypot(*(d - s.U * t[:, None]).T); i = int(np.lexsort((-s.L, np.round(e, 2)))[0]); return i, e[i]
    def facet(s, i, P):                                  # 벽 i의 틀로: 길이 쪽은 새 길이 비율, 바깥쪽은 그대로
        u, r = s.U[i] / s.L[i], s.R[i] / s.M[i]; d = P - s.V[i]; a, b = d @ u, d @ np.array((-u[1], u[0])); return s.Q[i] + np.outer(a * s.M[i] / s.L[i], r) + np.outer(b, (-r[1], r[0]))
    def vert(s, P):                                      # 벽 마디에 붙은 넓은 조각: 정점마다
        o = np.zeros_like(P)
        for k, p in enumerate(P):
            d = np.hypot(*(s.V - p).T); j = int(d.argmin())
            if d[j] < .02: o[k] = s.Q[j]; continue
            i, e = s.near(p); o[k] = s.facet(i, p[None])[0] if e < 1.2 else p @ s.X[:2] + s.X[2]
        return o
def ring(G, names, y0):                                  # 벽 노드들의 밑변을 이어 외곽선 만들기
    E_ = []
    for n, p, P, I, N, U in G.prims():
        if re.match(names, n) and 'Roof' not in n and 'Slab' not in n:
            for a, b in I.reshape(-1, 3)[:, [0, 1]].tolist() + I.reshape(-1, 3)[:, [1, 2]].tolist() + I.reshape(-1, 3)[:, [2, 0]].tolist():
                if abs(P[a, 1] - P[b, 1]) < .01 and P[a, 1] < y0 + .05: q_, r_ = P[a, [0, 2]], P[b, [0, 2]]; np.hypot(*(q_ - r_)) > 1e-3 and E_.append((tuple(np.round(q_, 2)), tuple(np.round(r_, 2))))
    nx = {}; [nx.setdefault(a, set()).add(b) for a, b in E_]; [nx.setdefault(b, set()).add(a) for a, b in E_]; K = list(nx)
    m = {}                                               # 0.06m 안쪽으로 떨어진 끝점은 한 점으로
    for a in K: m[a] = next((b for b in m.values() if hypot(a[0] - b[0], a[1] - b[1]) < .06), a)
    g = {}; [g.setdefault(m[a], set()).add(m[b]) for a in K for b in nx[a] if m[a] != m[b]]; s = next(iter(g)); R_ = [s, next(iter(g[s]))]
    while True:
        c = [x for x in g[R_[-1]] if x != R_[-2]]
        if not c or c[0] == s: break
        R_.append(c[0])
    return np.array(R_)
def orient(V, first, second): i = int(np.argmin(np.hypot(*(V - first).T))); V = np.roll(V, -i, 0); j = int(np.argmin(np.hypot(*(V - second).T))); return V if j <= len(V) / 2 else np.roll(V[::-1], 1, 0)
import re
def work(k, G, grp, uvn, ctr, out, ymap=None):            # grp: [(이름 정규식 또는 None, Outline)]
    al = []
    for m in G.J['meshes']: m['primitives'] = [] if m.get('name', '').startswith('SE_Atrium') else m['primitives']
    for n, p, P, I, N, U in G.prims():
        O = P.astype(float); P0 = P[:, [0, 2]].astype(float); c = comps(P, I)
        for i in np.unique(c):
            m = np.where(c == i)[0]; v = P0[m]; ce = (v.min(0) + v.max(0)) / 2; sz = np.ptp(v, axis=0).max(); o = next((g for r, g in grp if r and re.match(r, n)), None) or min((g for r, g in grp if not (r or '').startswith('=')), key=lambda g: 0 if g.path.contains_point(ce) else g.near(ce)[1])
            j, e = o.near(ce)
            if k == '센트라스129' and re.match(r'(Ramp|Sign_주차장)', n): b_ = (-62.2, -18.3) if ce[0] < -30 else (31.5, -26.8); j = o.near(np.array(b_))[0]; e = 0
            if re.match(uvn[1], n): q_ = ap(o.X, v)
            elif re.match(r'(.*Roof|.*Slab|.*Parapet|.*Cap$|.*Crown$|Wall_|Podium_[a-z]|T1\d\d_(Facade|Crown|Core))', n) and sz > 6 and not n.startswith('Pavilion'): q_ = o.vert(v)
            elif e < 14 and sz < 60: q_ = o.facet(j, v)
            else: q_ = ap(o.X, v)
            O[np.ix_(m, [0, 2])] = q_
        if ymap: O[:, 1] = np.where([bool(re.match(ymap[0], n))] * len(O), ymap[1](O[:, 1]), O[:, 1])
        if U is not None and re.match(uvn[0], n): o = next((g for r, g in grp if r and re.match(r, n)), grp[-1][1]); e_ = np.zeros(o.N); e_[7] = 12 * (n[0] == 'T'); cu = np.r_[0, np.cumsum(o.L + e_)]; cq = np.r_[0, np.cumsum(o.M + e_)]; f = uvn[2] if n[0] == 'T' else 8.0; U[:, 0] = np.interp(U[:, 0] * f, cu, cq) / f; n[0] == 'P' and n.endswith('w129') and print('무늬 한 바퀴', cu[-1] / 8)
        if re.match(r'(Podium_RoofGarden|Podium_B1_Slab|T1\d\d_Roof|Roof_|B1Slab_)', n):      # 지붕·바닥 판은 새 외곽선으로 다시 나눈다
            o = next((g for r, g in grp if r and re.match(r, n)), None) or min((g for _, g in grp), key=lambda g: g.near(P0.mean(0))[1] if not g.path.contains_point(P0.mean(0)) else 0); y = float(P[0, 1]); A = o.Q; T = ec.triangulate_float64(A, np.array([len(A)], np.uint32)).reshape(-1, 3); up = 'Slab' not in n
            a = A[T[:, 1]] - A[T[:, 0]]; b = A[T[:, 2]] - A[T[:, 0]]; w = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; T = np.where(((w > 0) == up)[:, None], T[:, [0, 2, 1]], T); PP = np.c_[A[:, 0], np.full(len(A), y), A[:, 1]]; UU = None if U is None else A / 8; G.put_prim(p, PP, T.ravel(), UU); al.append((n, p)); continue
        P[:] = O; N is not None and N.__setitem__(slice(None), normals(O, I)); al.append((n, p))
    c = (np.array(ctr) - (OX, OZ)) / S; done = set()
    for _, p in al: a = p['attributes']['POSITION']; v = G.view(a); a in done or (v[:, 0].__isub__(c[0]), v[:, 2].__isub__(c[1])); done.add(a)
    G.save(f'{out}/{k}.glb'); CTR[k] = [round(float(v), 1) for v in ctr]; print(k, CTR[k])
if __name__ == '__main__':
    src, out = sys.argv[1:3]; cf = os.path.dirname(os.path.abspath(__file__)) + '/place_s.json'; CTR = {}
    # ── 129·130동 ──
    G = Glb(f'{src}/센트라스129.glb'); V = orient(ring(G, 'Podium_(w129|wRec|nwRamp|n129|ncEast|nDrum|n130P|n130|e130|se130|atr|atrE|pavE|pavS|pavW|sConc|sConn|s129)$', -4.5), (-60.5, 20.3), (-64.7, 15.5))
    A = [((-60.5, 20.3), (1494, 1113)), ((-64.7, 15.5), (1491.2, 1100)), ((-64, 2), (1512, 1040)), ((-69.7, -9.5), (1537, 948)), ((-69.6, -10.4), (1541, 938)), ((-65.2, -15.2), (1552, 931.5)), ((-59.3, -21.4), (1578, 922)), ((-56, -24.9), (1596, 916.5)), ((-53.5, -25.7), (1603, 915.8)), ((-26, -20), (1680, 943.2)), ((2, -11), (1738, 964)),
         ((3.3, -12.5), (1742, 959)), ((7.6, -17.2), (1757, 944)), ((9.4, -19.2), (1763, 926)), ((13.3, -21.8), (1777, 887.5)), ((23.6, -25.5), (1802, 884.3)), ((27.1, -26.3), (1811, 883.7)), ((35.9, -27.3), (1833, 883.4)), ((40.5, -27.8), (1850, 883.3)), ((43.5, -28.1), (1860, 883.3)), ((46.4, -28.4), (1870, 883.2)), ((50.6, -28.7), (1885, 883.2)), ((56, -29.2), (1905, 883.2)), ((60, -29.5), (1922, 883.1)), ((60.5, -29.5), (1950, 883)), ((66.2, -24.5), (1964.5, 897)), ((67.7, 6.5), (1965.5, 1136)), ((60.6, 15.2), (1951, 1150.5)),
         ((44, 18), (1866, 1153.4)), ((42, 10), (1857, 1151)), ((33, 10), (1828, 1174)), ((33, 24), (1819, 1200)), ((30, 27), (1809, 1209)), ((17, 27), (1766, 1200)), ((14.5, 25.1), (1757, 1195)), ((12.3, 17.2), (1738, 1158)), ((10.8, 16), (1732, 1152)), ((-12.8, 16), (1672, 1132)), ((-14.6, 17), (1664, 1136)), ((-17.1, 21.4), (1638, 1157)), ((-19.8, 22.9), (1630, 1161.3)), ((-28.5, 22.3), (1599, 1150)), ((-33.5, 22), (1583, 1144.5))]
    pod = Outline(V, chain(V, A)); f = lambda *q_: np.array(q_, float)
    t9 = Outline(f((-58, 14), (-24, 14), (-24, -2), (-22, -2), (-22, -11), (-27, -17), (-32, -17), (-37, -11), (-46, -11), (-51, -17), (-56, -17), (-61, -11), (-61, -2), (-58, -2)), W([(1506.9, 1099.9), (1645.4, 1150.3), (1659.6, 1115.7), (1661.1, 1006.2), (1705.8, 990.4), (1699.5, 952.7), (1672.1, 954.2), (1648.5, 965.3), (1631.2, 965.3), (1606, 916.5), (1577.7, 938.5), (1573, 943.2), (1591, 976), (1519.5, 1070)]))
    t0 = Outline(f((31.2, 11.6), (63.5, 1.1), (58.2, -15.1), (60.1, -15.7), (57.4, -24.3), (50.8, -28.4), (46, -26.9), (43.1, -19.6), (35.5, -17.2), (28.9, -21.3), (24.1, -19.8), (21.2, -12.5), (24, -4), (25.9, -4.6)), W([(1813.8, 1093.6), (1961.1, 1093.6), (1961.1, 1060.6), (1931.2, 944.8), (1961.1, 921.2), (1941.3, 888.1), (1898.8, 914.9), (1906.6, 934.7), (1874.5, 933.8), (1883, 913.3), (1845.2, 887.2), (1820.1, 921.2), (1850, 943.2), (1813.8, 1060.6)]))
    work('센트라스129', G, [('T129_', t9), ('T130_', t0), (None, pod)], (r'(T1\d\d_Facade|Podium_(?!Roof|B1|Para|129))', r'T1\d\d_(Mech|Solar|Sky)', 12.0), D(1735, 1030), out)
    # ── 153타워 줄 ──
    G = Glb(f'{src}/센트라스153타워.glb'); w1 = Outline(f((-64, -.75), (-64, -15.75), (-16.5, -15.8), (-16.5, -.3)), W([(597.6, 941.3), (597.6, 891), (778.6, 891), (778.6, 941.3)])); w2 = Outline(f((-16.5, 0), (-16.5, -12.2), (11.5, -10), (10.5, 5)), W([(779, 941.5), (779, 897.2), (877.7, 897.2), (877.7, 955.4)]))
    w3 = Outline(f((13, 6.5), (16.8, -12.3), (31.1, -9.4), (30.3, -5.9), (54.1, -1), (54.9, -4.5), (63.4, -2.8), (59.5, 16)), W([(887.9, 972.1), (900.5, 899.7), (963.4, 912), (962.5, 918), (1040, 932), (1060, 932.5), (1101.9, 941.3), (1064, 1005)]))
    work('센트라스153타워', G, [(r'(Wall_153|Roof_153|B1Slab_153|Parapet_153|T153|Notch)', w1), (r'(Wall_5f|Roof_5f|B1Slab_5f|Parapet_5f)', w2), (r'(Wall_nob|Roof_nob|B1Slab_nob|Parapet_nob|Nob|Cont|East_)', w3)], ('^@', r'(T153_(Penthouse|Solar)|Nob_Penthouse)', 1), D(850, 945), out)
    L_ = Glb(f'{out}/센트라스153타워.glb')                # CU·쉐보레 건물 앞은 왕십리로가 0.9m 높다: 그 건물만 들어 올린다(ground.py NOBY와 같은 값)
    for n, p, P, I, N, U in L_.prims():
        k = np.zeros(len(P), bool); c = comps(P, I); x = np.array([P[c == j, 0].mean() for j in range(c.max() + 1)]) if c.max() < 400 else None; k = (x[c] > 9 if x is not None else P[:, 0] > 9); P[k, 1] += 1.4 / 1.56
    L_.save(f'{out}/센트라스153타워.glb')
    # ── 교보·베스티안 ──
    G = Glb(f'{src}/베스티안병원.glb'); V = orient(ring(G, r'Wall_sam', -8), (-34.1, 8.5), (-35.9, 5.7)); b1 = Outline(V, chain(V, [((-34.1, 8.5), (1121, 1028)), ((-35.9, 5.7), (1115, 1020)), ((-32.1, -11.7), (1136, 959)), ((-29.2, -13.5), (1144, 954.5)), ((-10.5, -9.4), (1219.3, 973.4)), ((-15.4, 12.7), (1199.5, 1047.7))]))
    b2 = Outline(f((-27.4, -13.5), (-25.3, -22.9), (-12.8, -20.1), (-14.9, -10.8)), W([(1138.7, 941.3), (1147.5, 912), (1219.9, 927.1), (1212.7, 960.2)])); b3 = Outline(f((-9.5, 14), (-3.4, -13.4), (17.3, -8.8), (11.2, 18.6)), W([(1229.4, 1032.6), (1257.7, 937.5), (1333.3, 946), (1304.9, 1051.4)])); b4 = Outline(f((11.5, 17.4), (16.9, -7), (33.9, -3.3), (28.4, 21.2)), W([(1313.3, 1026.6), (1333.8, 951.1), (1392.6, 965.3), (1371.5, 1040.8)]))
    work('베스티안병원', G, [(r'(Wall_sam|Roof_sam|B1Slab_sam|Parapet_sam|KIA|Sam_|Kyobo|Sign_(Kyobo|KIA|Samteo|교보|Sam_|삼터)|Totem_Samteo)', b1), (r'(Wall_anx|Roof_anx|B1Slab_anx|Parapet_anx|Anx|Sign_(별관|Anx))', b2), (r'(Wall_bes|Roof_bes|B1Slab_bes|Parapet_bes|Bes_|Sbux|Sign_(STAR|베스|건강|재건|성인|북측_P)|Totem_Best)', b3), (r'(Wall_low|Roof_low|B1Slab_low|Parapet_low|Low_|Sign_(동관|OLIVE|올리브|북측_E))', b4)], ('^@', r'(Kyobo|Sign_Kyobo|Bes_Penthouse)', 1), D(1250, 985), out, ('.', lambda y: np.where((y < 0) & (y > -4.2), y * .62, np.where(y <= -4.2, y + 1.6, y))))
    json.dump(CTR, open(cf, 'w'), ensure_ascii=False)
