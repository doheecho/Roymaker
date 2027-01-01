# 신당KCC스위첸: 땅·문주·SWITZEN 유리집·큰 계단·돌판 옹벽·지하주차장 입구·위쪽 주차장·놀이터
PART[0] = '신당KCC스위첸'; groundof(B_); yk = Y(KD)
# ── 문주(흰 ㄷ자 틀) ── 난계로를 보는 벽. s = 북 → 남
w = fw((103, 1212), (106, 1296), (20, 1250)); L = w.L; yg = Y(eo(84, 1250)); T_ = yg + 7.4; lo = yg + 5.2
w.box('kwht', 0, 1.3, -3.2, 0, yg - 1.5, T_, None, 'frltk'); w.face('kwood', .0, .0, 0, 0, 0) if 0 else None
w.rt('kwood', 1.32, -3.15, -.05, yg - .5, lo + .6)
w.box('kwht', 1.3, L, -.5, 0, lo + .55, T_, None, 'ftbk'); w.top('kwht', 0, L, -3.2, 0, T_); w.rt('kwht', L, -3.2, 0, lo, T_); w.back('kwht', 1.3, L, -3.2, lo + .55, T_)
quad('kwood', w.P(1.3, -3.2, lo + .0), w.P(L - 5.6, -3.2, lo + .55), w.P(L - 5.6, -.0, lo + .55), w.P(1.3, 0, lo + .0)) ; quad('kwood', w.P(1.3, 0, lo), w.P(L - 5.6, 0, lo + .55), w.P(L - 5.6, -3.2, lo + .55), w.P(1.3, -3.2, lo)); w.face('kwood', 1.3, L - 5.6, -.02, lo, lo + .56)
w.box('paint', .9, L - 5.0, -3.0, .9, lo - .62, lo - .36, '#3c3f42', 'frltbk'); tx_(w, 'kgate', 4.6, lo + .95, .95, .06)
# 남쪽 흰 벽과 유리집
w.box('kwht', L - 1.0, L + 2.6, -3.4, 0, yg - 1.5, T_, None, 'frltk'); lab(w, 'addr', L + 1.0, yg + 1.2, .36, .04)
w.box('hmet', L - 6.4, L - .9, -3.0, .35, yg - .6, yg + .12, None, 'frlt'); w.box('hmet', L - 6.4, L - .9, -3.0, .35, yg + 2.75, yg + 3.95, None, 'frltbk'); band(w, 'tealg', L - 6.3, L - 1.0, yg + .1, yg + 2.75, .32); w.lt('tealg', L - 6.35, -3.0, .32, yg + .1, yg + 2.75); w.back('hst', L - 6.4, L - .9, -2.9, yg + .1, yg + 2.75); tx_(w, 'switz', L - 3.6, yg + 3.1, .62, .4)
w.lt('kwht', L - 5.6, -3.2, 0, yg + 3.9, lo + .6)
# ── 계단 난간·가운데 화단 ──
for a, b_, w_, h0, h1_ in STAIR[2:]:
    u = (b_ - a) / np.hypot(*(b_ - a)); v = np.array((-u[1], u[0])); [srail([P_(*(a + v * o)), P_(*(b_ + v * o))], '#8b9093', 1.0, .055, 2.0, lambda t, h0=h0, h1_=h1_: h0 + (h1_ - h0) * t) for o in (-w_ / 2 + .25, w_ / 2 - .25)]
[bush(*D(x, y), _q.uniform(.6, .9)) for x, y in ((120, 1244), (132, 1240), (146, 1234), (158, 1228), (168, 1224))]
# ── 길가 바위 쌓기와 소나무 ──
NE = B_.buffer(-1.2).exterior; rk = [p for p in pts(LineString(NE.coords), 2.3) if NAN.distance(Point(p)) < 25.5 and not 1198 < P_(*p)[1] < 1302 and 1078 < P_(*p)[1] < 1390]
for p in rk: u = _q.uniform(.8, 1.3); cyl('paint', X(p[0]), Z(p[1]), YG(*p) - .6, YG(*p) + .7 * u, .85 * u, .55 * u, 7, _q.choice(['#b4b3ae', '#a5a49f', '#c0bfba', '#979691', '#8a8b83']))
scatter(G_((112, 1090), (150, 1066), (126, 1100), (150, 1160), (168, 1200), (110, 1205), (92, 1190)), 6, ('pine',), 12.5, (.85, 1.1), 2.4); scatter(G_((80, 1304), (104, 1306), (134, 1372), (152, 1422), (118, 1408), (80, 1385)), 5, ('pine', 'pine', 'maple'), 12.5, (.85, 1.1), 2.4); [bench(x, y, 1.45) for x, y in ((104, 1190), (101, 1202))]
# ── 지하주차장 입구 ──
ye = Y(YE); w = portal((336, 1111), (293, 1111), ye, yk, .12, .86, 2.6, 5.4, 'kst') if hasattr(D, '__call__') else None; L = w.L
w.box('ktile', .9, L - .9, -.05, .22, ye + 2.95, ye + 3.95, None, 'frltb'); lab(w, 'pk', L / 2, ye + 3.1, .7, .25); w.box('paint', .7, L - .7, .0, .9, ye + 2.62, ye + 2.9, '#55595c', 'frltb'); w.box('kst', -.1, L + .1, -.3, .18, yk, yk + .9, None, 'frltk')
# ── 북쪽 돌판 옹벽: 띠창·통풍창과 위 난간벽 ──
EDG = [(293, 1113), (262, 1130), (246, 1124)]; WL = [(337, 1112), (404, 1108), (446, 1082), (500, 1060), (530, 1062), (546, 1080)]
def wallrun(P, st=9):
    L0 = L_(*P).intersection(B_); return [list(q.coords) for q in (L0.geoms if hasattr(L0, 'geoms') else [L0])]
for a, b_ in zip(WL, WL[1:]):
    w = fw(a, b_, (a[0] + b_[0]) / 2 and ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2 - 60)); lw = min(Y(eo(*(np.array(a) + (0, -10)))), Y(eo(*(np.array(b_) + (0, -10)))), yk - .5)
    w.box('kst', 0, w.L, -.35, .28, lw - 1.0, yk + 1.05, None, 'frltk'); w.box('paint', 0, w.L, -.4, .33, yk + 1.05, yk + 1.17, '#9a9a9e', 'frltk')
    if yk - lw > 2.1 and w.L > 5:
        n = max(1, int(w.L // 8)); [(band(w, 'kwin', s0 + .7, s0 + w.L / n - .7, yk - 1.35, yk - .75, .31), band(w, 'klou', s0 + .7, s0 + w.L / n - .7, yk - 1.95, yk - 1.37, .31)) for s0 in np.arange(n) * w.L / n]
for a, b_ in zip(EDG, EDG[1:]): w = fw(a, b_, (230, 1080)); w.box('kst', 0, w.L, -.3, .22, ye - .8, yk + 1.05, None, 'frltk')
# 길가 난간(남쪽 보도)과 둥근 나무
P = [p for p in pts(R10.line.parallel_offset(R10.w / 2 + .5, 'right'), 3) if 170 < P_(*p)[0] < 578 and not 262 < P_(*p)[0] < 338]
for run in np.split(np.array(P), [i + 1 for i in range(len(P) - 1) if dist(P[i], P[i + 1]) > 6]): len(run) > 1 and fence([tuple(p) for p in run], 'krail', 1.0, '#55585b', [float(outer(*p)[0]) + .4 for p in run], .05, 2)
for x, y in ((352, 1100), (384, 1100), (414, 1094), (440, 1076)): B_.contains(Point(D(x, y))) and tree(*D(x, y), 'pine', .62)
# ── 윗마당 ── 주차장·경계턱·정자·재활용장·놀이대·차단기·나무
for i in range(7): x, y = 420 + i * 17, 1128 - i * 7.4; car(*D(x, y), 1.15) if i not in (2, 5) else None
for i in range(4): x, y = 452 + i * 17, 1098 - i * 9; car(*D(x, y), 1.15) if i != 1 else None
f = Fr(*D(572, 1121), .05); [box3('paint', f, -.25, .25, s * 2.6 - .25, s * 2.6 + .25, yk, yk + 1.2, '#3a78a8') for s in (-1, 1)]; bar('paint', f(0, -2.4, yk + 1.05), f(0, 2.2, yk + 1.05), .1, '#f0f0ee'); box3('kst', f, 1.8, 5.0, 3.6, 4.0, yk - .3, yk + 1.5)
c_ = (247, 1274); f = Fr(*D(*c_), -.5); [box3('kwood', f, a - .12, a + .12, b_ - .12, b_ + .12, yk, yk + 2.7, None, 'nsew') for a in (-2.4, 2.4) for b_ in (-1.9, 1.9)]; box3('paint', f, -2.9, 2.9, -2.4, 2.4, yk + 2.7, yk + 2.95, '#8b9093'); box3('wood', f, -1.5, 1.5, -.4, .4, yk + .42, yk + .5)
f = Fr(*D(270, 1231), radians(28)); [box3('paint', f, a - .06, a + .06, b_ - .06, b_ + .06, yk, yk + 2.3, '#5d6265', 'nsew') for a in (-4.8, 0, 4.8) for b_ in (-.9, .9)]; box3('hmet', f, -5.2, 5.2, -1.2, 1.2, yk + 2.3, yk + 2.5); [box3('paint', f, a - .5, a + .5, -.6, .5, yk, yk + 1.3, k, 'nsewt') for a, k in ((-3.6, '#3a78a8'), (-2.3, '#3f8f5a'), (-1.0, '#d8a83c'), (.9, '#6d7174'), (2.2, '#8a5a3a'))]
slide(*D(304, 1290), 1.1, '#d9602e', '#5d6265', '#e0a83c'); swing(*D(326, 1312), .5); [bench(x, y, a) for x, y, a in ((262, 1300, 1.2), (286, 1326, .3), (334, 1276, -1.1), (210, 1290, 1.3), (214, 1312, 1.3))]
# 102동 벽의 SWITZEN(10길 쪽), 동 둘레 관목
w = facing(ring(FPR['KCC102'])[0], (260, 1060)); g_ = FPR['KCC102']; 
e_ = [v for v in ring(g_)[0] if v.L > 5 and v.n @ np.array((.5, -.85)) > .8]; e_ and tx_(max(e_, key=lambda v: v.P(v.L / 2, 0, 0)[0]), 'switz2', max(e_, key=lambda v: v.P(v.L / 2, 0, 0)[0]).L / 2, yk + 6.2, .8, .25)
[lamp(*D(x, y)) for x, y in ((540, 1136), (456, 1172), (376, 1186), (300, 1196), (224, 1232), (200, 1300), (350, 1250), (404, 1124), (480, 1076))]
scatter(G_((196, 1244), (246, 1222), (250, 1250), (236, 1310), (200, 1330)), 2, ('round', 'maple'), 12, (.7, .85)); scatter(G_((340, 1118), (400, 1114), (420, 1150), (350, 1168)), 4, ('round', 'pine'), 12, (.7, .9), 2.2); scatter(G_((240, 1326), (300, 1344), (352, 1334), (420, 1310), (560, 1236), (600, 1200), (600, 1230), (460, 1318), (270, 1372), (180, 1412)), 9, ('round', 'pine', 'round'), 13, (.75, .95), 2.4); scatter(G_((208, 1075), (256, 1096), (270, 1120), (232, 1140), (204, 1112)), 3, ('pine', 'round'), 12, (.7, .9), 2.2)
scatter(G_((572, 1160), (612, 1172), (632, 1196), (628, 1232), (586, 1238)), 4, ('round', 'pine'), 13, (.75, 1.0), 2.2)
for k in ('KCC101', 'KCC102', 'KCC103'):
    l = F_(k, 1.9).exterior
    for s in np.arange(0, l.length, 8.5): p = l.interpolate(s + _q.uniform(0, 3)).coords[0]; B_.contains(Point(p)) and not NOT.difference(F_(k, 3)).contains(Point(p)) and bush(*p, _q.uniform(.6, .9))
out('kcc', 'SindangKCC'); print('kcc')
