# 학교·성당·오피스텔·주유소·상가·삼성아파트 광장 — 로드뷰로 본 색과 꼴
from houses import *
def rect(a, b, w): return LineString([L(a), L(b)]).buffer(w * K / S / 2, cap_style=2)
def edges(g): C_ = list(orient(g, 1.).exterior.coords)[:-1]; return [(C_[(k + 1) % len(C_)], C_[k]) for k in range(len(C_))]
def mass(M, g, h, H_, wm, roof='roof_g', tint=None, lo=3., ph=1.0, rt=None, trim='#e6e3da'):
    y0 = h / S
    for a, b in edges(g):
        F = wall(M, a, b, y0); F.face(wm, 0, F.L, -lo, H_, 0, col=tint)
        if ph: F.box(wm if wm in TEX else 'conc0', 0, F.L, H_, H_ + ph, -.2, 0, tint, 'fb'); F.box('conc0', -.04, F.L + .04, H_ + ph, H_ + ph + .1, -.25, .05, trim, 'fbt')
    poly_top(M, roof, g, y0 + H_ + .01, rt)
def ribbons(M, g, h, nf, FH=3.3, y1=.95, y2=2.75, k='curt', every=3.4, fill=.86, skip=(), band=None, frame=None, first=0):
    y0 = h / S
    for i, (a, b) in enumerate(edges(g)):
        F = wall(M, a, b, y0)
        if F.L < 2.4 or i in skip: continue
        n = max(1, round(F.L / every)); w = F.L / n
        for f_ in range(first, nf):
            y = f_ * FH
            if band: F.box('conc0', 0, F.L, y + y2 + .05, y + FH + y1 - .25, 0, .06, band, 'ftd')
            for s_ in range(n):
                c = (s_ + .5) * w; F.face('win', c - w * fill / 2, c + w * fill / 2, y + y1, y + y2, .08, wuv(k))
                if frame and (s_ + f_) % 3 == 0: fc = frame[(s_ + f_) // 3 % len(frame)]; [F.box('conc0', u0, u1, v0, v1, 0, .22, fc, 'flrtd') for u0, u1, v0, v1 in ((c - w * .48, c + w * .48, y + y2, y + y2 + .2), (c - w * .48, c + w * .48, y + y1 - .2, y + y1), (c - w * .48, c - w * .48 + .2, y + y1, y + y2), (c + w * .48 - .2, c + w * .48, y + y1, y + y2))]
def okjeong_mid():                                        # 옥정중학교
    M = Mesh(); g = PG((912, 1145), (952, 1142), (957, 1195), (950, 1292), (905, 1292), (876, 1284), (886, 1195)).difference(RB_); g = max(geoms(g), key=lambda q: q.area); h = -5.6; mass(M, g, h, 14.5, 'tilew', 'roof_w', '#f6e8cc', ph=0); y0 = h / S
    for a, b in edges(g):
        F = wall(M, a, b, y0)
        if F.L < 2: continue
        n = int(F.L / .55); F.box('conc0', 0, F.L, 14.5, 14.75, -.3, .25, '#d9d5c8', 'flrtbd'); F.box('conc0', 0, F.L, 12.2, 14.5, .02, .05, '#4b5257', 'f'); [F.box('metal', (k + .5) * F.L / n - .07, (k + .5) * F.L / n + .07, 12.2, 14.5, .05, .32, '#8d949a', 'flr') for k in range(n)]
        m = max(1, round(F.L / 4.6)); w = F.L / m; [F.face('win', (k + .12) * w, (k + .88) * w, .3, 3.1, .06, wuv('curt')) for k in range(m)]
    s = L((938, 1205)); F = Frame(M, (s[0], y0 + 14.52, s[1]), (1, .08))      # 지붕 태양광
    for i in range(12): F.quad('solar', (-6, .25, 2.2 * i), (8, .25, 2.2 * i), (8, .9, 2.2 * i - 1.7), (-6, .9, 2.2 * i - 1.7), [(0, 1), (7, 1), (7, 0), (0, 0)])
    for P, nf in (((958, 1134, 1097, 1126, 1099, 1168, 964, 1180), 4), ((1097, 1111, 1318, 1097, 1321, 1137, 1099, 1158), 5)):
        q = PG(*[(P[i], P[i + 1]) for i in range(0, 8, 2)]); mass(M, q, -9.4, nf * 3.3, 'tilew', 'roof_g' if nf == 4 else 'roof_n', '#f1ead8', rt=None if nf == 4 else '#8fc4b4'); ribbons(M, q, -9.4, nf, band='#8a5a44', k='curt', every=4.2, fill=.9)
    q = PG((1103, 1192), (1146, 1188), (1146, 1250), (1104, 1254)).buffer(-1.6).buffer(1.6, quad_segs=3); mass(M, q, -9.6, 9.6, 'br_r', 'roof_g', lo=5); ribbons(M, q, -9.6, 3, every=3.0, fill=.6, k='w2'); c = L((1106, 1246)); F = Frame(M, (c[0], -9.6 / S, c[1]), (1, 0)); F.cyl('br_r', 0, 0, -3, 11, 3.2, n=14); [F.cyl('glassb', 0, 0, 1 + k * 3.2, 3 + k * 3.2, 3.26, n=14, cap=False) for k in range(3)]
    # 현관 지붕과 구령대
    a = L((1010, 1186)); F = Frame(M, (a[0], -9.6 / S, a[1]), (1, 0)); F.box('conc0', -4, 4, 3.2, 3.5, 0, 3.4, '#8a5a44', 'flrtd'); [F.box('conc0', x - .15, x + .15, 0, 3.2, 3, 3.3, '#d9d5c8') for x in (-3.7, 3.7)]; a = L((1215, 1168)); F = Frame(M, (a[0], -13.6 / S, a[1]), (1, -.07)); F.box('conc0', -5, 5, 0, 1.1, -2.4, 1, '#c9c4b6', 'flrt'); F.box('metal', -5.2, 5.2, 4, 4.2, -2.6, 1.2, '#4f9a8c', 'flrtd'); [F.cyl('metal', x, w, 1.1, 4, .06, n=6, col='#c9cdcd') for x in (-4.8, 4.8) for w in (-2.3, .9)]
    return M
@tex('solar', (2, 1), .35, .1)
def _(): i = Image.new('RGB', (128, 64), (30, 42, 72)); d = D(i); [d.line((k, 0, k, 64), fill=(70, 86, 120)) for k in range(0, 128, 11)]; [d.line((0, k, 128, k), fill=(70, 86, 120)) for k in range(0, 64, 11)]; [d.rectangle(q, fill=(196, 202, 208)) for q in ((0, 0, 2, 64), (63, 0, 65, 64), (0, 0, 128, 2), (0, 61, 128, 64))]; return i
@tex('glassb', (1.6, 1.6), .3, .05)
def _(): i = Image.new('RGB', (128, 128), (150, 176, 180)); d = D(i); r = random.Random(3); [d.rectangle((x + 1, y + 1, x + 14, y + 14), fill=shade('#a9c8cc', r.uniform(.82, 1.12))) for x in range(0, 128, 16) for y in range(0, 128, 16)]; return i
def okjeong_el():                                         # 서울옥정초등학교·옥정교육문화관
    M = Mesh(); g = PG((1746, 1142), (1790, 1115), (1880, 1068), (1960, 1018), (2012, 972), (2060, 936), (2094, 976), (2030, 1018), (1960, 1066), (1890, 1106), (1800, 1158), (1766, 1184)); h = -41.4; mass(M, g, h, 13.6, 'stucco', 'roof_c', '#f0b98a'); ribbons(M, g, h, 4, 3.4, every=4.4, fill=.84, band='#f3ead2', frame=('#e8c62c', '#8fc04a', '#e88a3c'))
    r_ = rect((1790, 1182), (1862, 1140), 14); mass(M, r_, h, 4.2, 'stucco', 'roof_c', '#efe4c8'); ribbons(M, r_, h, 1, every=3)
    A_ = PG((1863, 1186), (1917, 1154), (1969, 1232), (1917, 1264), (1880, 1236)); B_ = PG((1926, 1142), (1949, 1119), (2013, 1212), (1985, 1240), (1972, 1232))
    for q, H_ in ((A_, 14), (B_, 13)):
        mass(M, q, -43.8, H_, 'tilew', 'roof_w', '#e9ddb8', ph=.6); y0 = -43.8 / S
        for a, b in edges(q): F = wall(M, a, b, y0); F.face('br_o', 0, F.L, -2, 7.2, .05); F.box('conc0', 0, F.L, 7.2, 7.5, 0, .16, '#8d949a', 'ftd')
        ribbons(M, q, -43.8, 2, 3.6, every=4.6, fill=.62, k='w4'); ribbons(M, q, -43.8, 4, 3.6, .6, 1.7, every=3.6, fill=.9, k='curt', first=3)
    # 교문: 돌기둥, 연두 그물문, 노란 비가림 쉼터
    a, b = L((1998, 1293)), L((2026, 1265)); F = wall(M, a, b, g1(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) / S); F.face('mesh', .6, 3.4, 0, 2.3, 0, [(0, 1), (1.4, 1), (1.4, 0), (0, 0)], '#c8f070'); [F.box('gran', x - .7, x + .7, -.5, 3.4, -.7, .7, '#cfc8bc', 'flrbt') for x in (0, F.L)]
    c = L((2062, 1284)); F = Frame(M, (c[0], -46 / S, c[1]), (.96, -.26)); [F.box('paint', x - .1, x + .1, 0, 2.5, -2.4, 0, '#e2cf72', 'flrb') for x in (.1, 6)]; F.box('paint', -.2, 6.3, 2.5, 3.0, -2.6, .8, '#ecd66a', 'flrbtd'); F.face('rubble', .2, 5.9, 0, 2.4, -2.3); F.box('conc0', .6, 5.5, .4, .5, -2.1, -1.6, '#9a7650', 'flrt')
    # 운동장 골대
    for p, d_ in (((2022, 1046), 1), ((2132, 1214), -1)): q = L(p); F = Frame(M, (q[0], -43.55 / S, q[1]), (.86, -.5)); [F.cyl('metal', x, 0, 0, 2.2, .06, n=6, col='#f2f2f0') for x in (-2.6, 2.6)]; F.bar('metal', (-2.6, 2.2, 0), (2.6, 2.2, 0), .12, '#f2f2f0')
    return M
def landmarks():
    out = {}
    M = out['옥수동성당'] = Mesh()
    # 옥수동성당: 붉은 벽돌 + 흰 아치 띠, 종탑
    g = PG((1524, 362), (1555, 356), (1632, 428), (1588, 442), (1524, 453), (1490, 408)); h = PADH2['e_cath']; mass(M, g, h, 12.5, 'br_o', 'roof_c', '#f0c0a0', lo=4); ribbons(M, g, h, 3, 3.9, every=3.6, fill=.5, k='d2', y1=1, y2=3.1)
    for a, b in edges(g): F = wall(M, a, b, h / S); F.box('conc0', 0, F.L, 11.2, 11.6, 0, .18, '#efe9dc', 'ftd'); F.box('conc0', 0, F.L, 3.9, 4.15, 0, .12, '#efe9dc', 'ftd')
    c = L((1618, 424)); F = Frame(M, (c[0], h / S, c[1]), (.92, -.4)); F.box('br_o', -2.1, 2.1, -2, 21, -2.1, 2.1, '#f0c0a0', 'flrb'); F.box('conc0', -2.35, 2.35, 21, 21.5, -2.35, 2.35, '#efe9dc', 'flrbt'); [F.rot(90 * k).face('win', -1, 1, 16.5, 19.6, 2.13, wuv('d2')) for k in range(4)]; F.cyl('paint', 0, 0, 21.5, 28, 2.5, .05, 8, '#8d5a46', False); F.bar('metal', (0, 27.8, 0), (0, 30.2, 0), .14, '#e8e6e0'); F.bar('metal', (-.6, 29.4, 0), (.6, 29.4, 0), .14, '#e8e6e0')
    M = out['한남더리버오피스텔'] = Mesh()
    # 한남더리버 오피스텔
    g = PG((904, 1487), (939, 1453), (1041, 1515), (995, 1553)); h = -3.4; mass(M, g, h, 30.5, 'gran', 'roof_c', '#e9dcd6', lo=9); ribbons(M, g, h, 9, 3.05, 1, 2.5, every=4.0, fill=.72, k='t4', first=1); y0 = h / S
    for a, b in edges(g): F = wall(M, a, b, y0); F.face('gran', 0, F.L, -4, 3.6, .05, col='#c79a94'); F.box('conc0', 0, F.L, 3.6, 4.1, 0, .5, '#b98a84', 'flrtd'); n = max(1, round(F.L / 4)); [F.face('win', (k + .1) * F.L / n, (k + .9) * F.L / n, .1, 3, .08, wuv('shopc' if k % 2 else 'shop')) for k in range(n)]
    poly_top(M, 'lawn', g.buffer(-3.5), y0 + 30.55); _w = PG((1000, 1452), (1052, 1500), (1043, 1512), (985, 1478)); mass(M, _w, h - 2, 4, 'gran', 'lawn', '#d9cfc8', lo=8)
    # 나선 차로 난간
    ln = RBY['c_off'].line; 
    for s_ in (1, -1):
        o = ln.parallel_offset(3.35, 'left' if s_ > 0 else 'right'); C_ = [o.interpolate(t).coords[0] for t in np.linspace(3, o.length - 2, 22)] if o.geom_type == 'LineString' else []
        for a, b in zip(C_, C_[1:]): y = g1(ln.interpolate(ln.project(Point(a))).coords[0]) / S; F = wall(M, a, b, y); F.box('conc0', 0, F.L, -.2, .8, -.1, .1, '#c98a76', 'fbt')
    M = out['GS칼텍스'] = Mesh()
    # GS칼텍스: 청록 지붕, 기둥, 주유기
    g = PG((867, 1341), (901, 1335), (902, 1377), (875, 1382)); y0 = PADH2['gs'] / S
    for a, b in edges(g): F = wall(M, a, b, y0); F.box('paint', 0, F.L, 4.6, 5.5, -.15, 0, '#1f8f8c', 'fb'); F.box('paint', 0, F.L, 4.95, 5.12, 0, .03, '#f2f2f0', 'f')
    poly_top(M, 'roof_w', g, y0 + 5.45, '#7fc4bd'); poly_top(M, 'paint', g, y0 + 4.6, '#e9ecea')
    for p in ((875, 1348), (895, 1344), (879, 1374), (895, 1371)): q = L(p); Frame(M, (q[0], y0, q[1]), (1, 0)).cyl('paint', 0, 0, 0, 4.6, .2, n=8, col='#e6e8e7')
    for p in ((884, 1352), (886, 1368)): q = L(p); F = Frame(M, (q[0], y0, q[1]), (.98, -.18)); F.box('conc0', -2, 2, 0, .18, -.6, .6, '#b9b6ae', 'flrbt'); [F.box('paint', x - .45, x + .45, .18, 1.75, -.3, .3, '#e9ecea', 'flrbt') for x in (-1, 1)]; [F.face('paint', x - .4, x + .4, 1.2, 1.6, .31, col='#1f8f8c') for x in (-1, 1)]
    M = out['옥수극동상가'] = Mesh()
    # 옥수극동 상가(은행 건물): 흰 타일 5층, 모서리 유리탑
    g = PG((1050, 722), (1089, 780), (1007, 854), (959, 812)); h = -7.2; mass(M, g, h, 17, 'tilew', 'roof_g', lo=5); ribbons(M, g, h, 5, 3.4, 1.2, 2.5, every=4.6, fill=.5, k='w2', first=1); y0 = h / S
    for a, b in edges(g): F = wall(M, a, b, y0); n = max(1, round(F.L / 4.4)); [F.face('win', (k + .08) * F.L / n, (k + .92) * F.L / n, .1, 2.8, .07, wuv(('shop', 'shopc', 'gdoor')[k % 3])) for k in range(n)]; F.box('conc0', 0, F.L, 3.0, 3.9, 0, .2, '#55585a', 'flrtd')
    q = L((1083, 772)); F = Frame(M, (q[0], y0, q[1]), (.6, .8)); F.box('dgran', -2, 2, 0, 18.4, -2, 2, None, 'flrbt'); [F.rot(90 * k).face('win', -1.7, 1.7, .3 + 3.6 * j, 3.6 + 3.6 * j, 2.03, wuv('curt')) for k in range(4) for j in range(5)]
    M = out['극동그린둥근상가'] = Mesh()
    # 극동그린 앞 둥근 상가: 노랑·흰 띠
    g = Point(L((822, 1076))).buffer(8.6, quad_segs=6).intersection(PG((780, 1040), (868, 1040), (868, 1115), (780, 1115))).difference(RB_); g = max(geoms(g), key=lambda q: q.area); h = PADH2['ground_shop']; mass(M, g, h, 10.6, 'stucco', 'roof_w', lo=3, rt='#6aa3cf'); y0 = h / S
    for a, b in edges(g):
        F = wall(M, a, b, y0)
        if F.L < .4: continue
        for k, (kk, yb) in enumerate((('shop', .2), ('curt', 4.2), ('curt', 7.6))): F.face('win', .06, F.L - .06, yb, yb + (2.7 if k == 0 else 2.1), .05, wuv(kk))
        F.box('conc0', 0, F.L, 3.0, 4.0, 0, .12, '#dccb50', 'ftd'); F.box('conc0', 0, F.L, 9.9, 10.7, 0, .12, '#dccb50', 'ftd')
    M = out['레미테지'] = Mesh()
    # 레미테지: 미색 벽 + 검은 돌 아래층, 계단식
    g = PG((1004, 1764), (1046, 1751), (1068, 1802), (1066, 1816), (1146, 1810), (1160, 1832), (1058, 1884)).difference(RB_); g = max(geoms(g), key=lambda q: q.area); h = PADH2['lem']; mass(M, g, h, 15, 'stucco', 'roof_w', '#f2dfba', lo=5); ribbons(M, g, h, 5, 3, .9, 2.5, every=4.4, fill=.74, k='d2', band=None); y0 = h / S
    for a, b in edges(g): F = wall(M, a, b, y0); F.face('dgran', 0, F.L, -4, 3, .05)
    M = out['삼성광장'] = Mesh()
    # 삼성 큰 광장: 금빛 둥근 고리 지붕과 유리 천장
    c = L((1711.7, 790.6)); y0 = -25 / S; F = Frame(M, (c[0], y0, c[1]), (1, 0)); n = 28; Rg = [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n + 1)]
    for (x0, z0), (x1, z1) in zip(Rg, Rg[1:]):
        for (r0, h0), (r1, h1), col in (((12.4, 3.6), (12.0, 4.5), '#e0a83a'), ((12.0, 4.5), (9.0, 4.7), '#e8b64a'), ((9.0, 4.7), (8.4, 4.9), '#c98f2c')): F.quad('metal', (x1 * r0, h0, z1 * r0), (x0 * r0, h0, z0 * r0), (x0 * r1, h1, z0 * r1), (x1 * r1, h1, z1 * r1), col=col)
        F.quad('metal', (x0 * 12.4, 3.6, z0 * 12.4), (x1 * 12.4, 3.6, z1 * 12.4), (x1 * 8.4, 3.6, z1 * 8.4), (x0 * 8.4, 3.6, z0 * 8.4), col='#a07a30'); F.M.add('roof_w', [F.p(0, 6.2, 0), F.p(x1 * 8.4, 4.9, z1 * 8.4), F.p(x0 * 8.4, 4.9, z0 * 8.4)], [(0, 0), (1, 0), (0, 1)], lin('#b9b6b4'), [(0, 1, 2)])
    for k in range(16): a = 2 * pi * k / 16; F.cyl('conc0', cos(a) * 10.6, sin(a) * 10.6, 0, 3.6, .32, n=8, col='#e3dccb'); F.bar('metal', (0, 6.25, 0), (cos(a) * 8.3, 4.98, sin(a) * 8.3), .14, '#5b5a66')
    for a0 in np.arange(0, 2 * pi, pi / 2): F.cyl('conc0', cos(a0 + .4) * 6, sin(a0 + .4) * 6, 0, .45, 1.1, n=10, col='#a8886a')
    # 작은 광장: 반달 등나무 시렁
    c = L((1553, 892)); F = Frame(M, (c[0], -24.6 / S, c[1]), (1, 0))
    for k in range(13): a = pi * k / 12 + .5; [F.cyl('conc0', cos(a) * r_, sin(a) * r_, 0, 2.7, .13, n=6, col='#ded8ca') for r_ in (4.6, 7.2)]; F.bar('paint', (cos(a) * 4, 2.8, sin(a) * 4), (cos(a) * 7.8, 2.8, sin(a) * 7.8), .2, '#9a7650')
    for r_ in (4.6, 6, 7.2): P = [(cos(pi * k / 12 + .5) * r_, 2.95, sin(pi * k / 12 + .5) * r_) for k in range(13)]; [F.bar('paint', a, b, .12, '#8a6844') for a, b in zip(P, P[1:])]
    # 청록 유리 지붕(지하주차장 경사로·쉼터)
    for P, h_ in ((((1616, 1032), (1672, 1008), (1690, 1030), (1632, 1054)), -29.3), (((1514, 1240), (1598, 1231), (1600, 1254), (1545, 1262)), -30.8), (((1560, 1284), (1586, 1290), (1603, 1322), (1584, 1322), (1572, 1302)), -33)):
        g = orient(PG(*P), 1.); y0 = h_ / S
        for a, b in edges(g):
            F = wall(M, a, b, y0); n = max(1, int(F.L / 2.4)); F.box('metal', 0, F.L, 2.5, 2.75, -.1, .1, '#3f8a7c', 'fbtd'); [F.box('metal', k * F.L / n - .06, k * F.L / n + .06, 0, 2.5, -.06, .06, '#3f8a7c', 'flrb') for k in range(n + 1)]
        poly_top(M, 'tglass', g, y0 + 2.76)
    return out
@tex('tglass', (1.2, 2.4), .3, .1)
def _(): i = im(noise(64, 128, '#6fa79c', 5, 111, 4)); d = D(i); d.rectangle((0, 0, 4, 128), fill=(62, 120, 108)); d.rectangle((0, 0, 64, 4), fill=(62, 120, 108)); return i
PADH2 = {n: h for n, g, h, m in PD}
LMB = [PG((912, 1145), (952, 1142), (957, 1195), (950, 1292), (905, 1292), (876, 1284), (886, 1195)), PG((958, 1134), (1097, 1111), (1318, 1097), (1321, 1137), (1099, 1168), (964, 1180)), PG((1103, 1192), (1146, 1188), (1146, 1250), (1104, 1254)), PG((1746, 1142), (1880, 1068), (1960, 1018), (2060, 936), (2094, 976), (1960, 1066), (1890, 1106), (1766, 1184)), PG((1863, 1186), (1949, 1119), (2013, 1212), (1917, 1264)), PG((1524, 362), (1632, 428), (1588, 442), (1524, 453), (1490, 408)), PG((904, 1487), (939, 1453), (1052, 1500), (995, 1553)), PG((1050, 722), (1089, 780), (1007, 854), (959, 812)), Point(L((822, 1076))).buffer(8.6), PG((1004, 1764), (1046, 1751), (1066, 1816), (1146, 1810), (1160, 1832), (1058, 1884)), Point(L((1711.7, 790.6))).buffer(13), Point(L((1553, 892))).buffer(8)]
def all_lm(): return {'옥정중학교': okjeong_mid(), '옥정초등학교': okjeong_el(), **landmarks()}
if __name__ == '__main__':
    for n, M in all_lm().items(): print(n, M.tris(), M.save(f'/home/claude/w/o/l_{n}.glb'))
