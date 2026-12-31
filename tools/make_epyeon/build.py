# 청구이편한세상 모델 — python3 build.py 출력폴더 → danji·gate·shops·signs .glb (공통 함수는 make_haengdang·make_prugio build.py를 쓴다)
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); rd_ = lambda p: open(os.path.join(HERE0, p), encoding='utf8').read(); sys.path.append(os.path.join(HERE0, '../make_xi'))
_hd, _st, _pr = rd_('../make_haengdang/build.py'), rd_('../make_haengdang/stores.py'), rd_('../make_prugio/build.py')
_hd = _hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")].replace("exec(_g); exec(", "_g = _g.replace(\"'conc' if ea[i] - ha[i] > 1.2\", \"wmat(p) if ea[i] - ha[i] > 1.2\").replace(\"else 'conc', lo[0]\", \"else wmat(p), lo[0]\"); exec(_g); exec(", 1); exec(_hd); import ground as GR; _un, PS = GR._un, GR.PS
near = lambda p, x, y, r: Point(p).distance(Point(D(x, y))) < r
def rname(p): q = Point(p); return min(ROADS, key=lambda r: r.line.distance(q)).name
def wmat(p):                                            # 옹벽 무늬: 길가는 붉은 세로살, 단지 안은 분홍갈색 돌
    if SITE.exterior.distance(Point(p)) > 3: return 'epst'
    return 'nstone' if OTH.distance(Point(p)) < 3 else 'epst' if rname(p) == '청구로 서쪽' or near(p, 1172, 700, 24) else 'eslat'
_q = random.Random(5); VR = lambda x, y, h: (X(D(x, y)[0]), h, Z(D(x, y)[1])); G0 = lambda x, y: Y(hp(gha, x, y))
NOT = unary_union([F_(k, 3) for k in FPR] + [r[1] for r in REG if r[0] in ('stair', 'path', 'drive', 'garage', 'plaza', 'walk', 'shop', 'front', 'play')] + [L_(*P).buffer(9) for P in (PT1, PT2, PT3)])
exec(_pr[_pr.index('def scatter('):_pr.index('# ══ 단지와 땅')]); exec(_pr[_pr.index('def curb('):_pr.index('_sg = ')]); exec(_pr[_pr.index('def stair_rails('):_pr.index('stair_rails(SA, SB')]); exec(_st[_st.index('def bshell('):_st.index('def roofbits(')])
_sg = lambda line, pt: 1 if line.parallel_offset(5, 'left').distance(Point(D(*pt))) < line.parallel_offset(5, 'right').distance(Point(D(*pt))) else -1
def fw(p, q, to):                                       # px 두 점 벽, 앞면이 to(px)를 본다
    w = Wall(D(*p), D(*q)); c = w.P(w.L / 2, 0, 0); t = VR(*to, 0); return w if (np.array((t[0] - c[0], t[2] - c[2])) @ w.n) > 0 else Wall(D(*q), D(*p))
def plate(p, q, to, h, sg_=True, y=None, th=.45, cg=True):       # 문패벽: 분홍갈색 돌담 + 주황 간판
    w = fw(p, q, to); y = min(G0(*p), G0(*q)) if y is None else y; w.box('epst', 0, w.L, -th, 0, y - .8, y + h, None, 'frltk'); w.box('paint', -.04, w.L + .04, -th - .04, .05, y + h, y + h + .1, '#8f6f67', 'frltk')
    if sg_: k = min(2.6, w.L * .55); bd(w, 'epn', w.L / 2 - k / 2, w.L / 2 + k / 2, y + h * .3, y + h * .3 + k / 3, .1); cg and lab(w, 'cg', w.L / 2, y + h * .3 + k / 3 + .12, .42, .04)
    return w
# ══ 단지와 땅 ══
PART[0] = '단지'; ground()
GP = G_((760, 930), (812, 952), (790, 1022), (730, 1006)); OPEN = [GP.buffer(1), L_((934, 834), (950, 864)).buffer(5.2), L_((1186, 672), (1176, 672)).buffer(7), L_((1160, 688), (1149, 716)).buffer(3), G_((1255, 555), (1290, 545), (1540, 770), (1590, 850), (1540, 850), (1480, 800), (1410, 740)).buffer(1)]; OPN = unary_union(OPEN)
okf = lambda rn: (lambda x, y: not OPN.contains(Point(D(x, y))) and OTH.distance(Point(D(x, y))) > 5 and rname(D(x, y)) == rn)
def top_(p): return max(float(outer(*p)[0]) + .3, float(gha(*p)[0]))
def rail_(P, m, h, col=None, post=.06, ev=2): H = [top_(p) for p in P]; fence(P, m, h, col, H, post, ev)
for c in edge_pts(B_M, .6, lambda x, y: okf('청구로 서쪽')(x, y) and x > 712):              # 청구로 방음벽: 아래 붉은 세로살, 위 검은 격자, 돌기둥
    H = [top_(p) for p in c]; fence(c, 'eslat', 1.3, None, H); fence(c[::-1], 'eslat', 1.3, None, H[::-1]); fence(c, 'bfence', 2.7, None, H)
    for p, h in list(zip(c, H))[::3]: f = Fr(*p, 0); box3('epst', f, -.22, .22, -.22, .22, Y(h) - .6, Y(h) + 2.85, None, 'nsewt')
for rn in ('청구로4길', '다산로32·34길', '다산로36길 북서쪽'):
    for c in edge_pts(B_M, .55, okf(rn)): rail_(c, 'bfence', 1.15, '#2b2a2a'); [bush(*p, .85, _q.choice(['#4f7a38', '#5f8a3c', '#476f33'])) for q in [LineString(c)] if q.length > 8 for s in np.arange(2, q.length, 4.2) for p in [q.parallel_offset(2.3, 'left').interpolate(s).coords[0]] if SITE.contains(Point(p)) and not NOT.contains(Point(p))]
cen = (1100, 950)
curb(R_C.line, _sg(R_C.line, cen) * 11.7, lambda x, y: x > 712 and x < 1255 and not 905 < x < 925)
curb(R_4.line, _sg(R_4.line, cen) * 7.1, lambda x, y: 828 < y < 1096 and not 938 < y < 1022); curb(R_4.line, -_sg(R_4.line, cen) * 7.1, lambda x, y: 830 < y < 1090 and not 960 < y < 1000)
curb(R_32.line, _sg(R_32.line, cen) * 5.1, lambda x, y: x > 852 and not (928 < x < 972 and y > 800) and not 1150 < x < 1205 and y < 850 and x < 1235)
curb(R_36.line, _sg(R_36.line, cen) * 7.1, lambda x, y: x > 1400 and x < 1742 and not 1482 < x < 1560 and not 1420 < x < 1440)
# 게임이 보도를 비워 두는 갈림길 맞은편·모퉁이를 보도블록으로 받친다
_car = unary_union([LineString(np.array(r.line.coords)).buffer(r.w / 2 if r is not R_4 else 4.5) for r in ROADS] + [LineString([W0, (-919.5, -923.5)]).buffer(11), substring(R_4.line, 0, R_4.line.project(Point(D(*J32)))).buffer(6.5), L_((554, 1078), J4).buffer(11)]); _wk = unary_union([l.buffer(h - .3) for r in ROADS for l, h in r.parts])
for g_ in geoms(unary_union([_wk.intersection(Point(D(*J)).buffer(b_)) for J, b_ in ((J4, 34), (J32, 20), (J34, 24))]).difference(_car).difference(SITE.buffer(-.1)).difference(OTH), .5): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .43)) for c in cells(g_, 4)]
# ── 지하주차장 입구 ──
for P, y, yt, o0, o1, h, k in ((PT1, T1, T2, .24, .76, 2.6, 'out1'), (PT2, YP2, T2, .32, .68, 2.5, 'out2'), (PT3, YP3, T1, .12, .88, 2.3, 'out3')):
    w = portal(*P, Y(y), Y(yt) + .02, o0, o1, h, 5.25, 'epst'); L = w.L; w.box('epst', -.1, L + .1, -.28, .16, Y(yt) + .2, Y(yt) + .75, None, 'frltk'); lab(w, k, L / 2, Y(y) + h + .06, .42, .08); fence([D(*(np.array(P[0]) * (1 - t) + np.array(P[1]) * t)) for t in np.linspace(0, 1, 6)], 'bfence', 1.5, None, [yt] * 6)
    w.box('paint', L * o0, L * o0 + .12, 0, .12, Y(y), Y(y) + h, '#e2b52c', 'frl'); w.box('paint', L * o1 - .12, L * o1, 0, .12, Y(y), Y(y) + h, '#e2b52c', 'frl')
# 출입구3 왼쪽 계단탑·오른쪽 경비실 문패벽
f = Fr(*D(1192, 712), radians(26)); y = Y(YP3); box3('epst', f, -2.0, 2.0, -2.4, 2.4, y - 1, y + 8.2, None, 'nsewt'); [box3('paint', f, -2.05, -1.98, -1.4, .9, y + a, y + a + 1.5, '#4d6064', 'nsewt') or box3('paint', f, -1.2, 1.2, -2.45, -2.38, y + a, y + a + 1.5, '#4d6064', 'nsewt') for a in (3.0, 5.6)]
plate((1146, 676), (1124, 668), (1140, 640), 2.4)
# 106·109동 사이: 승강 계단탑(유리 가로살)과 단 끝 난간, 비탈길 돌벽·난간
f = Fr(*D(1166, 973), radians(-62)); y = Y(T1); box3('epst', f, -2.6, 2.6, -2.2, 2.2, y - .5, Y(T2) + 3.4, None, 'nsewt'); [box3('paint', f, a - .03, a + .03, -1.5, 1.5, y + 2.6, Y(T2) + 2.7, '#6f8a88', 'nsewt') for a in (-2.6, 2.6)]; [box3('paint', f, s * 2.66 - .05, s * 2.66 + .05, -1.55, 1.55, y + 2.6 + i * .6, y + 2.72 + i * .6, '#c9cdca', 'nsewtb') for s in (-1, 1) for i in range(int((Y(T2) + 2.7 - y - 2.6) / .6))]; box3('paint', f, -1.0, 1.0, -2.26, -2.18, y, y + 2.3, '#33413f', 'nsew')
for s in (-1, 1): srail([PS('106', v, s * 2.35) for v in np.linspace(-9.5, 16, 10)], '#c4c8ca', 1.0, .06, 2.4, lambda t: hp(gha, *PS('106', -9.5 + 25.5 * t)))
[cyl('paint', *(lambda p: (X(D(*p)[0]), Z(D(*p)[1])))(PS('106', -10.5, o)), Y(T1), Y(T1) + .85, .09, n=8, col='#2b2c2d') for o in (-1.6, 0, 1.6)]
# 동 밑 유리벽: 관리사무소·문고(106), 어린이집(103), 휘트니스(109)
def fedge(k, x, y, mn=4):
    P = list(FPR[k].exterior.coords); c = Point(D(x, y)); g = FPR[k]; E_ = [(a, b_) for a, b_ in zip(P, P[1:]) if dist(a, b_) / S > mn]; a, b_ = min(E_, key=lambda e: dist(np.mean(e, 0), (c.x, c.y))); w = Wall(a, b_); m = (np.array(a) + b_) / 2 + w.n * .4; return Wall(b_, a) if g.contains(Point(m)) else w
for k, x, y, sg_ in (('106', 1078, 1060, 'mgmt'), ('106', 1099, 1076, None), ('103', 1033, 1172, 'kid'), ('103', 1049, 1167, None), ('109', 1174, 958, 'fitc'), ('109', 1169, 929, None)):
    w = fedge(k, x, y); yb = Y(BASE[k]); n_ = w.L; w.box('epst', .1, n_ - .1, 0, .3, yb - .4, yb + .5, None, 'frlt'); band(w, 'w_low', .3, n_ - .3, yb + .5, yb + 2.75, .16); w.box('epst', .1, n_ - .1, 0, .38, yb + 2.75, yb + 3.3, None, 'frltb'); sg_ and lab(w, sg_, n_ / 2, yb + 2.8, .44, .42)
# 광장 원형 화단·조형물·국기·안내판
def bed(x, y, r, wall='#a4837a', kinds=1):
    c = D(x, y); cx, cz = X(c[0]), Z(c[1]); g = YG(*c); cyl('paint', cx, cz, g - .2, g + .5, r, n=20, col=wall); cyl('paint', cx, cz, g + .3, g + .52, r - .28, n=20, col='#5d7a3c'); [blob(cx + (r - .6) * cos(a), g + .75, cz + (r - .6) * sin(a), .55, .45, .55, _q.choice(['#4f7a38', '#5f8a3c'])) for a in np.linspace(0, 2 * pi, max(6, int(r * 4)))[:-1]]; kinds and tree(*c, 'round', .72)
bed(1072, 936, 2.4); bed(1116, 948, 2.2); bed(1054, 976, 2.6); bed(1130, 783, 2.6)
for x, y, r in ((1046, 992, .62), (1049, 996, .45)): p = D(x, y); g = YG(*p); [blob(X(p[0]), g + .35 + i * .5, Z(p[1]), r * (1 - i * .16), .3, r * (1 - i * .16), '#6f716f') for i in range(4)]
for x, y, r, c in ((1066, 1096, .6, '#b9bec2'), (1070, 1092, .42, '#b9bec2'), (1160, 778, .5, '#3a5a86'), (1166, 776, .38, '#3a5a86'), (1171, 779, .3, '#4a7a5a')): p = D(x, y); blob(X(p[0]), YG(*p) + r * .8, Z(p[1]), r, r, r, c)
flag(1062, 1088, G0(1062, 1088), 8, '#f4f5f5')
for x, y, a in ((1040, 1074, -.6), (1120, 832, .5), (1098, 986, -1.2)): f = Fr(*D(x, y), a); g = YG(*D(x, y)); box3('paint', f, -.42, .42, -.09, .09, g, g + 1.9, '#33413f', 'nsewt'); [_sign0('guide', *[(lambda q: (q[0], q[2]))(f(-s * .4, s * .09, 0)) for s in ((s0), (-s0))][:2] if 0 else ((lambda q: (q[0], q[2]))(f(-.4 * s0, .1 * s0, 0)), (lambda q: (q[0], q[2]))(f(.4 * s0, .1 * s0, 0))), g + .1, g + 1.85, .01) for s0 in (1, -1)]
# ── 놀이터 ──
slide(*D(1230, 1022), .6); swing(*D(1246, 1036), 1.4); [bench(1236 + 38 * cos(a), 1028 + 38 * sin(a), -a + pi / 2) for a in np.linspace(.3, 2 * pi + .3, 8)[:-1]]
for a in np.linspace(0, 2 * pi, 41)[:-1]:               # 놀이터 둥근 돌담(동쪽·서쪽이 트임)
    if abs(sin(a)) > .3: b_ = a + 2 * pi / 40; p, q = [(RC1[0] + 25.5 * KP * cos(t), RC1[1] + 25.5 * KP * sin(t)) for t in (a, b_)]; [quad('epst', V3(u, Y(T2)), V3(v, Y(T2)), V3(v, Y(T2) + .7), V3(u, Y(T2) + .7)) for u, v in ((p, q), (q, p))]
c = D(874, 878); blob(X(c[0]), YG(*c) + .9, Z(c[1]), 1.5, 1.2, 1.5, '#2f55b0'); slide(*D(884, 882), .4, '#2f55b0', '#4f7fd0', '#f0c02e'); [bench(x, y, a) for x, y, a in ((858, 894, .5), (902, 872, -.4), (880, 898, .4))]
slide(*D(1249, 626), 1.2, '#d8433a', '#2f8f7c'); [bench(1249 + 20 * cos(a), 628 + 20 * sin(a), -a + pi / 2) for a in (.4, 2.4, 4.2)]
slide(*D(1720, 1014), .7, '#2f8f7c', '#d8433a', '#5f9ac0')
for i in range(5): c = D(1730 + i * 3, 1022 - i * 5); f = Fr(*c, .7); g = YG(*c); OTH.distance(Point(c)) > 1 and SITE.contains(Point(c)) and box3('gran', f, -.3, .3, -.3, .3, g - .3, g + 2.6, None, 'nsewt')
pav(1190, 1150, 2.2, 4, '#5a4a40'); pav(1100, 1140, 2.0, 4, '#5a4a40'); pav(1300, 1010, 2.2, 6, '#5a4a40')
_c = [D(*p) for p in ((1119, 1175), (1152, 1157), (1181, 1186), (1145, 1211), (1119, 1175))]; [fence([a, b_], 'wire', 3.0, '#4f6a58') for a, b_ in zip(_c, _c[1:])]
for x, y in ((1132, 1178), (1167, 1191)): c = D(x, y); cx, cz = X(c[0]), Z(c[1]); g = YG(*c); cyl('paint', cx, cz, g, g + 3.0, .07, n=6, col='#e9eaea'); f = Fr(*c, atan2(1184 - y, 1150 - x)); box3('paint', f, .3, .36, -.7, .7, g + 2.6, g + 3.5, '#f2f3f3', 'nsewtb')
# ── 상가 뒤: 재활용 창고(검은), 107·103동 옆 창고 ──
for x, y, a, l in ((1356, 684, radians(43), 5), (984, 1150, radians(116), 3.4), (1292, 900, radians(26), 2.6)): f = Fr(*D(x, y), a); g = YG(*D(x, y)); box3('paint', f, -l, l, -1.2, 1.2, g - .2, g + 2.3, '#2f3031', 'nsew'); box3('paint', f, -l - .25, l + .25, -1.5, 1.5, g + 2.3, g + 2.5, '#3b3c3d', 'nsewtb'); box3('paint', f, -l * .5, l * .5, 1.2, 1.24, g, g + 2.0, '#17181a', 's')
for x, y, a in ((1340, 712, 1.1), (1352, 724, 1.1), (1382, 726, .74), (1300, 882, .45), (1312, 888, .45), (1540, 838, .75), (1552, 866, .8), (1566, 880, .8), (1590, 904, .8), (1604, 916, .8), (1586, 926, .8), (806, 1034, .3), (824, 1040, .3), (1000, 1156, -1.15), (1590, 884, .8)): car(*D(x, y), a)
# ── 후문 ──
plate((932, 852), (912, 847), (920, 815), 2.2, cg=False); plate((953, 844), (962, 830), (935, 815), 2.2, False)
f = Fr(*D(944, 853), radians(-28)); g = YG(*D(944, 853)); [box3('paint', f, a - .04, a + .04, -.04, .04, g, g + 1.6, '#2b2c2d', 'nsewt') for a in np.arange(-2.4, 2.5, .3) if abs(a) > .9]; [box3('paint', f, a, b_, -.03, .03, g + h, g + h + .07, '#2b2c2d', 'nsewtb') for a, b_ in ((-2.4, -.9), (.9, 2.4)) for h in (.15, 1.5)]
# ── 산책로 입구: 볼라드·환기구 건물·안내 ──
for t in (-1, 0, 1): c = np.array(D(1500, 812)) + np.array((.79, .6)) * t * 2.2; cyl('paint', X(c[0]), Z(c[1]), YG(*c), YG(*c) + .85, .09, n=8, col='#2b2c2d')
f = Fr(*D(1516, 822), radians(43)); g = YG(*D(1516, 822)); box3('epst', f, -2.4, 2.4, -1.4, 1.4, g - .5, g + 2.6, None, 'nsewt'); box3('eslat', f, -1.8, 1.8, -1.45, -1.4, g + .7, g + 2.2, None, 'n'); box3('eslat', f, -2.45, -2.4, -1.0, 1.0, g + .7, g + 2.2, None, 'w')
srail([p for p in ((1394, 978), (1409, 947), (1438, 923), (1459, 893), (1476, 860), (1490, 832))], '#2b2a2a', 1.0, .06, 2.2)
# ── 모퉁이 문패벽: 청구로(둥글게 꺾임)·다산로32길 ──
for P, to in ((((712, 1090), (703, 1108), (718, 1118), (742, 1129)), (680, 1140)), (((829, 826), (836, 811), (856, 815)), (815, 790))):
    P = [tuple(np.array(P_(*(lambda q: (B_M.buffer(.12).exterior.interpolate(B_M.buffer(.12).exterior.project(Point(D(*q)))).coords[0]))(p)))) for p in P]; g = min(float(outer(*D(*p))[0]) for p in P); m = max(range(len(P) - 1), key=lambda i: dist(P[i], P[i + 1])); [plate(a, b_, to, 3.5 if len(P) == 4 else 2.9, len(P) == 3 or i == m, Y(g) + .3) for i, (a, b_) in enumerate(zip(P, P[1:]))]
# ── 114·115동 앞마당: 문패벽·관리실·생울타리 ──
plate((1572, 842), (1558, 829), (1590, 800), 2.6)
f = Fr(*D(1528, 822), radians(43)); g = YG(*D(1528, 822)); box3('epst', f, -1.5, 1.5, -1.2, 1.2, g - .4, g + 1.0, None, 'nsew'); box3('paint', f, -1.4, 1.4, -1.1, 1.1, g + 1.0, g + 2.3, '#4d6064', 'nsew'); box3('paint', f, -2.0, 2.0, -1.7, 1.7, g + 2.3, g + 2.6, '#6a6866', 'nsewtb'); [cyl('epst' if 0 else 'paint', *(lambda q: (q[0], q[2]))(f(s * 1.6, -1.4, 0)), g - .2, g + 2.3, .16, n=8, col='#a4837a') for s in (-1, 1)]
for c in edge_pts(B_M, 2.0, lambda x, y: x > 1572 and y < 985 and rname(D(x, y)) == '다산로36길 북서쪽' and OTH.distance(Point(D(x, y))) > 6): rail_(c, 'bfence', 1.0, '#2b2a2a'); [bush(*p, 1.0, '#6d9a43') for p in LineString(c).segmentize(1.9).coords[::1]]
[(lambda c: (cyl('paint', X(c[0]), Z(c[1]), YG(*c), YG(*c) + .6, .5, .6, 10, '#7a4a38'), blob(X(c[0]), YG(*c) + .85, Z(c[1]), .6, .4, .6, _q.choice(['#c95a6a', '#e0a83c', '#5f8a3c']))))(D(x, y)) for x, y in ((1536, 822), (1546, 832), (1276, 556), (1318, 600), (1372, 652), (1412, 690))]
# ── 가로등·벤치 ──
[lamp(*D(x, y)) for x, y in ((916, 1006), (954, 1052), (1030, 1064), (1052, 1012), (1078, 946), (1112, 872), (1146, 840), (1212, 826), (1318, 752), (1296, 866), (1196, 1056), (1322, 1050), (1398, 978), (1446, 922), (1482, 852), (958, 900), (900, 900), (1090, 1160), (1130, 1156))]
[bench(x, y, a) for x, y, a in ((1040, 960, .4), (1112, 985, -.5), (1118, 776, .3), (1462, 746, -.75), (1476, 760, -.75))]
# 나무: 시야를 가리지 않게 둘레 띠와 건물 사이에만
ring_ = SITE.difference(SITE.buffer(-13)).difference(OTH.buffer(4)); scatter(ring_.intersection(G_((660, 1300), (660, 1060), (760, 1010), (1000, 1190), (1250, 1180), (1380, 1060), (1300, 1300))), 34, ('pine', 'pine', 'round', 'maple'), 9.5, (.8, 1.1), 2.2)
scatter(ring_.intersection(G_((740, 960), (800, 760), (960, 800), (1010, 600), (1200, 640), (1160, 700), (1050, 700), (960, 860), (830, 940))), 26, ('pine', 'round', 'pine', 'ginkgo'), 8.5, (.75, 1.05), 2.2); scatter(G_((840, 860), (930, 850), (950, 930), (840, 920)), 6, ('round', 'pine'), 9, (.7, .9))
scatter(G_((800, 1000), (900, 1050), (960, 1110), (900, 1170), (760, 1120)), 8, ('round', 'maple', 'pine'), 11, (.7, .95)); scatter(G_((1040, 1000), (1100, 1000), (1090, 1050), (1050, 1060)), 3, ('round',), 11, (.7, .85)); scatter(G_((1165, 960), (1240, 950), (1300, 1010), (1260, 1120), (1180, 1080)), 9, ('round', 'maple', 'pine'), 12, (.7, .95))
scatter(G_((1330, 900), (1440, 820), (1470, 830), (1400, 960), (1385, 960)), 13, ('round', 'pine', 'maple'), 10, (.8, 1.1)); scatter(G_((1490, 870), (1560, 950), (1660, 1030), (1560, 1020), (1450, 945)), 16, ('pine', 'round', 'pine'), 9.5, (.8, 1.1), 2.2); scatter(G_((1690, 960), (1760, 1020), (1720, 1040), (1690, 1000)), 5, ('pine',), 7, (.75, .95), 2)
scatter(G_((1420, 720), (1500, 790), (1470, 840), (1430, 800)), 7, ('pine', 'round'), 9, (.75, .95), 2.4); scatter(G_((1200, 690), (1262, 590), (1300, 640), (1230, 740)), 5, ('round', 'pine'), 10, (.7, .9), 2.4); scatter(G_((1160, 740), (1200, 740), (1200, 790), (1150, 770)), 2, ('round',), 9, (.7, .8)); scatter(G_((1040, 760), (1130, 790), (1120, 860), (1080, 880)), 4, ('round', 'pine'), 11, (.7, .9))
bz_ = B_M.buffer(-3).difference(NOT.buffer(.4)); n_ = 0
for k in FPR:                                            # 동 둘레 낮은 관목
    l = F_(k, 2.4).exterior
    for s in np.arange(0, l.length, 7.5):
        p = l.interpolate(s + _q.uniform(0, 3)).coords[0]
        if bz_.buffer(2).contains(Point(p)) and SITE.contains(Point(p)) and not unary_union([r[1] for r in REG if r[0] in ('path', 'drive', 'stair', 'plaza', 'walk', 'garage')]).buffer(1).contains(Point(p)): bush(*p, _q.uniform(.7, 1.0)); n_ += 1
out('danji', 'CheongguEpyeon')
exec(open(os.path.join(HERE, 'shops.py'), encoding='utf8').read())
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
out('signs', 'EpyeonSigns'); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
