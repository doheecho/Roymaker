# 바닥: 동 앞마당(단)·주차장·경사로를 겹치지 않게 나누고, 남은 땅은 매끈하게 잇는다. 길보다 훨씬 높거나 낮은 가장자리는 옹벽이 된다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
G_ = lambda *q: Polygon(P_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
NR = lambda n: (lambda x, z: RD[n].h(x, z) + .45)
KG = lambda m, *q: Polygon([K(m, *p) for p in q]); KB = lambda m, a, b, c, d: KG(m, (a, c), (b, c), (b, d), (a, d))      # 카카오 캡처 px로 적은 다각형 · 네모
WEST = json.load(open(os.path.join(HERE, 'west.json')))
# 단: 이름 → (범위, 높이, 블록)
PADS = {'p501': (KG('A', (100, 230), (352, 280), (324, 406), (215, 372), (165, 412), (110, 440)), 5.0, 'b5'), 'p5': (KB('A', 60, 700, 200, 860), 7.6, 'b5'),
        'p303': (KG('A', (130, 620), (432, 755), (402, 878), (330, 864), (250, 832), (188, 800)), 1.5, 'b3'), 'p302': (KG('A', (188, 800), (250, 832), (330, 864), (402, 878), (426, 930), (400, 1062), (345, 1088), (225, 1050)), -7.0, 'b3'),
        'p305': (KG('A', (432, 755), (700, 720), (700, 900), (585, 1086), (425, 1080), (400, 1062), (426, 930), (402, 878)), 1.5, 'b3'), 'p301': (KG('A', (215, 1050), (345, 1088), (400, 1062), (425, 1080), (585, 1086), (585, 1330), (215, 1330)), -14.0, 'b3'),
        'p207': (KB('B', 480, 760, 120, 472), -8.6, 'b2'), 'p205': (KB('B', 480, 760, 472, 700), -14.0, 'b2'), 'proof': (KB('B', 490, 620, 540, 690), -20.6, 'bp'), 'p202': (KB('B', 590, 800, 690, 903), -17.0, 'b22'), 'p201': (KB('C', 150, 470, 38, 260), -16.6, 'b22'),
        'p111': (KB('B', 600, 900, -60, 134), 0.0, 'b1'), 'p110': (KB('B', 700, 960, 134, 330), -4.5, 'b1'), 'p108': (KB('B', 740, 1030, 330, 538), -9.0, 'b1'), 'p105': (KB('B', 740, 1060, 538, 738), -12.8, 'b1'), 'p103': (KG('B', (740, 738), (1080, 738), (1080, 1082), (870, 1082)), -15.4, 'b1'), 'pkg': (KG('C', (505, 219), (680, 219), (680, 420), (505, 420)), -14.4, 'b1'),
        'pgate': (Polygon([(490, 840), (560, 840), (566, 912), (520, 900), (490, 890)]), -14.3, 'b1'), 'mall': (BX(1080, 1240, 960, 1166).intersection(box(0, 0, json.load(open(os.path.join(HERE, 'mall.json')))['o'][0] + 10 * S, 999)), -30.2, 'bm'), 'edison': (KB('B', 515, 596, 706, 794), -22.4, 'bm'), 'hana': (KB('B', 505, 596, 794, 960), -32.4, 'bm'),
        'plib': (box(60, 44, 140, 112), 11.2, 'bw1'), 'pkid': (box(60, 112, 140, 176), 9.8, 'bw1'), 'pisr': (Polygon([(WEST[2][3] + 1.6 * a, WEST[2][4] + 1.6 * b) for a, b in ((.4, -23.5), (14.2, 17.8), (.6, 22.6), (-13.6, -18.6))]), -15.0, 'bk')}
# 옹벽이 서는 비탈(길 옆 폭 3)만 길 높이로 잡아 주는 자리: (길, 블록)
VERGE = [('서쪽 진입로2', 'bk'), ('난계로 옆길', 'bw1'), ('서쪽 순환로3', 'bm'), ('상가 뒷길', 'bm'), ('서쪽 순환로2', 'bp')]
# 드나드는 길: (마디들, 폭) — 큰길 옆에서 시작하면 그 길 높이, 단 위면 그 단 높이에서 고르게 이어진다
KL_ = lambda m, *q: [K(m, *p) for p in q]
DRIVE = [(KL_('A', (150, 432), (190, 398), (240, 392)), 10), (KL_('A', (350, 318), (328, 384), (322, 402)), 10), (KL_('A', (500, 518), (468, 535), (432, 552)), 10), (KL_('A', (440, 753), (426, 800), (412, 850), (420, 888)), 10), (KL_('A', (195, 842), (240, 856), (300, 876)), 10), (KL_('B', (262, 90), (258, 170), (300, 212), (352, 232)), 9), (KL_('B', (538, 300), (470, 270)), 9),
         (KL_('B', (751, 223), (690, 223)), 9), (KL_('B', (752, 329), (680, 329)), 9), (KL_('B', (752, 533), (680, 535)), 9), (KL_('B', (757, 716), (700, 716), (650, 724)), 9), (KL_('B', (788, 755), (772, 775), (770, 800)), 9), (KL_('C', (451, 145), (424, 140), (406, 112)), 8), (KL_('B', (652, 43), (712, 42)), 9), (KL_('B', (735, 178), (782, 154)), 9), (KL_('B', (751, 349), (800, 349)), 9), (KL_('B', (752, 553), (800, 554)), 9), (KL_('B', (876, 855), (930, 853)), 9), (KL_('C', (451, 94), (512, 96)), 9), (KL_('C', (530, 200), (540, 246)), 9), (KL_('B', (546, 542), (556, 572), (557, 600)), 8)]
LOTS = {'p5': [KG('A', (205, 376), (225, 360), (308, 392), (322, 396), (402, 434), (404, 462), (380, 520), (440, 548), (418, 582), (506, 618), (494, 645), (396, 602), (378, 618), (352, 604), (368, 574), (255, 526), (258, 488), (284, 446), (276, 424), (198, 392))], 'p501': [KG('A', (228, 345), (305, 377), (300, 392), (218, 358))],
        'p302': [KG('A', (212, 846), (335, 886), (322, 912), (292, 980), (290, 1050), (248, 1046), (242, 960), (262, 905), (205, 868))], 'p301': [KG('B', (265, 200), (332, 218), (356, 164), (482, 210), (470, 248), (548, 276), (538, 300), (400, 264), (300, 230))], 'p305': [KG('B', (412, -20), (440, 22), (532, 62), (520, 118), (490, 172), (466, 172), (400, 142), (396, 100), (424, 40)).difference(KG('B', (446, 64), (504, 90), (478, 140), (430, 118)))],
        'p207': [KB('B', 596, 745, 196, 258), KB('B', 560, 682, 330, 466).difference(KB('B', 594, 636, 364, 426))], 'proof': [KB('B', 526, 592, 566, 674)], 'p205': [KB('B', 604, 692, 530, 648)], 'p202': [KB('B', 628, 696, 716, 862), KB('B', 752, 788, 770, 872)], 'p201': [KG('C', (316, 82), (432, 82), (436, 128), (392, 134), (326, 118))],
        'p111': [KB('B', 690, 848, 24, 72)], 'p110': [KB('B', 770, 842, 142, 266)], 'p108': [KB('B', 774, 928, 335, 468).difference(KB('B', 828, 884, 368, 424))], 'p105': [KB('B', 770, 944, 540, 682).difference(KB('B', 828, 892, 576, 630))], 'p103': [KB('B', 905, 986, 838, 888), KB('B', 928, 968, 796, 846), KB('C', 502, 561, 84, 218)], 'pkg': [KB('C', 516, 628, 224, 262)]}
# 주차 칸 줄: (뒤쪽 줄의 두 끝, 칸이 뻗는 쪽) — 카카오 지도의 빗금 자리
ROWS = [('A', (228, 345), (302, 376), 1), ('A', (212, 386), (268, 408), -1), ('A', (300, 398), (372, 432), 1), ('A', (258, 500), (286, 446), 1), ('A', (262, 528), (350, 566), -1), ('A', (402, 590), (494, 632), -1), ('A', (386, 516), (436, 540), 1), ('A', (222, 850), (330, 886), 1), ('A', (318, 916), (290, 978), 1), ('B', (290, 118), (290, 186), 1), ('B', (396, 180), (478, 210), 1), ('B', (400, 263), (520, 294), -1), ('B', (440, 24), (528, 62), 1), ('B', (402, 140), (464, 170), -1),
        ('B', (690, 257), (604, 257), 1), ('B', (561, 455), (561, 345), 1), ('B', (654, 465), (566, 465), 1), ('B', (681, 345), (681, 440), 1), ('B', (605, 645), (605, 545), 1), ('B', (691, 556), (691, 640), 1), ('B', (629, 855), (629, 740), 1), ('B', (695, 742), (695, 855), 1), ('B', (787, 780), (787, 868), 1), ('C', (326, 83), (426, 83), 1), ('C', (392, 133), (330, 119), 1), ('B', (846, 71), (700, 71), 1), ('B', (720, 25), (846, 25), 1), ('B', (771, 262), (771, 170), 1), ('B', (841, 150), (841, 262), 1), ('B', (775, 458), (775, 366), 1), ('B', (905, 467), (796, 467), 1), ('B', (927, 345), (927, 445), 1),
        ('B', (771, 672), (771, 572), 1), ('B', (920, 681), (796, 681), 1), ('B', (943, 550), (943, 660), 1), ('B', (985, 887), (908, 887), 1), ('C', (560, 108), (560, 214), 1), ('C', (627, 261), (556, 261), 1), ('B', (527, 672), (527, 575), 1), ('B', (591, 575), (591, 660), 1)]
ALLF = unary_union([foot(k) for k in PL] + list(EMPTY.values()))
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
TENNIS = KG('A', (541, 788), (630, 820), (590, 903), (500, 868)); COURT = KG('A', (353, 626), (468, 674), (440, 738), (326, 684)); SAND = KB('B', 970, 1030, 676, 736)
PLAY = [KG('A', (206, 596), (292, 630), (280, 660), (202, 624)), KG('A', (536, 662), (588, 690), (592, 722), (562, 742), (518, 718)), KG('A', (442, 796), (480, 812), (468, 838), (428, 824)), KG('A', (326, 892), (356, 900), (344, 930), (316, 920)), KG('B', (508, 206), (536, 216), (522, 258), (502, 246)), Point(*K('B', 712, 288)).buffer(15), KG('B', (880, 266), (906, 290), (894, 320), (870, 296)), KB('B', 962, 986, 452, 506), KG('B', (796, 792), (836, 828), (846, 868), (812, 880), (796, 850)), KG('C', (606, 32), (640, 20), (656, 46), (626, 80), (606, 62))]
reg = []; PADG = {}
for n, (g, h, b) in PADS.items():
    g = g.intersection(BLK[b]).buffer(-2.4, join_style=2)
    if n in ('mall', 'edison', 'hana', 'proof', 'p201', 'plib', 'pkid', 'pisr'): g = g.intersection(SITE.buffer(-1.0, join_style=2))
    PADG[n] = g
PADAT = lambda p: next((PADS[n][1] for n, g in PADG.items() if g.buffer(2.5).contains(Point(p))), None)
reg.append(('under', EL.line.buffer(6.9, cap_style=2).intersection(SITE).difference(BLK['bi']), c_(-15.4), 'conc'))      # 고가 상판 밑: 상판보다 낮춘다
for q, w in DRIVE:
    L = LineString(q); r = min(ROADS, key=lambda r: r.line.distance(Point(q[0]))); on = r.line.distance(Point(q[0])) < r.w; h0, s0 = (float(r.h(*q[0])) + .45, r.w / 2 + r.sw) if on else (PADAT(q[0]), 1); h1 = PADAT(q[-1]); assert h0 is not None and h1 is not None, q
    reg.append(('drive', L.buffer(w / 2, cap_style=2, join_style=1).intersection(SITE), (lambda x, z, L=L, h0=h0, h1=h1, s0=s0: h0 + (h1 - h0) * np.clip((shapely.line_locate_point(L, shapely.points(x, z)) - s0) / max(1, L.length - s0 - 1), 0, 1)), 'asphalt'))
for n, q in LOTS.items():
    for t in q: reg.append(('lot', t.intersection(PADG[n].buffer(.5)).difference(ALLF.buffer(1.2)), c_(PADS[n][1]), 'asphalt'))
pin = lambda g, m, nm: [reg.append((nm, g.intersection(PADG[n].buffer(.5)).difference(ALLF.buffer(1.2)), c_(PADS[n][1]), m)) for n in PADG if g.intersection(PADG[n]).area > 60]
pin(TENNIS, 'clay', 'tennis'); pin(COURT, 'court', 'tennis'); pin(SAND, 'clay', 'play'); [pin(p, 'rubber', 'play') for p in PLAY]
_ap = unary_union([ALLF.buffer(6.5)]); _lot = unary_union([r[1] for r in reg if r[0] in ('lot', 'drive')]).buffer(2.4)
for n, g in PADG.items():
    h = PADS[n][1]
    if n in ('mall', 'proof', 'edison', 'hana', 'plib', 'pkid', 'pisr'): reg.append(('pave', g, c_(h), 'paver')); continue
    reg.append(('walk', g.intersection(unary_union([_ap, _lot])).buffer(-.6).buffer(.6), c_(h), 'paver')); reg.append(('lawn', g, c_(h + .1), 'grass'))
_cut = {'서쪽 진입로2': PADG['pisr'].buffer(1.5), '상가 뒷길': unary_union([PADG['mall'].buffer(.05), PADG['edison'].buffer(1)]), '서쪽 순환로3': unary_union([PADG['mall'].buffer(3), PADG['hana'].buffer(3), PADG['edison'].buffer(2)]), '서쪽 순환로2': PADG['proof'].buffer(1.5), '난계로 옆길': Polygon()}
for n, b in VERGE: reg.append(('verge', RD[n].buf(9 if n == '상가 뒷길' else 3).intersection(BLK[b]).difference(_cut[n]), NR(n), 'grass'))
reg.append(('isle', BLK['bi'], NR('55길 남쪽 차로'), 'paver'))      # 고가 밑 섬
used = None; REG = []
for n, p, f, m in reg:
    p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.03).buffer(.03); used = p if used is None else used.union(p)
    for g in geoms(r): REG.append((n, g.simplify(.08), f, m))
FREE = geoms(SITE.difference(used).buffer(-.03).buffer(.03), .8)
def fixed(x, z):                                        # 배열: 정해진 구역 높이(없으면 nan)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = np.full(x.shape, np.nan)
    for _, g, f, _m in REG_FIX:
        k = np.isnan(o) & shapely.intersects_xy(g, x, z)
        if k.any(): o[k] = f(x[k], z[k])
    return o
REG_FIX = list(REG); [shapely.prepare(r[1]) for r in REG_FIX]; shapely.prepare(SITE)
ST = 2; b0 = SITE.bounds; GX, GZ = floor(b0[0] / ST) * ST - 8, floor(b0[1] / ST) * ST - 8; NX, NZ = int((b0[2] - GX) / ST) + 6, int((b0[3] - GZ) / ST) + 6
gx_, gz_ = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); inside = shapely.contains_xy(SITE, gx_, gz_)
EH = outer(gx_.ravel(), gz_.ravel()).reshape(NZ, NX) + .45; H = EH.copy(); fx = fixed(gx_[inside], gz_[inside]); free = np.zeros((NZ, NX), bool); t = H[inside]; t[~np.isnan(fx)] = fx[~np.isnan(fx)]; H[inside] = t; free[inside] = np.isnan(fx)
from scipy.ndimage import distance_transform_edt
fixm = inside & ~free; NP = np.zeros(H.shape)            # 같은 블록 안에서 가장 가까운 단의 높이
for g in geoms(SITE):
    k = inside & shapely.contains_xy(g, gx_, gz_); q = k & fixm
    if q.any(): _i = distance_transform_edt(~q, return_distances=False, return_indices=True); NP[k] = H[_i[0], _i[1]][k]
    else: NP[k] = EH[k].max()
shop_ = shapely.contains_xy(BLK['bt'].buffer(.1), gx_, gz_)       # 금호힐 블록: 둘레 길 높이를 그대로 이어받는 땅
ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); r_, cc, v_ = [], [], []; b = np.full(len(fj), 1e-4) * NP[fj, fi]
for k, (j, i) in enumerate(zip(fj, fi)):
    n = 1e-4
    for a, e in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
        if ids[a, e] >= 0: r_.append(k); cc.append(ids[a, e]); v_.append(-1.); n += 1
        elif inside[a, e] or shop_[j, i] or abs(H[a, e] - NP[j, i]) < 1.8: b[k] += H[a, e]; n += 1
    r_.append(k); cc.append(k); v_.append(n)
H[fj, fi] = sla.spsolve(sp.csr_matrix((v_, (r_, cc))), b)
def lap(x, z):                                          # 빈 땅: 격자 안쪽 값만으로 보간
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); u, w = np.clip((x - GX) / ST, 0, NX - 1.001), np.clip((z - GZ) / ST, 0, NZ - 1.001); i, j = u.astype(int), w.astype(int); p, q = u - i, w - j; V = W = 0
    for a, e, t in ((j, i, (1 - p) * (1 - q)), (j, i + 1, p * (1 - q)), (j + 1, i, (1 - p) * q), (j + 1, i + 1, p * q)): k = np.where(free[a, e], t + 1e-6, np.where(inside[a, e], 1e-7, 1e-12)); V = V + H[a, e] * k; W = W + k
    return V / W
PARK = G_((1178, 1212), (1197, 1238), (1197, 1286), (1182, 1290), (1174, 1284), (1172, 1246))
for g in FREE:
    if BLK['bt'].contains(g.representative_point()): REG += [('slope', q, lap, 'asphalt') for q in geoms(g.intersection(PARK))] + [('slope', q, lap, 'conc') for q in geoms(g.difference(PARK))]
    else: REG.append(('free', g, lap, 'grass'))
def gha(x, z):                                          # 걷는 바닥 높이(배열)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = fixed(x, z); k = np.isnan(o)
    if k.any(): s = shapely.distance(SITE, shapely.points(x[k], z[k])) < .3; o[k] = np.where(s, lap(x[k], z[k]), outer(x[k], z[k]) + .45)
    return o
gh = lambda x, z: float(gha(x, z)[0])
def earcut(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if P.intersects(k): yield from geoms(k if P.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(17, 31)); D = np.where(inside, H, EH); im = a.imshow(D, extent=[GX, GX + NX * ST, GZ + NZ * ST, GZ], cmap='terrain', vmin=-36, vmax=24); a.contour(gx_, gz_, D, levels=range(-36, 30, 2), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.7, color=dict(lot='r', drive='m', slab='w', free='c').get(n, 'y'))
        if n in ('lot', 'slab', 'lawn', 'free', 'pave') and g.area > 150: p = g.representative_point(); a.text(p.x, p.y, f'{float(np.ravel(fn(p.x, p.y))[0]):.1f}', fontsize=7)
    for k in PL: [a.plot(*g.exterior.xy, 'b-', lw=1) for g in geoms(foot(k))]
    plt.tight_layout(); plt.savefig('/home/claude/w/bs/grd.png', dpi=58); print(len(REG), 'FREE', round(sum(g.area for g in FREE)))
