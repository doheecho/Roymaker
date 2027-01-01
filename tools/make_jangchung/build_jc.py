# 시설 (build.py가 이어서 돌린다)
def bench2(c, a): f = Fr(*c, a); g = YG(*c); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .26, g + .6, g + .95, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .26, g - .1, g + .6, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def post(p, y0, y1, r=.08, col='#5d6a66', n=6): cyl('paint', X(p[0]), Z(p[1]), y0, y1, r, n=n, col=col)
def padpath(i): return [p for p in PT if BLOCKS[i].distance(p['l'].interpolate(.5, normalized=True)) < 1]
B9 = {b_['n']: b_ for b_ in BLD}; PK_, YA = (0, 1) if BLOCKS[0].area > BLOCKS[1].area else (1, 0)
# ═════════ 장충단공원 ═════════
gnd(PK_); [along_path(p) for p in padpath(PK_)]
def prism(m, P, y0, y1, col=None):                      # raw 점들을 따라 선 네모 돌
    for a, b_ in zip(P, P[1:]): f = Fr((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2, -atan2(b_[1] - a[1], b_[0] - a[0])); l = dist(a, b_) / S / 2; box3(m, f, -l, l, -.16, .16, y0, y1, col, 'nsewtb')
# 개울물과 둘레 돌
W9 = [np.array(WATER.interpolate(i / 40, normalized=True).coords[0]) for i in range(41)]; lv = min(float(TF(*p)[0]) for p in W9) / S + .8; flat_('water', WATER.buffer(6.4, cap_style=1).intersection(PARK).difference(PDH['역 앞']['g'].buffer(3)), lv)
for i in range(90):
    p = np.array(WATER.interpolate(_q.random(), normalized=True).coords[0]); a = _q.uniform(0, 6.28); q = p + np.array((cos(a), sin(a))) * 9
    if 6.2 < WATER.distance(Point(q)) < 9.5 and SITE.buffer(-3).contains(Point(q)): r = _q.uniform(.3, .6); cyl('gran1', X(q[0]), Z(q[1]), YG(*q) - .4, YG(*q) + r * .6, r, r * .7, 6)
# 수표교: 돌기둥 두 줄·멍에돌·상판·돌난간
a0, b0 = np.array(D(*BA)), np.array(D(*BB)); u = (b0 - a0) / np.hypot(*(b0 - a0)); v = np.array((-u[1], u[0])); L9 = dist(a0, b0) / S; hw = 3.3
ha, hb = YG(*(a0 - u * 2)), YG(*(b0 + u * 2)); dk = lambda t: ha + (hb - ha) * t + .55 * sin(pi * t) + .03; at9 = lambda t, o: tuple(a0 + u * S * (L9 * t) + v * S * o); N_ = 14
for i in range(N_):
    t, r = i / N_, (i + 1) / N_; A, B, C, D9 = [V3(at9(*q), dk(q[0])) for q in ((t, hw), (r, hw), (r, -hw), (t, -hw))]; uv = ((0, L9 * t / 4.2), (0, L9 * r / 4.2), (1.5, L9 * r / 4.2), (1.5, L9 * t / 4.2)); up = np.cross(np.subtract(B, A), np.subtract(C, A))[1] > 0
    quad('gran1', *((A, B, C, D9) if up else (D9, C, B, A)), uv if up else uv[::-1]); dn = lambda p: (p[0], p[1] - .45, p[2]); quad('gran1', *([dn(q) for q in ((D9, C, B, A) if up else (A, B, C, D9))]), uv)
    for o in (hw, -hw): p, q = at9(t, o), at9(r, o); m9 = tuple((np.array(p) + q) / 2); f = Fr(*m9, -atan2(u[1], u[0])); y = (dk(t) + dk(r)) / 2; box3('gran1', f, -L9 / N_ / 2 - .03, L9 / N_ / 2 + .03, -.15, .15, y - .5, y + .22, None, 'nsewtb'); box3('gran1', f, -L9 / N_ / 2, L9 / N_ / 2, -.11, .11, y + .72, y + .95, None, 'nsewtb')
for i in range(8):
    t = i / 7
    for o in (hw, -hw): p = at9(t, o); f = Fr(*p, -atan2(u[1], u[0])); box3('gran1', f, -.17, .17, -.17, .17, dk(t) - .3, dk(t) + 1.15, None, 'nsewt'); cyl('gran1', X(p[0]), Z(p[1]), dk(t) + 1.15, dk(t) + 1.5, .2, .05, 6)
for t in (.2, .4, .6, .8):
    f = Fr(*at9(t, 0), -atan2(u[1], u[0])); box3('gran1', f, -.35, .35, -hw - .2, hw + .2, dk(t) - 1.0, dk(t) - .45, None, 'nsewtb')
    for o in (-2.5, 0, 2.5): p = at9(t, o); f = Fr(*p, -atan2(u[1], u[0])); box3('gran1', f, -.28, .28, -.28, .28, YG(*p) - .6, dk(t) - 1.0, None, 'nsew')
board(at9(1.1, 5.2), 'supyo', at9(1.1, -3))
# 비석과 잔디 마당
def lawnbed(): P = list(LAWN.exterior.coords); prism('gran1', P, YG(*LAWN.centroid.coords[0]) - .2, YG(*LAWN.centroid.coords[0]) + .14)
lawnbed(); c = D(*K1(1142, 515)); stone(c, 'bi', 'bih', D(*K1(1105, 650))); c = D(*K1(530, 930)); stone(c, 'pari', 'parih', D(*K1(600, 900))); c = D(*K1(385, 1525)); stone(c, 'lee', 'leeh', D(*K1(470, 1500)))
for q, t in (((1255, 470), (1180, 500)), ((1235, 540), (1160, 500)), ((1040, 625), (1100, 660)), ((1120, 705), (1110, 640)), ((960, 1092), (970, 1140)), ((1020, 1085), (1020, 1120)), ((920, 1300), (925, 1340)), ((590, 1450), (560, 1490)), ((530, 1525), (560, 1490))):
    p, r = D(*K1(*q)), D(*K1(*t)); bench2(p, -atan2(r[1] - p[1], r[0] - p[0]) - pi / 2)
pavilion(D(*K1(970, 1120)), 2.7, n=6, ang=.2); gymset(D(*K1(925, 1335)), .3); pergola(D(*K1(1030, 668)), .9, 5)
for q, k, t in (((1362, 772), 'park', (1440, 800)), ((1300, 330), 'map', (1240, 350)), ((412, 1775), 'park', (430, 1850)), ((1225, 1235), 'park', (1290, 1230)), ((560, 1245), 'gate', (600, 1230))): board(D(*K1(*q)), k, D(*K1(*t)), *((2.2, 1.5) if k == 'map' else ()))
for q in ((1335, 330), (1262, 420), (1215, 640), (1330, 700), (1020, 590), (760, 608), (1060, 830), (1060, 1130), (1210, 1150), (790, 1230), (600, 1500), (500, 1680), (590, 740), (560, 1150), (730, 430), (1210, 260)): lamp(*D(*K1(*q)))
# 게이트볼장
y = YG(*GATEB.centroid.coords[0]) + .04; g9 = GATEB.buffer(-1.6 * S, join_style=2); lines(list(g9.exterior.coords)[:-1], .1, y, '#f4f1e6', True); prism('wood', list(GATEB.exterior.coords), y - .2, y + .2); q9 = list(g9.exterior.coords)
for a, b_ in ((.25, .3), (.72, .35), (.5, .75)): p = tuple(np.array(q9[0]) * (1 - a) * (1 - b_) + np.array(q9[1]) * a * (1 - b_) + np.array(q9[2]) * a * b_ + np.array(q9[3]) * (1 - a) * b_); f = Fr(*p, .4); [box3('paint', f, s - .03, s + .03, -.03, .03, y, y + .3, '#e8c62c') for s in (-.15, .15)]; box3('paint', f, -.18, .18, -.03, .03, y + .28, y + .33, '#e8c62c')
E_ = list(GATEB.buffer(4, join_style=2).exterior.coords); fn = [tuple(LineString(E_[1:5]).interpolate(t, normalized=True).coords[0]) for t in np.linspace(.0, .98, 20)]; fn = [p for p in fn if SITE.buffer(-1).contains(Point(p)) and all(q['l'].distance(Point(p)) > 5 for q in PT)]
for a, b_ in zip(fn, fn[1:]): dist(a, b_) < 20 and (fence([a, b_], 'wire', 1.8, None, [YG(*a) * S, YG(*b_) * S]), post(a, YG(*a) - .3, YG(*a) + 1.85, .05, '#4a7a5a'))
# 건물: 기억의공간(회색 낮은 전시관), 한옥, 커피집, 화장실
def cy(n): return YG(*B9[n]['g'].centroid.coords[0])
def low(n): return min(float(v) for v in TF(*np.array(B9[n]['g'].exterior.coords).T)) / S - .5
for n, h in (('mem1', 4.4), ('mem2', 3.8), ('mem3', 3.8)):
    y = cy(n); W_ = mass(B9[n]['g'], 'cpanel', low(n), y + h, 'groofc', .35, '#5a5f63')
    for w in W_: w.L > 5 and (band(w, 'nglassd', .8, w.L - .8, y + .5, y + 2.9, .05) if w.n[0] > .3 or w.n[1] > .3 else band(w, 'w_dark', w.L * .3, w.L * .7, y + 1.4, y + 2.5))
w = max(ring(B9['mem2']['g'])[0], key=lambda w: w.n[0]); y = cy('mem2'); w.pic('sf_grey', w.L / 2 - 1.3, w.L / 2 + 1.3, .09, y, y + 2.5); tx_(w, 'mem', w.L / 2, y + 3.05, .55, .1)
y = cy('han'); g9 = B9['han']['g']; flat_('gran1', g9.buffer(1.6, join_style=2), y + .36); [q.face('gran1', 0, q.L, 0, y - .5, y + .36) for q in ring(g9.buffer(1.6, join_style=2))[0]]
for w in mass(g9, 'paint', y + .3, y + 3.1, 'groofc', 0, '#efe9db'): n = max(2, round(w.L / 2.4)); [w.box('paint', w.L * i / n - .12, w.L * i / n + .12, 0, .1, y + .36, y + 3.1, '#7a4a30', 'frl') for i in range(n + 1)]; w.box('paint', 0, w.L, 0, .09, y + 2.8, y + 3.1, '#7a4a30', 'frltb'); [w.pic('sf_wood', w.L * (i + .5) / n - .8, w.L * (i + .5) / n + .8, .05, y + .4, y + 2.7) for i in range(n)]
hipr('giwa', g9, y + 3.0, 2.7, 1.3)
y = cy('cafe'); g9 = B9['cafe']['g']; W_ = mass(g9, 'rbrick', low('cafe'), y + 3.7, 'groofc', 0)
for w in W_: n = max(2, round(w.L / 4)); [w.pic('sf_wood' if i % 2 else 'sf_blk', w.L * (i + .5) / n - 1.3, w.L * (i + .5) / n + 1.3, .06, y + .05, y + 2.7) for i in range(n)]
hipr('slate', g9, y + 3.6, 3.0, 1.2); w = max(W_, key=lambda w: -w.n[1]); tx_(w, 'cafe', w.L / 2, y + 2.85, .6, .2)
for t in np.linspace(.15, .85, 5):                      # 커피집 앞 파라솔 자리
    p = w.P(w.L * t, 4.2, 0); cyl('paint', p[0], p[2], y, y + 2.5, .04, n=5, col='#dcdcd6'); cyl('paint', p[0], p[2], y + 2.1, y + 2.65, 1.4, .05, 8, '#c9a25a'); cyl('wood', p[0], p[2], y + .68, y + .74, .5, n=8)
y = cy('wc'); W_ = mass(B9['wc']['g'], 'wbrick', low('wc'), y + 3.0, 'blroof', .25, '#3f78b8'); w = max(W_, key=lambda w: w.n[1]); w.pic('sf_wh', w.L * .25, w.L * .75, .06, y, y + 2.3); w.sg('wc', w.L * .3, w.L * .7, .1, y + 2.35, y + 2.95)
# 나무: 시야를 가리지 않게 성기게
NOT = unary_union([NOT, WATER.buffer(12), Polygon(D_(*k1((1380, 200), (1470, 200), (1450, 400), (1370, 420)))), box(-2640, -775, -2560, -715)]); shapely.prepare(NOT); forest(BLOCKS[PK_], 175, 15)
for i in range(70):                                     # 개울 옆 노란 꽃풀
    p = D(*K1(_q.uniform(1396, 1440), _q.uniform(235, 390)))
    if SITE.contains(Point(p)) and WATER.distance(Point(p)) > 7: lblob(X(p[0]), YG(*p) + .25, Z(p[1]), .5, .4, _q.choice(['#d8c23a', '#c9b640', '#7f9a44']))
CEN['park'] = (OX, OZ); out('park', 'JangchungdanPark')
# ═════════ 장충리틀야구장 ═════════
PART[0] = '야구장'; gnd(YA); [along_path(p) for p in padpath(YA)]; HX, HZ = HOME; y = YG(HX + 30, HZ + 30); at = lambda a, b_: (HX + a * S, HZ + b_ * S); WT = '#f6f7f4'
lines([at(0, .6), at(0, 60.4)], .12, y + .03, WT); lines([at(.6, 0), at(60.4, 0)], .12, y + .03, WT)
for s in (-1, 1): f = lambda a, b_: at((a * 1 - b_ * s) * .7071, (a + b_ * s) * .7071); lines([f(-.9, .5), f(.9, .5), f(.9, 1.5), f(-.9, 1.5)], .07, y + .035, WT, True)
def base(a, b_, r=.24): f = Fr(*at(a, b_), 0); box3('paint', f, -r, r, -r, r, y, y + .07, '#fbfbfa', 'nsewt')
[base(*q) for q in ((18.29, 0), (18.29, 18.29), (0, 18.29))]; base(.1, .1, .22); m9 = at(9.9, 9.9); cyl('clay', X(m9[0]), Z(m9[1]), y, y + .2, 2.4, 1.1, 18); f = Fr(*m9, pi / 4); box3('paint', f, -.07, .07, -.3, .3, y + .2, y + .24, '#fbfbfa', 'nsewt')
# 외야 담(초록 쿠션)과 그물, 파울선 쪽 높은 그물
def wallnet(P, hw_, hn, step=2):
    P = [tuple(p) for p in P]
    for a, b_ in zip(P, P[1:]):
        f = Fr((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2, -atan2(b_[1] - a[1], b_[0] - a[0])); l = dist(a, b_) / S / 2 + .05; yy = min(YG(*a), YG(*b_)); box3('paint', f, -l, l, -.13, .13, yy - .4, yy + hw_, '#1f6a58', 'nsewt'); box3('paint', f, -l, l, -.15, .15, yy + hw_ - .12, yy + hw_ + .03, '#e3c84a', 'nsewtb'); fence([a, b_], 'wire', hn - hw_, '#3f7f70', [(yy + hw_) * S] * 2)
    for p in P[::step]: post(p, YG(*p) - .4, YG(*p) + hn + .1, .09, '#3a6a5e')
o9 = 1.2 * S; AR = [(HX + (FR + o9) * cos(a), HZ + (FR + o9) * sin(a)) for a in np.linspace(0, pi / 2, 27)]
NL = [(HX + t * S, HZ - 12.5) for t in np.linspace(14, 61, 13)] + [(AR[0][0], HZ - 12.5), AR[0]]; WL = [(HX - 12.5, HZ + t * S) for t in np.linspace(14, 61, 13)] + [(HX - 12.5, AR[-1][1]), AR[-1]]
wallnet(AR, 2.0, 5.5); wallnet(NL, 1.4, 9); wallnet(WL, 1.4, 9)
# 포수 뒤 그물(모서리)
c9 = [at(-4.5, 12), at(-4.5, 3), at(3, -4.5), at(7.5, -4.5)]; [fence([a, b_], 'wire', 7, '#3f7f70', [y * S] * 2) or [post(p, y - .2, y + 7.1, .1, '#3a6a5e') for p in (a, b_)] for a, b_ in zip(c9[:3], c9[1:])]
# 지붕 덮은 더그아웃·관람석(청록 지붕)
def stand(a, b_, to, d, k):                             # a→b 뒤쪽 선(raw), to = 경기장 안쪽 점
    w = fw(a, b_, to); L = w.L; yb = y - .2; [w.box('conc', 0, L, 0, d - .9 * i - .6, yb, y + .4 * (i + 1), None, 'frlt') for i in range(3)]; w.box('paint', 0, L, -.15, 0, yb, y + 3.5, '#2f7f74', 'frltk')
    for i in range(3): w.box('paint', .3, L - .3, d - .9 * i - 1.25, d - .9 * i - .85, y + .4 * (i + 1) + .28, y + .4 * (i + 1) + .36, '#2f6fb0', 'frltb')
    V = [w.P(s, o, yy) for s, o, yy in ((-.3, d + .5, y + 4.0), (L + .3, d + .5, y + 4.0), (L + .3, -.4, y + 3.4), (-.3, -.4, y + 3.4))]; quad('paint', *V, None, '#3f9a8c'); quad('paint', *[(p[0], p[1] - .12, p[2]) for p in V[::-1]], None, '#2f6a62'); w.box('paint', -.3, L + .3, d + .42, d + .54, y + 3.7, y + 4.05, '#2f7f74', 'frltb'); n = max(2, round(L / 5)); [w.box('paint', L * i / n - .07, L * i / n + .07, d + .2, d + .34, yb, y + 3.9, '#d9dedb', 'frlk') for i in range(n + 1)]; w.sg(k, L / 2 - 1.3, L / 2 + 1.3, d + .58, y + 3.72, y + 4.04)
stand((HX + 23, HZ - 11), (HX + 90, HZ - 11), (HX + 50, HZ + 40), 3.9, 'home'); stand((HX - 11, HZ + 23), (HX - 11, HZ + 58), (HX + 40, HZ + 40), 3.6, 'vis')
# 전광판, 조명탑, 관리동
t9 = radians(38); c = (HX + (FR + 7) * cos(t9), HZ + (FR + 7) * sin(t9)); q = np.array((-sin(t9), cos(t9))) * 6.5 * S; c = np.array(c); w = fw(tuple(c - q), tuple(c + q), HOME); g = YG(*c) if SITE.contains(Point(c)) else y
[w.box('paint', s - .2, s + .2, -.8, -.4, g - 1, y + 9.4, '#4a5654', 'frlk') for s in (2, w.L - 2)]; w.box('paint', 0, w.L, -.4, 0, y + 3.4, y + 9.6, '#16382e', 'frltbk'); w.sg('ygs', .3, w.L - .3, .03, y + 7.5, y + 9.5); w.sg('num', .5, w.L - .5, .03, y + 3.7, y + 7.4)
for a, b_, to in ((26, -7.6, 1), (62, -7.4, 1), (-7.6, 26, 1), (-7.6, 57, 1)):
    p = at(a, b_); post(p, YG(*p) - .5, y + 19, .24, '#b9c0c2', 8); d9 = np.array((HX + 45, HZ + 45)) - p; f = Fr(*p, -atan2(d9[1], d9[0]) - pi / 2); box3('paint', f, -2.2, 2.2, -.2, .1, y + 17.2, y + 20.2, '#6a7478', 'nsewtb'); [box3('paint', f, x_ - .42, x_ + .42, -.3, .24, y + z_, y + z_ + .8, '#f4f4e6', 'nsewtb') for x_ in (-1.6, -.53, .53, 1.6) for z_ in (17.4, 18.3, 19.2)]
b_ = B9['club']; yc = y; W_ = mass(b_['g'], 'cpanel', low('club') - 1, yc + 6.4, 'whroof', .5, '#3f9a8c')
for w in W_: n = max(2, round(w.L / 3.2)); [w.pic('w_grid', w.L * (i + .5) / n - 1, w.L * (i + .5) / n + 1, .06, yc + h, yc + h + 1.5) for i in range(n) for h in (1.0, 4.1)]
w = max(W_, key=lambda w: -w.n[1] * 2 + w.n[0]); tx_(w, 'yg', w.L / 2, yc + 2.75, 1.15, .14); w = max(W_, key=lambda w: w.n[0] * 2 - w.n[1]); w.pic('sf_grey', w.L * .3, w.L * .7, .09, yc, yc + 2.4)
p = D(1422, 1068); board(p, 'yg', D(1420, 1058), 4, .7); NOT = unary_union([NOT, FIELD.buffer(7), b_['g'].buffer(6)]); shapely.prepare(NOT); forest(BLOCKS[YA], 26, 14)
CEN['yagu'] = (HX + 40, HZ + 40); out('yagu', 'JangchungLittleBallpark', CEN['yagu'])
