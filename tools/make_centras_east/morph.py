# 동 GLB(111~126)를 스카이뷰 건물 자리에 맞춘다: python3 morph.py 풀어놓은폴더 출력폴더 [동…] — 조각(연결 성분)마다 어느 부분인지 정하고 그 부분의 아핀으로 옮긴다
import sys, os
from fit import *; from glbio import *
from matplotlib.path import Path
q = lambda cx, cy: (lambda *p: np.array([((x - cx) / 6.4, (y - cy) / 6.4) for x, y in p]))
W = lambda pts: (np.array(D_(*pts)) - (OX, OZ)) / S       # E → m(원점 OX,OZ)
def aff(P, Q):                                           # 최소제곱 아핀(점 3개 이상): Q = P·A + t
    P = np.asarray(P, float); X = np.linalg.lstsq(np.c_[P, np.ones(len(P))], np.asarray(Q, float), rcond=None)[0]; return X
def sim(P, Q, s=None):                                   # 회전 + 크기 하나(s를 주면 그 크기로)
    P, Q = np.asarray(P, float), np.asarray(Q, float); a, b = P.mean(0), Q.mean(0); u, v = P - a, Q - b; c, d = (u * v).sum(), (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]).sum(); k = s or hypot(c, d) / (u ** 2).sum(); t = atan2(d, c); R_ = k * np.array([[cos(t), sin(t)], [-sin(t), cos(t)]]); return np.vstack([R_, b - a @ R_])
ap = lambda X, p: p @ X[:2] + X[2]
box = lambda a, b, c, d: np.array([(a, c), (b, c), (b, d), (a, d)], float)
def bx(g, e): return aff(box(*g), W(box(*e)))              # GLB 네모(m) → E 네모
class Parts:                                             # [(고를 네모·다각형(m) 또는 None, 아핀)] 차례로 보고 처음 맞는 것
    def __init__(s, L): s.L = [(None if g is None else Path(g), X) for g, X in L]
    def __call__(s, n, P, c): return next(ap(X, P) for g, X in s.L if g is None or g.contains_point(c))
class Knots:                                             # 축에 나란한 동(123~126): 서쪽 줄(가게 위)·연결부·본동을 따로 마디표로
    def __init__(s, *Z): s.Z = Z
    def __call__(s, n, P, c):
        for x1, kx, kz in s.Z:
            if c[0] < x1: f = lambda v, k: np.interp(v, k[0], k[1]) + np.where(v < k[0][0], (v - k[0][0]) * S / .3965 / S, 0) + np.where(v > k[0][-1], (v - k[0][-1]) * S / .3965 / S, 0); return W(np.c_[f(P[:, 0], kx), f(P[:, 1], kz)])
k_ = lambda *p: tuple(zip(*p))
F = {}
for k in ('113', '114', '115', '119', '120', '122'): A, t, *_ = solve(k); F[k] = Parts([(None, np.vstack([A.T, t]))])
# ── ㄷ자 111, ㅁ자 112 ──
g = q(200, 200); r = lambda a, b, c, d, g=g: g((a, c), (b, c), (b, d), (a, d))
S1 = bx((*g((147, 281))[0][[0]], g((359, 0))[0][0], g((0, 281))[0][1], g((0, 349))[0][1]), (829.6, 970.6, 763.5, 811.7)); N1 = bx((g((211, 0))[0][0], g((353, 0))[0][0], g((0, 65))[0][1], g((0, 129))[0][1]), (883.1, 967.2, 616.2, 659.7))
L1 = bx((g((147, 0))[0][0], g((211, 0))[0][0], g((0, 62))[0][1], g((0, 121))[0][1]), (833.7, 883.1, 612, 651.8)); W1 = bx((g((87, 0))[0][0], g((148, 0))[0][0], g((0, 124))[0][1], g((0, 276))[0][1]), (799.1, 843.2, 667.5, 750))
F['111'] = Parts([(r(107, 150, 86, 129), bx((*g((108, 88))[0][[0]], g((148, 0))[0][0], g((0, 88))[0][1], g((0, 127))[0][1]), (819.5, 843.2, 640.8, 668))), (r(107, 150, 270, 313), bx((g((108, 0))[0][0], g((148, 0))[0][0], g((0, 272))[0][1], g((0, 311))[0][1]), (810.1, 843.2, 749.8, 780))),
    (r(20, 135, 20, 129), sim(g((36, 81), (86, 32), (131, 77), (82, 127)), W([(779.9, 629.8), (815.5, 603), (831.9, 625), (813.9, 655)]), 1.0)), (r(20, 135, 278, 380), sim(g((28, 315), (57, 372), (130, 336), (102, 280)), W([(774.6, 784.9), (793.5, 818), (828.1, 794.4), (809.2, 761.3)]), .97)),
    (r(40, 150, 120, 281), W1), (r(140, 212, 20, 135), L1), (r(205, 370, 20, 135), N1), (None, S1)])
g2 = q(600, 200); B2 = lambda a, b, c, d: (g2((a, 0))[0][0], g2((b, 0))[0][0], g2((0, c))[0][1], g2((0, d))[0][1]); r2 = lambda a, b, c, d: r(a, b, c, d, g2)
F['112'] = Parts([(r2(518, 545, 82, 125.5), aff(r2(508, 551, 84, 124), W(E('A7', (512, 418), (596, 404), (608, 540), (500, 540))))), (r2(518, 545, 276, 318), bx(B2(508, 551, 277, 316), (1035.8, 1063.2, 761, 791.8))),
    (r2(440, 551.2, 40, 124.6), aff(r2(466, 551, 52, 124), W(E('A7', (468, 332), (582, 416), (518, 518), (380, 415))))), (r2(440, 551.2, 276.6, 360), aff(r2(466, 551, 277, 351), W(E('A8', (393, 185), (517, 99), (581, 204), (457, 290))))),
    (r2(430, 556, 124, 277), bx(B2(481, 551, 124, 277), (1014.4, 1063.5, 663, 763))), (r2(540, 780, 0, 130), aff(r2(551, 760, 52, 124), W(E('A7', (604, 372), (1045, 347), (1058, 492), (603, 535))))), (None, bx(B2(551, 760, 277, 351), (1062.6, 1204.8, 768.2, 816.4)))])
CUT = {'112': (g2((551.1, 0))[0][0], lambda z: z == z)}      # 이 x에서 잘라 끝부분을 꺾는다
# ── X자 116·117·118·121: 날개마다 따로 ──
def xshape(k, cx, cy, core, real, wings):                  # core: GLB 가운데(px)와 실제 가운데(E), wings: [(방향 범위 도), GLB 바깥 두 모서리, 실제 두 모서리, 길이 맞춤?]
    G = q(cx, cy); X0 = sim(np.vstack([G(*w[1]) for w in wings]), W([p for w in wings for p in w[2]]), 1.0); c0 = G(core)[0]; t = W([real])[0]; X0 = np.vstack([X0[:2], t - c0 @ X0[:2]]); L = []
    for (a0, a1), a, b, ln in wings: P, Q = G(*a), W(b); m, n = P.mean(0), Q.mean(0); X = aff(np.vstack([P, c0 + (m - c0) * .25]), np.vstack([Q, t + (n - t) * .25])) if ln else sim(P, Q, 1.0); L.append((a0, a1, X))
    def f(n, P, c):
        d = c - c0; a = degrees(atan2(d[1], d[0])) % 360
        if hypot(*d) > 4.6 and not n.startswith(('Hub', 'NEnt', 'Decal_NorthCore', 'NCore', 'Neck')): return next((ap(X, P) for u, v, X in L if u <= a < v or u <= a - 360 < v), ap(X0, P))
        return ap(X0, P)
    f.X0 = X0; return f
F['116'] = xshape('116', 600, 600, (601, 590), E('B2', (515, 245)), [((196, 270), [(493, 515), (553, 471)], E('B2', (273, 88), (372, 0)), 1), ((270, 360), [(680, 489), (726, 548)], E('B2', (700, 27), (795, 143)), 1), ((0, 90), [(709, 622), (647, 668)], E('B2', (685, 325), (548, 415)), 0), ((90, 196), [(536, 652), (489, 592)], E('B2', (455, 408), (345, 283)), 0)])
F['117'] = xshape('117', 1000, 600, (1000, 592), E('B3', (548, 200)), [((180, 270), [(872, 553), (916, 492)], E('B3', (265, 103), (362, -26)), 1), ((270, 340), [(1042, 470), (1104, 514)], E('B3', (663, -80), (783, 8)), 1), ((-20, 90), [(1110, 588), (1066, 650)], E('B3', (723, 212), (622, 340)), 0), ((90, 180), [(955, 669), (891, 627)], E('B3', (533, 355), (395, 270)), 0)])
F['118'] = xshape('118', 1400, 600, (1400, 590), E('A11', (1030, 575)), [((180, 270), [(1277, 533), (1333, 477)], E('A11', (757, 485), (843, 365)), 1), ((270, 360), [(1467, 477), (1522, 533)], E('A11', (1140, 317), (1255, 402)), 1), ((0, 90), [(1482, 650), (1415, 700)], E('A11', (1203, 595), (1103, 725)), 0), ((90, 180), [(1385, 700), (1318, 650)], E('A11', (1005, 738), (868, 645)), 0)])
F['121'] = xshape('121', 1000, 1000, (1000, 985), E('A12', (185, 150)), [((180, 270), [(877, 933), (933, 877)], [(1339.6, 758.2), (1371.6, 725.8)], 1), ((270, 360), [(1067, 877), (1122, 933)], [(1465.4, 726.4), (1497.5, 760.4)], 1), ((0, 90), [(1082, 1050), (1015, 1100)], [(1471.7, 814.8), (1431.8, 849.4)], 0), ((90, 180), [(985, 1100), (918, 1050)], [(1403.4, 849.4), (1365.7, 814.8)], 0)])
# ── 왕십리로길 동쪽 줄 123~126 ──
MX = (598.9, 647.1)
F['123'] = Knots((-6.2, k_((-18, MX[0]), (-6.4, MX[1])), k_((-16.8, 618.1), (-5, 646.5), (5, 694.3), (16.8, 737.7))), (-3.25, k_((-6.4, 647.1), (-3.2, 658.7)), k_((-6.2, 650.2), (7.2, 704.4))), (99, k_((-3.2, 658.1), (17.6, 741.5)), k_((-9, 640.2), (-5.4, 654.3), (5.6, 697.4))))
F['124'] = Knots((-7.7, k_((-19.5, MX[0]), (-7.9, MX[1])), k_((-21, 409.2), (3, 489.7), (17.8, 538.5), (21, 548.9))), (-4.35, k_((-7.9, 647.1), (-4.3, 658.7)), k_((-.8, 473.1), (16.5, 527.5))), (99, k_((-4.3, 658.1), (19.5, 740)), k_((-1.6, 469.3), (2, 482), (16.5, 532.2))))
F['125'] = Knots((-6.8, k_((-19, MX[0]), (-7, MX[1])), k_((-21.5, 239.2), (-5.8, 287.3), (5.2, 336.1), (21.5, 389.6))), (-3.35, k_((-7, 647.1), (-3.3, 658.7)), k_((-6.6, 270), (5.8, 325.1))), (99, k_((-3.3, 658.1), (19.3, 740)), k_((-9.6, 265.9), (-6.2, 277.8), (5.8, 328.3))))
F['126'] = Knots((-4.3, k_((-16.5, MX[0]), (-4.5, MX[1])), k_((-17.5, 58.2), (-10.5, 85), (1.5, 133.8), (22, 198.3))), (-1.05, k_((-4.5, 647.1), (-1, 658.7)), k_((-13.2, 65.2), (1.5, 122.8))), (99, k_((-1, 658.1), (20, 740)), k_((-13.6, 65.2), (-10.8, 76.4), (1.8, 126.5))))
DROP = {k: r'^(MC_|Shop|Comm|C0_|C1_N_Low|C3_S_Low|C3_South_Low|C3_SEStair|Col_|Park|Guard|Bay|Monge|Centlas_126_C1North)' for k in ('123', '124', '125', '126')}; DROP['123'] += '|^MD_B1F'
CTR = {}                                                 # 게임에 놓을 자리(raw): 옮긴 뒤 평면의 가운데
def clip(P, I, U, x0, zf):                               # x = x0 면에서 자른다(zf(z)인 조각만)
    T = I.reshape(-1, 3); o, u = [], []
    for t in T:
        p, w = P[t].astype(float), U[t].astype(float); s = p[:, 0] - x0
        if not zf(p[:, 2]).all() or (s >= -1e-3).all() or (s <= 1e-3).all(): o.append(p[None]); u.append(w[None]); continue
        for sg in (1, -1):
            a, b = [], []
            for i in range(3):
                j = (i + 1) % 3
                if s[i] * sg >= 0: a.append(p[i]); b.append(w[i])
                if s[i] * s[j] < 0: f = s[i] / (s[i] - s[j]); a.append(p[i] + (p[j] - p[i]) * f); b.append(w[i] + (w[j] - w[i]) * f)
            for i in range(1, len(a) - 1): o.append(np.array([[a[0], a[i], a[i + 1]]])); u.append(np.array([[b[0], b[i], b[i + 1]]]))
    P = np.concatenate(o).reshape(-1, 3); return P, np.arange(len(P)), np.concatenate(u).reshape(-1, 2)
def run(k, src, out):
    G = Glb(f'{src}/{k}.glb'); al = []
    for n, p, P, I, N, U in G.prims():
        Q = P.copy().astype(float); J_ = I.copy(); U_ = U
        if k in CUT and U is not None or k in CUT: Q, J_, U_ = clip(Q, J_, U if U is not None else np.zeros((len(Q), 2)), *CUT[k])
        c = comps(Q, J_) if k not in CUT else comps(np.c_[Q[:, 0], Q[:, 1] + np.repeat((Q[:, 0].reshape(-1, 3).mean(1) < CUT[k][0]) * 5000., 3), Q[:, 2]], J_)
        O = Q.copy()
        for i in np.unique(c): m = c == i; v = Q[m][:, [0, 2]]; O[m][:, 0]; O[np.ix_(m, [0, 2])] = F[k](n, v, (v.min(0) + v.max(0)) / 2)
        if k in CUT: G.put_prim(p, O, J_, U_ if U is not None else None)
        else: P[:] = O; N is not None and N.__setitem__(slice(None), normals(O, J_))
        al.append((n, p, O))
    A = np.concatenate([o for *_, o in al]); H = A[A[:, 1] > min(12, A[:, 1].max() * .6)]; c = np.round((H.min(0) + H.max(0))[[0, 2]] / 2 * S * 10) / 10 / S
    for m in G.J['meshes']:
        for p in m['primitives']: v = G.view(p['attributes']['POSITION']); v[:, 0] -= c[0]; v[:, 2] -= c[1]
    G.save(f'{out}/{k}.glb'); CTR[k] = [round(float(c[0] * S + OX), 1), round(float(c[1] * S + OZ), 1)]; print(k, CTR[k], np.round(np.ptp(H, axis=0), 1))
if __name__ == '__main__':
    H_ = os.path.dirname(os.path.abspath(__file__)); cf = H_ + '/place.json'; CTR = json.load(open(cf)) if os.path.exists(cf) else {}
    for k in sys.argv[3:] or F: run(k, sys.argv[1], sys.argv[2])
    json.dump(CTR, open(cf, 'w'))
