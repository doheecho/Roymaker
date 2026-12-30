# 중요한 건물: KT 행당지사 · 성동구립도서관 · 소월아트홀(성동문화원) · 나래타워 · 스시도쿠 카미동 (build.py가 이어서 돌린다)
# ══ KT 행당지사: 회보라 판 + 흰 가로줄 + 청록 띠창 4층, 옥상 주차장 ══
PART[0] = 'KT 행당지사'; y = Y(HB['KT']); FH = 5.3; H = 22.0; TOPK = y + H; W_ = mass(KT, 'ktp', y - 1.5, TOPK, 'groofc', 2.3, '#d9d9dc', .35)
f4 = max(W_, key=lambda w: w.n @ np.array((-1, 0)) * (w.L > 20)); sW = max(W_, key=lambda w: w.n @ np.array((0, 1)) * (w.L > 20)); eW = max(W_, key=lambda w: w.n @ np.array((1, 0)) * (w.L > 10)); nW = [w for w in W_ if w.n[1] < -.9 and w.L > 3]
for w in W_:
    for i in range(4): stripes(w, y + 1.35 + i * FH); stripes(w, y + 4.35 + i * FH)
    stripes(w, TOPK + 1.0)
L = f4.L                                                # 고산자로 쪽(왼쪽 = 북)
for i in range(4): band(f4, 'ktg', .0, L - .4, y + 1.6 + i * FH + (0 if i else -.1), y + 3.9 + i * FH)
f4.face('ktp', 0, L * .22, .07, y + 6.6, y + 9.4) if 0 else None
for s in (L * .24, L * .9): f4.box('paint', s, s + 1.5, 0, .09, y + 1.6 + 3 * FH, y + 4.3 + 3 * FH, '#2f4a4c', 'frltb')
f4.box('ktp', 0, .7, 0, .5, y - 1.5, TOPK + 2.3, None, 'frlt'); tx_(f4, 'kt', L * .24, TOPK - .95, 2.9, .2); f4.box('gran', 0, L, 0, .12, y - 1.5, y + .9, None, 'frlt')
for i, s in enumerate((L * .33, L * .52, L * .69, L * .84)): f4.box('paint', s, s + .8, .12, .15, y + 1.0, y + 1.3, '#f0c22c', 'f')
L = sW.L                                                # 고산자로10길 쪽(왼쪽 = 서)
for i in range(4): band(sW, 'ktg', L * .06 if i else L * .16, L * .94, y + 1.6 + i * FH, y + 3.9 + i * FH)
for s in (L * .085, L * .115): pipe(sW, s, .5, y + 7.5, TOPK + 2.9, .34, '#c9cccd')
for s in (L * .1, L * .3, L * .45, L * .56, L * .76): pipe(sW, s, .16, y, TOPK + 2.6, .08, '#c4c2bd'); sW.box('paint', s - .25, s + .25, .05, .45, TOPK + 2.3, TOPK + 2.8, '#dcdad4')
for i, s in ((1, L * .33), (1, L * .62), (1, L * .75)): sW.box('louv2', s, s + 2.0, 0, .1, y + 1.7 + i * FH, y + 3.8 + i * FH, None, 'frlt')
for s in np.arange(L * .1, L * .92, 6.5): sW.box('paint', s, s + 1.0, 0, .06, y + FH - .2, y + FH + .55, '#8f8f93', 'f')
L = eW.L                                                # 도서관길 쪽: 띠창이 계단처럼 어긋난다
for i, (a, b) in enumerate(((.12, .9), (.5, .88), (.3, .92), (.06, .8))): band(eW, 'ktg', L * a, L * b, y + 1.7 + i * FH, y + 3.6 + i * FH); a > .3 and band(eW, 'ktg', L * .04, L * (a - .16), y + 1.7 + i * FH, y + 2.5 + i * FH)
for s in (L * .02, L * .48, L * .93): pipe(eW, s, .16, y + 1, TOPK + 2.4, .08, '#c4c2bd'); eW.box('paint', s - .25, s + .25, .05, .5, TOPK + 2.1, TOPK + 2.6, '#dcdad4')
for w in nW:
    for i in range(4): w.L > 5 and band(w, 'ktg', w.L * .1, w.L * .9, y + 1.7 + i * FH, y + (3.0 if i % 2 else 3.8) + i * FH)
TWS = [PP((626, 1170), (649, 1168), (653, 1250), (630, 1254)), PP((750, 1168), (787, 1167), (788, 1205), (772, 1210), (770, 1236), (753, 1236)), PP((836, 1190), (858, 1190), (860, 1234), (838, 1236))]; TH = (4.6, 5.4, 4.8)
for i, (g, h) in enumerate(zip(TWS, TH)):
    for w in mass(g, 'ktp', y - 1.5, TOPK + h, 'groofc', .7, '#d9d9dc'):
        [stripes(w, y + 1.35 + j * FH) or stripes(w, y + 4.35 + j * FH) for j in range(5)]
        if w.n[1] < -.9 and w.L > 3: c = w.L / 2; q = .7; w.box('paint', c - q - .08, c + q + .08, 0, .05, y + 3.4, TOPK + h - 1.4, '#8f9a9a', 'frlt'); quad('ktg', w.P(c - q, .08, y + 3.5), w.P(c + q, .08, y + 3.5), w.P(c + q, .08, TOPK + h - 1.5), w.P(c - q, .08, TOPK + h - 1.5), ((0, 0), (0, 6), (1, 6), (1, 0)))
Pn = PP((656, 1150), (692, 1148), (692, 1172), (656, 1174)); ww = mass(Pn, 'ktp', y - 1, y + 3.8, 'groof', .5, '#d9d9dc'); [w.pic('sf_grey', .5, w.L - .5, .05, y, y + 2.7, 2) for w in ww if w.n[1] < -.9]      # 현관 처마
gr = PP((786, 1200), (836, 1200), (836, 1220), (786, 1220)); mass(gr, 'ktp', y - 1, y + 9, 'groof', .6, '#d9d9dc')
# 옥상: 초록 바닥, 주차 칸, 냉각탑·실외기
yr = TOPK + .05; flat_('groof', PP((654, 1184), (748, 1178), (752, 1238), (656, 1248)), yr); flat_('groof', PP((616, 1256), (655, 1254), (664, 1386), (624, 1388)), yr); [flat_('groof', PP(*q), yr) for q in (((696, 1354), (726, 1352), (727, 1380), (698, 1382)), ((764, 1351), (827, 1347), (829, 1374), (766, 1378)), ((862, 1240), (888, 1238), (891, 1268), (864, 1270)))]
tower_cool(702, 1231, yr, 1.75, 2.4); acs([(x, z) for x in (686, 718, 730) for z in (1212, 1222, 1232, 1241)] + [(724, 1184), (736, 1183), (724, 1192), (708, 1209)], yr); acs([(x, z) for x in (624, 634, 646) for z in range(1284, 1384, 8)], yr, col='#c3c8ca', h=1.2); acs([(x, z) for x in (708, 775, 782, 804, 818) for z in (1358, 1368)] + [(868, 1246), (886, 1250), (886, 1262)], yr)
for i in range(4):                                       # 통신 안테나
    f = Fr(*E(612 + i * 3, 1388), 0); p = f(0, 0, 0); cyl('paint', p[0], p[2], TOPK + 2.3, TOPK + 5.4, .05, n=5, col='#8d9194'); box3('paint', f, -.14, .14, -.08, .08, TOPK + 3.6, TOPK + 5.3, '#dfe1e1')
for px, py in ((656, 1171), (608, 1196)): p = V3(E(px, py), 0); cyl('paint', p[0], p[2], TOPK + 2, TOPK + 7.5, .05, n=5, col='#8d9194'); [bar('paint', (p[0] + cos(a) * .8, TOPK + 5, p[2] + sin(a) * .8), (p[0] + cos(a) * .8, TOPK + 6.4, p[2] + sin(a) * .8), .2, '#dfe1e1') for a in np.arange(0, 6, 1.05)]
_q = random.Random(4); R0 = kit.R0 = random.Random(5)
for x0, z0, n, dx, dz, a in ((675, 1267, 4, 13, 0, pi / 2), (740, 1265, 8, 13, 0, pi / 2), (668, 1336, 5, 16, -1, pi / 2), (756, 1329, 7, 13.4, 0, pi / 2), (878, 1284, 7, 0, 13, 0)):
    for i in range(n):
        px, pz = x0 + i * dx + (z0 - 1284) * 0, z0 + i * dz; q = E(px, pz); w2, d2 = (6.3, 13) if abs(a) > 1 else (13, 6.3); fl = [E(px - w2, pz - d2), E(px - w2, pz + d2), E(px + w2, pz + d2), E(px + w2, pz - d2)]; [bar('paint', V3(fl[j], yr + .02), V3(fl[j + 1], yr + .02), .09, '#efefe9') for j in ((0, 2) if abs(a) > 1 else (1,))]
        if _q.random() < .8: rcar(px, pz, a if _q.random() < .6 else a + pi, yr)
# 별관·담·정문
ya = Y(HB['KTA']); [(stripes(w, ya + 3.4), stripes(w, ya + 6.8)) for w in mass(KTA, 'ktp', ya - 1, ya + 8.6, 'groof', .7, '#d9d9dc')]
def lowwall(P, m, h, th=.22, cap='#d5d0c6'):
    for a, b in zip(P, P[1:]):
        w = Wall(a, b)
        for p, q in ((a, b), (b, a)): v = Wall(p, q); ha, hb = YG(*p), YG(*q); t = TX[m][1]; quad(m, v.P(0, th / 2, ha - .3), v.P(v.L, th / 2, hb - .3), v.P(v.L, th / 2, hb + h), v.P(0, th / 2, ha + h), ((0, h / t[1]), (v.L / t[0], h / t[1]), (v.L / t[0], 0), (0, 0)))
        ha, hb = YG(*a) + h, YG(*b) + h; quad('paint', w.P(0, th / 2 + .04, ha), w.P(w.L, th / 2 + .04, hb), w.P(w.L, -th / 2 - .04, hb), w.P(0, -th / 2 - .04, ha), None, cap)
el = lambda st, *q: along(PL(*q), st)
lowwall(el(6, (590, 1096), (592, 1036), (612, 1032), (700, 1062), (778, 1094), (800, 1106), (870, 1168), (948, 1252)), 'wall', 1.9, .28, '#c9c4b8'); lowwall(el(6, (948, 1252), (990, 1300), (1004, 1346), (980, 1384), (900, 1410), (760, 1440), (640, 1470)), 'pinkw', 1.7, .28, '#b9a59a')
for a, b_ in ((592, 1098), (592, 1138), (594, 1158)): f = Fr(*E(a, b_), 0); g_ = YG(*E(a, b_)); box3('gran', f, -.8, .8, -1.1, 1.1, g_ - .3, g_ + 2.7)
g_ = YG(*E(592, 1138)); f = Fr(*E(592, 1138), 0); p, q = f(-.86, -.9, 0), f(-.86, .9, 0); sign('ktg', (p[0], p[2]), (q[0], q[2]), g_ + 1.1, g_ + 2.3, 0)
[flag(x, z, YG(*E(x, z)), 8, c) for x, z, c in ((612, 1166, '#f4f5f5'), (604, 1168, '#4a9a5a'))]
g0 = PP((578, 1230), (600, 1228), (612, 1380), (590, 1384))
out('kt', 'KT_Haengdang', KT.centroid.coords[0])
# ══ 성동구립도서관(성동문화재단): 베이지 돌 + 파란 유리 7층, 둥근 화강석 3층, 테라스 정원 ══
PART[0] = '성동구립도서관'; y = Y(HB['LIB']); H = 25.6; W_ = mass(LIB, 'stoneb', y - 1.2, y + H, 'groofc', 1.0, '#cfc6ba', .3); FL = 3.65
s_ = max(W_, key=lambda w: w.n @ np.array((.15, 1)) * (w.L > 10)); L = s_.L; g0 = L * .3
quad('libg', *[s_.P(s, .3, h) for s, h in ((g0, y + 7.2), (L, y + 7.2), (L, y + H + 1.6), (g0, y + H + 1.6))], ((0, 5), (3.2, 5), (3.2, 0), (0, 0))); s_.box('stoneb', g0 - .1, L, -.1, .3, y + H + 1.4, y + H + 1.75, None, 'frltk'); s_.lt('libg', g0, 0, .3, y + 7.2, y + H + 1.6); s_.rt('libg', L, 0, .3, y + 7.2, y + H + 1.6); [s_.box('paint', g0, L, .3, .36, y + 7.2 + i * FL * 1.03, y + 7.32 + i * FL * 1.03, '#b9c9c9', 'ftb') for i in range(6)]; [s_.box('paint', s, s + .09, .3, .36, y + 7.2, y + H + 1.6, '#b9c9c9', 'frl') for s in np.linspace(g0, L - .09, 9)]
tx_(s_, 'libs', (g0 + L) / 2, y + H - .3, 1.42, .42)
for i in range(6): band(s_, 'w_wht', .7, g0 - 1.2, y + 4.4 + i * FL, y + 5.9 + i * FL, .05, 1) if 0 else s_.pic('winb', .6, g0 - .5, .05, y + 4.8 + i * FL, y + 5.9 + i * FL, 1)
w2 = [w for w in W_ if w.n[0] < -.6]; n2 = [w for w in W_ if w.n[1] < -.6]; e2 = [w for w in W_ if w.n[0] > .6]
for w in w2 + n2 + e2:
    if w.L < 3: continue
    for i in range(6): w.pic('winb', .8, w.L - .8, .05, y + 1.5 + i * FL + FL * .3, y + 2.8 + i * FL + FL * .3, max(1, round(w.L / 7)))
for i in range(9):                                       # 서남쪽 모서리 검은 가로 날개
    h = y + 8.2 + i * 1.75; s_.box('paint', -1.6, g0 - .6, .1, 1.15, h, h + .13, '#4a3f3a', 'frltb')
for w in w2[-1:] if 0 else [min(w2, key=lambda w: dist(w.P(w.L, 0, 0), s_.P(0, 0, 0)))]: [w.box('paint', w.L * .35, w.L + 1.1, .1, 1.15, y + 8.2 + i * 1.75, y + 8.33 + i * 1.75, '#4a3f3a', 'frltb') for i in range(9)]
for g, h, m in ((PP((918, 1056), (942, 1050), (948, 1080), (926, 1088)), 2.6, 'stoneb'), (PP((952, 1106), (1008, 1088), (1026, 1132), (960, 1148)), 1.6, 'whroof'), (PP((978, 1060), (1050, 1042), (1056, 1086), (1012, 1100), (1008, 1084), (980, 1092)), 2.4, 'stoneb')): mass(g, 'stoneb', y + H, y + H + h, 'groof' if m == 'stoneb' else 'whroof', .4, '#cfc6ba')
tower_cool(1043, 1111, y + H, 2.0, 2.6); acs([(936, 1060), (984, 1066), (990, 1070)], y + H + 2.6)
for i in range(7): x_, z_ = E(960 + i * 17, 1172 - i * 4.7); blob(X(x_), y + H + 1.0, Z(z_), 1.1, .7, .9, R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38']))
W_ = mass(LIBN, 'stoneb', y - 1.2, y + 10.4, 'groof', .9, '#cfc6ba'); [w.pic('winb', .7, w.L - .7, .05, y + 1.5 + i * 3.4, y + 2.9 + i * 3.4, max(1, round(w.L / 6))) for w in W_ for i in range(3) if w.L > 3 and w.n[1] < .5]; mass(PP((954, 1034), (998, 1022), (1000, 1046), (962, 1060)), 'stoneb', y - 1, y + 5.6, 'groof', .4, '#3f8f6a')
W_ = mass(LIBW, 'stoneb', y - 1.2, y + 10.6, 'grass', 1.0, '#cfc6ba')
for w in W_: w.L > 8 and w.n[0] > .5 and [w.pic('winb', .8, w.L - .8, .05, y + 1.5 + i * 3.6, y + 2.9 + i * 3.6, 2) for i in range(3)]
for i in range(9): x_, z_ = E(1040 + _q.random() * 40, 1172 + _q.random() * 60); LIBW.buffer(-1.4).contains(Point(x_, z_)) and blob(X(x_), y + 11.5 + _q.random(), Z(z_), 1.3, 1.1, 1.3, _q.choice(['#8aa84a', '#6d9a43', '#a3b04a']))
for i in range(3): flag(1052 + i * 14, 1240 - i * 3, y + 11.4, 7.2)
R_ = 37 * PXK / S; cx, cz = X(E(1051, 1256)[0]), Z(E(1051, 1256)[1]); n = 28; YT = y + 7.6      # 둥근 덩어리
cp = lambda i, r=R_: (cx + cos(i * 2 * pi / n) * r, cz - sin(i * 2 * pi / n) * r)
for i in range(n):
    a, b_ = cp(i), cp(i + 1); l = 2 * pi * R_ / n; u0, u1 = i * l / 6.4, (i + 1) * l / 6.4
    quad('granr', (a[0], y - 1.2, a[1]), (b_[0], y - 1.2, b_[1]), (b_[0], YT + .9, b_[1]), (a[0], YT + .9, a[1]), ((u0, 2.2), (u1, 2.2), (u1, 0), (u0, 0))); c, d = cp(i, R_ - .35), cp(i + 1, R_ - .35); quad('granr', (d[0], YT, d[1]), (c[0], YT, c[1]), (c[0], YT + .9, c[1]), (d[0], YT + .9, d[1])); quad('paint', (a[0], YT + .9, a[1]), (b_[0], YT + .9, b_[1]), (d[0], YT + .9, d[1]), (c[0], YT + .9, c[1]), None, '#ddd8ce')
    for h in (2.9, 7.3): e, f_ = cp(i, R_ + .12), cp(i + 1, R_ + .12); quad('roughr', (e[0], y + h, e[1]), (f_[0], y + h, f_[1]), (f_[0], y + h + .34, f_[1]), (e[0], y + h + .34, e[1])); quad('roughr', (e[0], y + h + .34, e[1]), (f_[0], y + h + .34, f_[1]), (b_[0], y + h + .34, b_[1]), (a[0], y + h + .34, a[1]))
    tri('groof', (cx, YT, cz), (a[0], YT, a[1]), (b_[0], YT, b_[1]), ((0, 0), (1, 0), (0, 1)))
    if i % 4 == 0 and 14 <= i <= 27 or i in (0,):
        for h in (3.9,):
            e, f_ = cp(i + .1, R_ + .05), cp(i + 1.9, R_ + .05); quad('w_conc', (e[0], y + h, e[1]), (f_[0], y + h, f_[1]), (f_[0], y + h + 2.3, f_[1]), (e[0], y + h + 2.3, e[1]), ((.02, .84), (.98, .84), (.98, .14), (.02, .14)))
Pb = PP((952, 1186), (1028, 1164), (1036, 1215), (1022, 1232), (975, 1222)); W_ = mass(PP((975, 1180), (1030, 1165), (1040, 1220), (1016, 1240), (984, 1216)), 'granr', y - 1, y + 4.2, 'rampf', .8, '#ddd8ce'); [w.pic('sf_blk', .8, w.L - .8, .05, y, y + 2.8, 2) for w in W_ if w.n[0] < -.3 and w.L > 4]; mass(PP((1020, 1170), (1044, 1164), (1052, 1196), (1034, 1202)), 'granr', y, y + 6.4, 'groofc', .8, '#ddd8ce')
arc = [E(958 + 70 * cos(t) , 1096 + 62 * sin(t)) for t in np.radians(np.linspace(140, 232, 12))]      # 서쪽 둥근 보
for a, b_ in zip(arc, arc[1:]): w = Wall(a, b_); g_ = min(YG(*a), YG(*b_)); w.box('stoneb', 0, w.L, -.4, .4, g_ + 4.2, g_ + 5.0, None, 'frltbk'); w.box('stoneb', 0, .5, -.3, .3, g_ - .3, g_ + 4.2, None, 'frlk')
g_ = YG(*E(1098, 1318)); f = Fr(*E(1096, 1316), radians(-52)); box3('paint', f, -.22, .22, -.62, .62, g_ - .2, g_ + 5.0, '#8b7f76', 'nsewt'); [sign('libp', *[(p[0], p[2]) for p in (f(s * .25, s * .6, 0), f(s * .25, -s * .6, 0))], g_ + .3, g_ + 4.8, 0) for s in (1, -1)]
f = Fr(*E(1112, 1322), radians(-70)); g_ = YG(*E(1112, 1322)); box3('gran', f, -.6, .6, -1.5, 1.5, g_ - .2, g_ + .7); box3('gran', f, -.25, .25, -1.0, 1.0, g_ + .7, g_ + 1.8); p, q = f(.28, .9, 0), f(.28, -.9, 0); sign('libst', (p[0], p[2]), (q[0], q[2]), g_ + .78, g_ + 1.75, 0)
out('lib', 'Seongdong_Library', LIB.centroid.coords[0])
# ══ 소월아트홀 · 성동문화원 ══
PART[0] = '소월아트홀'; y = Y(HB['HALL']); H = 19.4; W_ = mass(HALL, 'salmon', y - 1.6, y + 11.2, 'slate', 0); g = HALL.buffer(.9, join_style=2)
W2 = mass(g, 'terra', y + 11.2, y + H, 'slate', .9, '#e6e4df', .5); flat_('terra', g, y + 11.2); [w.bot('paint', 0, w.L, -.9, 0, y + 11.18, '#d8d5cd') for w in W2]
S1 = max(W_, key=lambda w: w.n @ np.array((.2, 1))); S2 = max(W2, key=lambda w: w.n @ np.array((.2, 1))); L = S2.L
S2.face('terral', .2, L * .28, .06, y + 11.6, y + H + .5); [S2.box('paint', a, b, .02, .05, y + c, y + d, '#e8a274', 'f') for a, b, c, d in ((L * .5, L * .58, 11.6, 14.2), (L * .66, L * .76, 11.6, 13.2), (L * .66, L * .69, 13.2, 17.0), (L * .69, L * .9, 16.1, 17.0))]
L = S1.L; S1.box('paint', -.9, L + .9, 0, .5, y + 7.3, y + 8.1, '#d8d9da', 'frltb'); band(S1, 'w_conc', 0, L, y + 8.1, y + 11.15, .12, 7); [S1.pic('w_hal', L * (.17 + .165 * i), L * (.17 + .165 * i) + 3.0, .06, y + 4.2, y + 7.1, 1) for i in range(5)]; [S1.pic('w_hal', L * a, L * a + 3.0, .06, y + .6, y + 3.7, 1) for a in (.06, .22, .74, .87)]
c = L * .55; S1.box('wood', c - 3.4, c + 3.4, 0, .5, y - .4, y + 4.0, None, 'frlt'); S1.pic('sf_blk', c - 2.2, c + 2.2, .55, y, y + 2.7, 2); tx_(S1, 'arth', c, y + 2.95, .72, .58); S1.box('paint', c - 3.6, c + 3.6, .5, 2.0, y + 2.75, y + 2.88, '#4a2c22', 'frltb')
for i, (nm, w) in enumerate((('w', max(W_, key=lambda w: w.n @ np.array((-1, 0)) * (w.L > 8))),)): [w.pic('w_hal', s, s + 3, .06, y + h, y + h + 2.9, 1) for s in np.arange(3, w.L - 3, 5.2) for h in (.8, 4.4)]; band(w, 'w_conc', 1, w.L - 1, y + 8.1, y + 11.1, .06, 8)
W3 = mass(FLY, 'darkp', y - 1, y + 26.5, 'whroof', 1.2, '#e9e9e6', .5); mass(HALN, 'terra', y - 1.6, y + 12.0, 'groofc', .9, '#d9d6cf'); mass(PP((1475, 975), (1486, 1008), (1470, 1012), (1462, 978)), 'terra', y, y + 22.5, 'terra', .6, '#d9d6cf')
TW = PP((1588, 938), (1640, 926), (1649, 965), (1590, 983)); W3 = mass(TW, 'terra', y - 1.2, y + 21.5, 'groofc', 1.0, '#c9583a'); w = max(W3, key=lambda w: w.n[0]); L = w.L; w.box('paint', L * .5 - 1.75, L * .5 + 1.75, 0, .15, y + 5.6, y + 16.2, '#c9cccd', 'frltb'); w.sg('post', L * .5 - 1.65, L * .5 + 1.65, .2, y + 5.8, y + 16.0)
YG_ = y + 15.6; W3 = mass(GLS, 'hgl', y - 1.2, YG_, 'groofc', .7, '#c9d2d2')
for w in W3:
    if w.n[0] > .7 or (w.n[1] > .7): [w.box('paint', 0, w.L, 0, .12, y + h, y + h + .16, '#c3ced0', 'ftb') for h in (4.3, 8.4, 12.4)]; [w.box('paint', s, s + .1, 0, .1, y, YG_ + .7, '#c3ced0', 'frl') for s in np.arange(0, w.L, 1.4)]
w = max(W3, key=lambda w: w.n[0]); w.box('paint', w.L * .3, w.L * .62, 0, 2.4, y + 3.4, y + 3.7, '#d9dddd', 'frltb'); w.pic('sf_grey', w.L * .34, w.L * .58, .13, y, y + 3.2, 3); [cyl('paint', *(lambda p: (p[0], p[2]))(w.P(w.L * s, 2.1, 0)), y - .4, y + 3.4, .16, n=8, col='#e3e5e5') for s in (.32, .6)]
[flag(1642 + i * 6, 1010 + i * 22, YG_ + .7, 7.4) for i in range(3)]
# 서쪽 둥근 흰 난간 복도와 기둥, 원형 탑
arcP = [E(*p) for p in ((1428, 1012), (1420, 1046), (1424, 1084), (1436, 1118), (1454, 1146), (1480, 1172))]; al = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain(arcP))])); Q = along(al, 5)
for a, b_ in zip(Q, Q[1:]): w = Wall(a, b_); w.box('white', -.05, w.L + .05, -3.4, .3, y + 7.0, y + 8.2, None, 'ftbk'); w.box('paint', -.05, w.L + .05, .0, .3, y + 8.2, y + 9.1, '#e9eaea', 'ftk')
for p in Q[1::3]: q = np.array(p); cyl('white', X(q[0]) + .4, Z(q[1]), y - 1.2, y + 7.0, .42, n=10)
cx, cz = [f_(v) for f_, v in zip((X, Z), E(1441, 1014))]; cyl('salmon', cx, cz, y - 1, y + 11.5, 17 * PXK / S, n=16); cyl('groof', cx, cz, y + 11.5, y + 11.7, 15 * PXK / S, n=16)
flat_('conc', Polygon([*Q, E(1494, 1170), E(1458, 1030)]).buffer(0), y + 7.05) if 0 else None
# 앞 계단
ns = 6; hs = (HH - SH0) / S / ns; dp = (SL - SLAND) / ns
for i in range(ns):
    a0, a1 = SA - SU * 7, SB; d0, d1 = SLAND + i * dp, SLAND + (i + 1) * dp; h = Y(HH) - (i + 1) * hs + .0; q = [a0 + SN * d0, a1 + SN * d0, a1 + SN * d1, a0 + SN * d1]; hh = Y(HH) - i * hs + .02
    fr = Wall(a0 + SN * d1, a1 + SN * d1); fr = fr if fr.n @ SN > 0 else Wall(a1 + SN * d1, a0 + SN * d1); fr.face('gran1', 0, fr.L, 0, hh - hs - .35, hh); flat_('gran1', Polygon(q), hh); fr.box('paint', 0, fr.L, -.12, .01, hh - .03, hh + .005, '#8f8b84', 'ft'); [Wall(*e).face('gran1', 0, dp / S, 0, hh - 1.2, hh) for e in ((q[1], q[2]), (q[2], q[1]), (q[0], q[3]), (q[3], q[0]))]
out('hall', 'Sowol_Arthall', HALL.centroid.coords[0])
# ══ 나래타워(스타벅스): 9층 초록 유리, 북서쪽 둥근 모서리, 1·2층 기둥 ══
PART[0] = '나래타워(스타벅스)'; y = Y(HB['NAR']); F1, FT = 4.3, 3.55; HT = 2 * F1 + 7 * FT; core = NAR.buffer(-1.3, join_style=2); _p = [E(*p) for p in ((1050, 325), (1128, 239), (1290, 222), (1190, 324))]; P = list(NARE)
P = P[:1] + [tuple(p) for p in bez(P[2], P[4], E(1144, 223), 8)] + P[5:]; NG = Polygon(P).buffer(0); Wt = ring(NG)[0]; FN = PP((1042, 336), (1130, 200), (1310, 200), (1200, 330), (1150, 300)); glass = lambda w: w.n[1] < .75 or (w.n[0] > .3)
c_back = PP((1078, 351), (1143, 285), (1175, 320), (1108, 384)); 
for w in ring(NG.buffer(-.7, join_style=2))[0]: w.face('gran', 0, w.L, 0, y - 1.2, y + 2 * F1); 
for w in Wt:
    if w.L < .3: continue
    f_ = max(1, w.L / 9.6)
    for i in range(7): band(w, 'nglass', 0, w.L, y + 2 * F1 + i * FT, y + 2 * F1 + (i + 1) * FT, 0); w.box('paint', -.03, w.L + .03, 0, .32, y + 2 * F1 + i * FT - .1, y + 2 * F1 + i * FT + .12, '#c4cccc', 'ftb')
    w.box('paint', -.03, w.L + .03, -.4, .32, y + HT + 1.5, y + HT + 1.8, '#eceeed', 'ftbk'); band(w, 'nglass', 0, w.L, y + HT, y + HT + 1.5, 0); w.back('paint', 0, w.L, -.3, y + HT, y + HT + 1.5, '#d9dcda')
flat_('groof', NG, y + HT); flat_('paint', NG, y + 2 * F1 - .05, '#c9cdcd'); [w.bot('paint', 0, w.L, -.8, .05, y + 2 * F1 - .1, '#c9cdcd') for w in Wt]
Wb = ring(NG.buffer(-.7, join_style=2))[0]
for w in Wb:
    if w.L < 2.5: continue
    n = max(1, round(w.L / 5)); w.n[1] < .6 and (w.pic('sf_grey', .2, w.L - .2, .04, y, y + F1 - .7, n), band(w, 'nglassd', .1, w.L - .1, y + F1, y + 2 * F1 - .3, .04))
nw = max([w for w in Wt if w.n[0] < -.5 and w.n[1] < -.3], key=lambda w: w.L); nn = max(Wt, key=lambda w: w.n @ np.array((-.05, -1)) * w.L); L = nw.L      # 고산자로 쪽: 둥근 기둥 다섯, 상호 띠
for s in np.linspace(.6, L - .6, 5): p = nw.P(s, -.1, 0); cyl('gran', p[0], p[2], y - .6, y + 2 * F1, .62, n=12, cap=False)
nw.box('gran', 0, L, -.65, .1, y + F1 - .6, y + F1 + .7, None, 'frltb'); tx_(nw, 'narae', L * .42, y + F1 - .28, .86, .16); nw.pic('sf_blk', L * .27, L * .5, -.62, y, y + 3.3, 2); [nw.box('gran', L * .24, L * .52, 0, 1.6 - i * .4, y - .75 + i * .2, y - .55 + i * .2, None, 'frlt') for i in range(3)]
p = nw.P(L * .2, 2.6, 0); f = Fr(p[0] * S + OX, p[2] * S + OZ, atan2(-nw.n[1], nw.n[0])); g_ = y - .2; box3('paint', f, -.12, .12, -.7, .7, g_, g_ + 3.1, '#3a4044', 'nsewt'); sign('ndir', *[(q[0], q[2]) for q in (f(.15, .66, 0), f(.15, -.66, 0))], g_ + .25, g_ + 3.0, 0); q0 = nw.P(L * .72, 1.2, 0); nw.box('gran', L * .55, L * .86, .2, 1.6, y - .8, y + .75, None, 'frlt'); tx_(nw, 'nmir2', L * .7, y + .85, 1.0, 1.0); nw.box('paint', L * .7 - 2, L * .7 + 2, .88, .97, y + .8, y + 1.9, '#e8702a', 'frltk'); [blob(*nw.P(s, .9, y + .95), .6, .35, .5, '#5f8a3c') for s in np.linspace(L * .57, L * .84, 6)]
def srow(w, ks, y0, h, s0, s1, o=.36):                   # 간판 줄
    tot = sum(h * btex.b.SIGNS[k][0] / btex.b.SIGNS[k][1] for k in ks); hh = min(h, h * (s1 - s0) * .97 / tot); gp = (s1 - s0 - tot * hh / h) / max(1, len(ks) - 1); s = s0
    for k in ks: b_ = hh * btex.b.SIGNS[k][0] / btex.b.SIGNS[k][1]; w.box('paint', s, s + b_, .05, o - .02, y0, y0 + hh, '#555a5d', 'frltb'); w.sg(k, s, s + b_, o, y0, y0 + hh, False); s += b_ + gp
srow(nw, ['nyon', 'ndia', 'nyes', 'nneu', 'nmir'], y + 2 * F1 + 1.75 * FT, 1.15, .4, L - .3); srow(nw, ['neye', 'nora', 'nrao', 'nman', 'nyak'], y + 2 * F1 + .15, 1.25, .4, L - .3)
L = nn.L; srow(nn, ['npc', 'nyon', 'ndia', 'nkid', 'nmir', 'nyes'][::1], y + 2 * F1 + 1.75 * FT, 1.15, .3, L - .3); srow(nn, ['nora', 'nyak', 'nman', 'neye', 'nrao', 'nneu'], y + 2 * F1 + .15, 1.25, .3, L - .3)
c = L * .47; nn.box('gran', c - 3.9, c + 3.9, -.8, .2, y + 6.6, y + 2 * F1 - .02, None, 'frltb'); [cyl('white', *(lambda p: (p[0], p[2]))(nn.P(c + s, -.1, 0)), y - .3, y + 6.6, .42, n=10, cap=False) for s in (-3.3, 3.3)]; tx_(nn, 'nstar', c, y + 7.0, .82, .28); nn.pic('sf_blk', c - 2.6, c + 2.6, -.62, y, y + 3.2, 2)
W3 = mass(PP((1078, 351), (1118, 312), (1150, 342), (1108, 384)), 'darkp', y - 1, y + HT + 2.2, 'groofc', .6, '#e2e4e3'); mass(PP((1112, 320), (1145, 286), (1180, 322), (1143, 358)), 'gran', y - 1, y + HT + 3.4, 'groofc', .8, '#eceeed'); acs([(1150, 318), (1156, 312), (1162, 318)], y + HT + 3.4)
out('narae', 'Narae_Tower', NAR.centroid.coords[0])
# ══ 스시도쿠 카미동 · 시올돈: 흰 2층 + 기와 처마 3층 ══
PART[0] = '스시도쿠 카미동'; y = Y(HB['KAM']); K0 = [np.array(p) for p in ring(KAM)[1]]; W_ = mass(KAM, 'white', y - 1.2, y + 7.5, 'groofc', .75, '#d9d8d3'); w = max(W_, key=lambda w: w.n @ np.array((.83, -.55)) * w.L); L = w.L; c = L * .63
w.box('paint', 0, c, 0, .1, y - 1.2, y + 3.75, '#8f5f50', 'frt'); w.box('paint', c, L * .97, 0, .3, y - 1.2, y + 3.85, '#24262c', 'frlt'); w.box('paint', c + .1, L * .99, .1, 1.0, y + 2.75, y + 3.75, '#2a2c33', 'frltb')
w.pic('shop0', .9, L * .38, .14, y + .5, y + 2.75, 1.5); w.box('paint', .8, L * .385, .1, .22, y + .32, y + .5, '#3a2b25', 'frlt'); w.pic('sf_wood', L * .43, L * .6, .14, y, y + 2.8, 1); w.box('paint', c + .7, L * .8, .3, .4, y + .5, y + 2.4, '#33363d', 'frlt'); w.box('paint', c + 1.3, L * .77, .4, .44, y + 1.2, y + 1.7, '#6a5a3a', 'frltb'); w.pic('sf_blk', L * .83, L * .94, .34, y, y + 2.55, .5)
tx_(w, 'aged', L * .13, y + 2.75, 1.0, .16); tx_(w, 'siol', L * .52, y + 2.92, .75, .18); lab(w, 'siol2', L * .34, y + 2.85, .3, .15); w.box('paint', L * .395, L * .425, .1, .3, y + .6, y + 2.3, '#e8cdb8', 'frltb'); p = w.P(L * .41, .33, 0); w.sg('donk', L * .388, L * .432, .33, y + .55, y + 2.35)
for s0, s1 in ((.2, .34), (.41, .57), (.62, .73), (.77, .86)): w.box('paint', L * s0 - .1, L * s1 + .1, 0, .07, y + 4.1, y + 6.1, '#22272a', 'frltb'); quad('nglass', w.P(L * s0, .1, y + 4.2), w.P(L * s1, .1, y + 4.2), w.P(L * s1, .1, y + 6.0), w.P(L * s0, .1, y + 6.0), ((0, 1), (.4, 1), (.4, 0), (0, 0)))
w.pic('w_wht', L * .91, L * .98, .06, y + 4.2, y + 6.0, .34)
w.box('white', L * .04, L * .18, 0, 1.1, y + 4.0, y + 4.14, None, 'frltb'); [w.box('paint', L * .04 + s, L * .04 + s + .05, 1.0, 1.06, y + 4.14, y + 5.5, '#eceae4', 'frltbk') for s in np.arange(0, L * .14, .3)]; w.box('paint', L * .04, L * .18, 1.0, 1.08, y + 5.45, y + 5.53, '#eceae4', 'frltbk'); w.pic('w_wht', L * .07, L * .15, .05, y + 4.1, y + 6.4, .34)
w.box('paint', L * .36, L * .99, 0, .85, y + 7.5, y + 7.85, '#26282b', 'frltb'); tx_(w, 'kami', L * .33, y + 6.15, 1.45, .12) if 0 else None
w.box('paint', L * .2, L * .36, 0, .03, y + 6.2, y + 8.2, '#f1f0ec', 'f') if 0 else None; tx_(w, 'kami', L * .285, y + 6.2, 2.0, .12); tx_(w, 'kamil', L * .165, y + 6.3, 1.9, .12)
tx_(w, 'kamis', L * .66, y + 6.45, .78, .12)
p3 = [np.array(w.P(s * L, o, 0))[[0, 2]] * S + (OX, OZ) for s, o in ((.38, -.5), (.995, -.5), (.93, -9.0), (.42, -9.0))]; g3 = Polygon(p3).intersection(KAM); W3 = mass(g3, 'white', y + 7.5, y + 10.2, 'groofc', 0); hipr('tile', g3, y + 10.2, 1.9, .8)
for v in W3: v.n @ w.n > .8 and (v.pic('w_wht', v.L * .84, v.L * .95, .05, y + 8.4, y + 10.0, .34), v.box('paint', v.L * .36, v.L * .48, 0, .3, y + 8.6, y + 9.4, '#33373a', 'frltb'))
P = along(LineString([w.P(.3, -.2, 0)[::2], w.P(L * .37, -.2, 0)[::2]]), 99); P = [(p[0] * S + OX, p[1] * S + OZ) for p in P]; fence(P, 'rail', .95, None, [(y + 8.2) * S] * len(P))
for s in (.09, .3, .52): p = w.P(L * s, -.4, 0); cyl('paint', p[0], p[2], y + 8.2, y + 10.4, .06, n=5, col='#2a4a7a'); [blob(p[0] + d, y + 10.3, p[2], .2, .26, .2, '#f2e6b4') for d in (-.35, .35)]
v = max(W_, key=lambda v: v.n @ np.array((-.5, -.85)) * (v.L > 4)); tx_(v, 'gen', v.L * .45, y + 4.2, 3.0, .1)
out('kami', 'Sushidoku_Kamidong', KAM.centroid.coords[0])
