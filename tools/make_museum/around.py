# 본관 둘레: 안내동·거울못식당·보신각종·청자정·석조물·한글박물관·보존과학센터·빛기둥·숲
def winrow(sd, y0, y1, w, gap, mat='rglass', s0=2., s1=None, fr='#bdb8ad'):      # 창 한 줄
    s1 = s1 or sd.L - 2; n = max(1, int((s1 - s0 + gap) / (w + gap))); g = (s1 - s0 - n * w) / max(1, n - 1) if n > 1 else 0
    for i in range(n): q = s0 + i * (w + g); sd.box('paint', q - .1, q + w + .1, 0, .1, y0 - .1, y1 + .1, fr); sd.face(mat, q, q + w, .12, y0, y1)
def sides(poly, y0, T):                                 # 윤곽 → 벽면들(바깥을 본다)
    c = list(shapely.geometry.polygon.orient(Polygon(poly.exterior)).exterior.coords); ce = poly.representative_point(); o = []
    for a, b in zip(c, c[1:]):
        if np.hypot(b[0] - a[0], b[1] - a[1]) < 1: continue
        s = Side(a, b, y0, T); s = s if not poly.contains(Point(s.xz(s.L / 2, .2))) else Side(b, a, y0, T); o.append(s)
    return o
# ══ 안내동(편의점·카페·기념품) ══ 흰 테두리 지붕, 남쪽은 통유리
IY = LP; prism(E_, INFO.buffer(-.9), IY - 1, IY + 4.4 * S, 'fglass', 'roofc', cap=False); prism(E_, INFO, IY + 4.3 * S, IY + 5.3 * S, 'paint', 'zinc', col='#e9e8e2'); flat('paint', INFO, C(IY + 4.3 * S), 0, '#d8d6cf', False, E_)
ii = [np.array(R(*p)) for p in c9((570, 705), (855, 696))]; si = Side(ii[0], ii[1], IY, E_); [si.box('paint', q - .18, q + .18, -.35, 0, -.3, 4.4, '#e3e2dc') for q in np.linspace(0, si.L, 13)]; si.face('doors', 6, 12, -1.2, 0, 2.8); si.face('doors', 26, 32, -1.2, 0, 2.8); si.sign('s_cu', 9, .04, 4.45, .62); si.sign('s_ediya', 29, .04, 4.45, .6)
i2 = Side(R(*c9((471, 629))[0]), R(*c9((523, 699))[0]), IY, E_); pg_ = [np.array(R(*p)) for p in c9((572, 684), (840, 676))]; [E_.quad('skyg', V(*(pg_[0] + (pg_[1] - pg_[0]) * (i + .95) / 16 + (1, 8)), IY + 5.35 * S), V(*(pg_[0] + (pg_[1] - pg_[0]) * i / 16 + (1, 8)), IY + 5.35 * S), V(*(pg_[0] + (pg_[1] - pg_[0]) * i / 16), IY + 5.75 * S), V(*(pg_[0] + (pg_[1] - pg_[0]) * (i + .95) / 16), IY + 5.75 * S), uv=((1, 1), (0, 1), (0, 0), (1, 0))) for i in range(16)]
c = R(*c9((652, 651))[0]); lathe(E_, 'paint', c, [(2.7, IY + 5.3 * S), (2.7, IY + 5.9 * S), (2.4, IY + 5.95 * S)], 20, '#dfe2e0'); flat('skyg', Point(c).buffer(2.4 * S, 8), C(IY + 5.9 * S), 0, None, True, E_)
def parasol(q, col, T=E_):                               # 그늘막과 탁자
    y = gh(*q) / S; c = (X(q[0]), Z(q[1])); T.bar('paint', (c[0], y, c[1]), (c[0], y + 2.9, c[1]), .035, '#8a8f94', 5); Rr = [np.array((c[0] + 1.5 * cos(t), y + 2.35, c[1] + 1.5 * sin(t))) for t in np.linspace(0, 2 * pi, 9)]; [T.tri('paint', [(c[0], y + 2.95, c[1]), Rr[i + 1], Rr[i]], col=col) for i in range(8)]; [T.tri('paint', [(c[0], y + 2.8, c[1]), Rr[i], Rr[i + 1]], col='#4a4d50') for i in range(8)]
    T.bar('paint', (c[0], y + .7, c[1]), (c[0], y + .74, c[1]), .5, '#c9c2b4', 10); flat('paint', Point(q).buffer(.5 * S, 3), C((y + .745) * S), 0, '#d8d2c6', True, T)
for i in range(4): [parasol(np.array(R(*c9((684 + i * 15, 572 + j * 15))[0])), '#5f5496') for j in range(3)]
# ══ 거울못식당 ══ V자 흰 건물, 못 쪽은 통유리, 위는 마루
prism(E_, REST.buffer(-.7), RL - 1, RL + 4.3 * S, 'fglass', cap=False); prism(E_, REST, RL + 4.2 * S, RL + 5.3 * S, 'paint', 'deckw', col='#eceae3'); flat('paint', REST, C(RL + 4.2 * S), 0, '#d9d7cf', False, E_); RR_ = PG(c4((222, 228), (430, 196), (455, 240), (320, 306))); rail(list(RR_.exterior.coords), 1.1, C(RL + 5.3 * S), '#6c6460', T=E_)
pv = PG(c4((292, 232), (414, 206), (428, 250), (318, 300), (262, 246))); prism(E_, pv, RL + 7.9 * S, RL + 8.2 * S, 'paint', 'paint', col='#f2f1ec'); flat('paint', pv, C(RL + 7.9 * S), 0, '#dcdad2', False, E_); [E_.bar('paint', V(*p, RL + 5.3 * S), V(*p, RL + 7.9 * S), .08, '#d8d6cf', 5) for p in list(pv.buffer(-1).exterior.coords)[:-1]]
for a, b in ((c4((136, 218))[0], c4((262, 370))[0]), (c4((262, 370))[0], c4((460, 276))[0])):
    sd = Side(R(*a), R(*b), RL, E_); [sd.box('paint', q - .16, q + .16, -.3, 0, -.4, 4.3, '#e6e4dd') for q in np.linspace(.2, sd.L - .2, max(2, int(sd.L / 3.4)))]; n = int(sd.L / 2.2)
    for i in range(n): q0, q1 = sd.L * i / n + .06, sd.L * (i + 1) / n - .06; sd.quad('skyg', (q0, -3.6, 5.95), (q0, -.5, 5.4), (q1, -.5, 5.4), (q1, -3.6, 5.95), uv=((0, 0), (0, 1), (1, 1), (1, 0)))
    if b[1] > a[1]: sd.sign('s_rest', sd.L * .5, .04, 4.42, .6)
for q in c4((110, 262), (150, 300), (190, 340)): parasol(np.array(R(*q)), '#ece8dc')
rail([R(*p) for p in c3((1085, 262), (1180, 362), (1236, 400))], 1.05, C(RL), glass=True, T=E_)
# ══ 청자정 ══ 거울못 위 여덟모 정자, 청자 기와
PY = WL + 2.1 * S; c = PAV; O8 = [pi / 8 + 2 * pi * i / 8 for i in range(8)]
for t in O8: p = (c[0] + 2.7 * S * cos(t), c[1] + 2.7 * S * sin(t)); E_.bar('gran', V(*p, WL - 2.2), V(*p, PY - .4), .3, '#d6d2c6', 8); E_.bar('paint', V(*p, PY), V(*p, PY + 3.0 * S), .15, '#8e2f26', 8)
ring8 = lambda r, rot=pi / 8: Polygon([(c[0] + r * S * cos(rot + 2 * pi * i / 8), c[1] + r * S * sin(rot + 2 * pi * i / 8)) for i in range(8)])
prism(E_, ring8(3.35), PY - .32 * S, PY, 'paint', 'wood', col='#7d2b22'); flat('paint', ring8(3.35), C(PY - .32 * S), 0, '#5c231c', False, E_); pr = list(ring8(3.25).exterior.coords)
BRD = np.array(R(1173, 1037)) - np.array(c); BRD /= np.hypot(*BRD); _gate = int(np.argmax([((np.array(a) + b) / 2 - c) @ BRD for a, b in zip(pr, pr[1:])]))      # 다리 쪽 난간은 비운다
for i, (a, b) in enumerate(zip(pr, pr[1:])):
    if i == _gate: continue
    for h in (.28, .95): E_.bar('paint', V(*a, PY + h * S), V(*b, PY + h * S), .05, '#9a352a', 4)
    for t in np.linspace(0, 1, 7)[:-1]: q = np.array(a) + (np.array(b) - a) * t; E_.bar('paint', V(*q, PY), V(*q, PY + .98 * S), .04, '#8e2f26', 4)
pb = list(ring8(2.8).exterior.coords); [E_.quad('dan', *(lambda a, b: (V(*b, PY + 2.45 * S), V(*a, PY + 2.45 * S), V(*a, PY + 3.15 * S), V(*b, PY + 3.15 * S)))(a, b), uv=((0, 1), (1, 1), (1, 0), (0, 0))) for a, b in zip(pb, pb[1:])]
kroof(E_, c, 8, 5.1, PY + 3.35 * S, PY + 6.0 * S, pi / 8, 'chung', .3, .42, 1.55, 2.8, '#7fae98'); lathe(E_, 'paint', c, [(.42, PY + 5.85 * S), (.5, PY + 6.1 * S), (.28, PY + 6.35 * S), (.4, PY + 6.6 * S), (.2, PY + 6.95 * S), (.02, PY + 7.3 * S)], 12, '#cbb887')
g_ = (np.array(pr[_gate]) + np.array(pr[_gate + 1])) / 2; _o = (g_ - c) / np.hypot(*(g_ - c)); b0_, b1_ = g_ - _o * .3, g_ + _o * 15.; yb_ = gh(*b1_); m_ = (b0_ + b1_) / 2; E_.box('wood', (X(m_[0]), Z(m_[1])), b1_ - b0_, np.hypot(*(b1_ - b0_)) / 2 / S, 1.3, PY / S - .3, PY / S, y1b=yb_ / S + .04)      # 반도에서 오르는 나무다리
for e in (-1, 1): q = np.array((-_o[1], _o[0])) * e * 1.27 * S; rail([tuple(b0_ + q), tuple(b1_ + q)], .85, lambda x, z: PY + (yb_ - PY) * np.clip(((A1(x) - b0_[0]) * _o[0] + (A1(z) - b0_[1]) * _o[1]) / np.hypot(*(b1_ - b0_)), 0, 1), '#8e2f26', 2.6, E_)
# ══ 옛 보신각 동종 ══ 네모 종각, 검은 기와
BY_ = -36.8; c = BELL; u = np.array((1., .03)); hb = 4.6
sq(E_, c, u, 5.9, BY_ / S - .3, BY_ / S + .35); sq(E_, c, u, 5.4, BY_ / S + .35, BY_ / S + .62); by = BY_ / S + .62
for i in range(4):
    for j in range(4):
        if i in (0, 3) or j in (0, 3): p = np.array(c) + np.array(((i - 1.5) * hb * 2 / 3, (j - 1.5) * hb * 2 / 3)) * S; E_.box('gran', (X(p[0]), Z(p[1])), u, .32, .32, by, by + .22); E_.bar('paint', V(*p, (by + .2) * S), V(*p, (by + 3.9) * S), .21, '#9a3a2c', 10)
cs4 = [np.array(c) + np.array(q) * hb * S for q in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
for a, b in zip(cs4, cs4[1:] + cs4[:1]):
    sd = Side(a, b, by * S, E_); L = sd.L; sd.box('paint', 0, L, -.12, .12, 3.15, 3.5, '#2f7a60', True); [sd.face('dan', L * k / 3, L * (k + 1) / 3, .13, 3.5, 4.25) for k in range(3)]; [sd.box('paint', L * k / 9 - .18, L * k / 9 + .18, -.3, .55, 3.9, 4.5, '#27705a') for k in range(10)]
    for h in (.35, .8): sd.box('paint', 0, L, -.04, .04, h, h + .07, '#8e2f26', True)
    for q in np.arange(.3, L, .42): sd.box('paint', q - .03, q + .03, -.03, .03, 0, 1.05, '#8e2f26')
kroof(E_, c, 4, 9.75, (by + 4.6) * S, (by + 8.6) * S, pi / 4, 'giwa', .36, .85, 1.7, 6.6, '#4a4e54'); lathe(E_, 'paint', c, [(.6, (by + 8.4) * S), (.7, (by + 8.9) * S), (.35, (by + 9.2) * S), (.5, (by + 9.6) * S), (.02, (by + 10.3) * S)], 12, '#5a5f66'); flat('dan', Polygon([tuple(p) for p in cs4]), C((by + 4.3) * S), 0, '#bcd6c8', False, E_)
lathe(E_, 'paint', c, [(1.14, (by + .35) * S), (1.18, (by + .5) * S), (1.12, (by + 1.2) * S), (1.1, (by + 1.25) * S), (1.13, (by + 1.3) * S), (1.1, (by + 1.36) * S), (1.06, (by + 2.1) * S), (.95, (by + 2.85) * S), (.72, (by + 3.3) * S), (.3, (by + 3.52) * S), (.02, (by + 3.55) * S)], 28, '#4b5346'); E_.box('paint', (X(c[0]), Z(c[1])), u, 1.5, .25, by, by + .36, col='#8e2f26'); E_.box('paint', (X(c[0]), Z(c[1])), (0, 1), 1.5, .25, by, by + .34, col='#8e2f26'); E_.bar('paint', V(*c, (by + 3.5) * S), V(*c, (by + 4.3) * S), .2, '#3f463c', 8)
bw_ = [R(*p) for p in c4((1356, 312), (1474, 318))]; wall(bw_, .75, .5, C(BY_), 'rock', 4, E_); wall(bw_, .95, .8, C(BY_), 'giwa', 4, E_, -.72)
# ══ 석조물 ══ 석탑·승탑·비석·석등. 이름은 카카오맵·OSM 표기, 크기는 눈대중
ST_ = ('#cfc8b8', '#c6bda9', '#d6d0c2', '#bfb7a6')
def pagoda(q, n, w, h, ci=0, u=(1, .06), ybase=None):     # 석탑: 두 단 받침 + 몸돌·지붕돌 n층
    q = np.array(R(*q)); y = (gh(*q) if ybase is None else ybase) / S; col = ST_[ci]; sq(E_, q, u, w * 1.25, y - .3, y + .18, col=col); sq(E_, q, u, w, y + .18, y + .5, col=col); sq(E_, q, u, w * .86, y + .5, y + .5 + h * .07, col=col); sq(E_, q, u, w * 1.0, y + .5 + h * .07, y + .62 + h * .07, col=col); t = y + .62 + h * .07; sq(E_, q, u, w * .68, t, t + h * .13, col=col); t += h * .13; sq(E_, q, u, w * .84, t, t + .14, col=col); t += .14
    rest = y + h - t - h * .1; k = [.86 ** i for i in range(n)]; k[0] *= 1.7; K_ = rest / (sum(k) + n * .42); r = w * .5
    for i in range(n): sq(E_, q, u, r, t, t + k[i] * K_, r * .95, col=col); t += k[i] * K_; e = .42 * K_; [sq(E_, q, u, r * (1.12 + .1 * s), t + e * .1 * s, t + e * .1 * (s + 1), col=col) for s in range(3)]; sq(E_, q, u, r * 1.62, t + e * .3, t + e * .48, col=col); sq(E_, q, u, r * 1.58, t + e * .48, t + e, r * .86, col=col); t += e; r *= .86
    sq(E_, q, u, r * .55, t, t + h * .035, col=col); lathe(E_, 'paint', q, [(r * .5, (t + h * .035) * S), (r * .55, (t + h * .055) * S), (r * .2, (t + h * .07) * S), (.02, (t + h * .1) * S)], 8, col)
def octst(q, h, w, ci=0, ybase=None):                     # 팔각 승탑
    q = np.array(R(*q)); y = (gh(*q) if ybase is None else ybase) / S; pf = [(1.3, -.05), (1.3, .08), (1.05, .09), (1.05, .17), (.78, .19), (.7, .27), (.78, .33), (1.02, .38), (1.02, .42), (.62, .43), (.58, .66), (1.2, .68), (1.22, .73), (.7, .82), (.3, .86), (.36, .9), (.2, .94), (.02, 1.)]; lathe(E_, 'gran', q, [(a * w, (y + b * h) * S) for a, b in pf], 8, ST_[ci])
def stele(q, h, w, u=(0, 1), ybase=None):                 # 비석: 거북 받침·몸돌·용머리
    q = np.array(R(*q)); y = (gh(*q) if ybase is None else ybase) / S; c_ = (X(q[0]), Z(q[1])); E_.box('gran', c_, u, .9, w * .75, y - .1, y + .2, col='#b9b2a2'); E_.ico((c_[0], y + .45, c_[1]), .85, '#a79f8d', 3, .5, 'rockc'); E_.box('paint', c_, u, .16, w / 2, y + .6, y + h * .84, col='#57564f'); E_.box('gran', c_, u, .3, w * .58, y + h * .84, y + h, col='#b9b2a2')
def lantern(q, h=2.6):                                   # 석등
    q = np.array(R(*q)); y = gh(*q) / S; lathe(E_, 'gran', q, [(a, (y + b * h) * S) for a, b in ((.62, 0), (.62, .06), (.5, .1), (.2, .14), (.16, .45), (.5, .5), (.5, .54), (.32, .55), (.32, .74), (.72, .77), (.3, .9), (.12, .94), (.02, 1.))], 8, ST_[0])
NAMGYE, GALH1, GALH2 = (1545, 1071), (1489, 1120), (1482, 1136)
pagoda(NAMGYE, 7, 1.9, 8.8, 1); pagoda(GALH1, 3, 1.35, 4.3); pagoda(GALH2, 3, 1.35, 4.1, 2); pagoda((1547, 1151), 5, 1.2, 5.0, 3); pagoda((1592, 1183), 5, 1.15, 4.6, 1); pagoda((1673, 1121), 3, .95, 3.7); pagoda((1686, 1131), 3, .95, 3.6, 2); pagoda((1681, 1186), 5, 1.2, 4.9, 3); lantern((1588, 1121)); lantern((1560, 1100), 2.3); lantern((1612, 1140), 2.2)
PS = P0 + .22; octst((1476, 666), 3.2, .95, 0, PS); octst((1593, 677), 2.9, .9, 2, PS); octst((1686, 678), 3.0, .9, 1, PS); octst((1447, 668), 2.4, .75, 3, PS); stele((1467, 672.5), 3.6, 1.3, (0, 1), PS); stele((1510, 675), 3.3, 1.2, (0, 1), PS); stele((1563, 670), 3.8, 1.35, (0, 1), PS); pagoda((1660, 677), 3, .9, 3.3, 0, (1, .06), PS); stele((1704, 683), 3.0, 1.1, (0, 1), PS); pagoda((1722, 690), 5, .85, 3.8, 1, (1, .06), PS); pagoda((1876, 694), 3, .9, 3.4, 2, (1, .06), PS); pagoda((1615, 682), 3, .8, 2.9, 3, (1, .06), PS)
for a, b in (((1514, 676.5), (1524, 677)), ((1526, 677.3), (1556, 679)), ((1400, 678.5), (1516, 686)), ((1650, 696.5), (1696, 699.5))): a, b = np.array(R(*a)), np.array(R(*b)); c = (a + b) / 2; M.box('paint', (X(c[0]), Z(c[1])), b - a, np.hypot(*(b - a)) / 2 / S, .28, P0 / S - .1, P0 / S + .45, col='#3b3c3d')      # 검은 돌 걸상·안내판
# ══ 빛기둥(네모 쇠기둥 등) ══ 광장의 높은 것 16m, 오름 광장은 낮은 것
def ltower(px, h, w=.62, T=E_):
    q = np.array(R(*px)); y = gh(*q) / S; c_ = (X(q[0]), Z(q[1])); T.box('gran', c_, (1, .06), w * 1.5, w * 1.5, y - .2, y + .4); T.box('paint', c_, (1, .06), w, w, y + .4, y + h * .8, col='#aeb2b3'); [T.box('paint', (c_[0] + a * w * .98, c_[1] + b * w * .98), (1, .06), .07, .07, y + .4, y + h, col='#c6cacb') for a in (-1, 1) for b in (-1, 1)]; T.box('paint', c_, (1, .06), w * .84, w * .84, y + h * .8, y + h * .97, col='#eef1ec'); T.box('paint', c_, (1, .06), w * 1.02, w * 1.02, y + h * .97, y + h, col='#b9bdbe')
for p in ((1268, 706), (1452, 708), (1640, 712), (1820, 708)): ltower(p, 16)
for p in c3((668, 118), (560, 196), (452, 300), (396, 372)): ltower(p, 10.5, .5)
for p in c5((1288, 268), (1492, 345), (1208, 240), (1560, 372)): ltower(p, 11, .5)
for p in ((1094, 165), (1106, 330), (1180, 380)): ltower(p, 9, .45) if False else None
# ══ 콘크리트 기둥 줄(열주) ══
COLP = [(908, 912), (926, 938), (938, 972), (948, 1003), (964, 1034), (986, 1062)] + c6((52, 20), (110, 46), (190, 74), (250, 100), (318, 122), (388, 146), (440, 168))
for p in COLP:
    q = np.array(R(*p)); y = gh(*q) / S
    if POND.distance(Point(q)) < 4 or not LPL.buffer(1).contains(Point(q)): continue
    E_.box('conc', (X(q[0]), Z(q[1])), (1, .38), .68, .62, y - .2, y + 8.2, col='#c4c2bb'); [E_.box('paint', (X(q[0]), Z(q[1])), (1, .38), .69, .63, y + h, y + h + .03, col='#8f8d86') for h in (1.6, 3.25, 4.9, 6.55)]
for p in c7((1437, 205), (1438, 240), (1438, 276), (1438, 311), (1439, 346), (1439, 383)): q = np.array(R(*p)); y = gh(*q) / S; E_.box('conc', (X(q[0]), Z(q[1])), (1, .03), .7, .7, y - .2, y + 1.0, col='#dedbd2')      # 북쪽 마당 네모 돌
# ══ 유리 지붕 둘(지하 나들길 나오는 곳) ══
for g in (GLS, GLS2):
    y = LP + 3.6 * S; prism(E_, g, y, y + .22 * S, 'paint', 'skyg', col='#dfe5e5'); flat('paint', g, C(y), 0, '#cfd8d8', False, E_); [E_.bar('paint', V(*p, LP - .2), V(*p, y), .1, '#b9c0c0', 6) for p in list(g.buffer(-1.2, join_style=2).exterior.coords)[:-1]]
g = GLS.buffer(-2.2, join_style=2); prism(E_, g, LP - .2, LP + 2.7 * S, 'glassr', cap=False); flat('paint', g.buffer(-.6), C(LP + .03), 0, '#2b2e30', True, E_)
# ══ 표지석(남문 앞) ══
c = np.array(R(*c5((1078, 752))[0])); u = np.array((1., .385)); u /= np.hypot(*u); a, b = c - u * 2.6 * S, c + u * 2.6 * S; y = gh(*c); sd = Side(a, b, y, E_); sd.box('gran', -.5, sd.L + .5, -.75, .3, -.5, .25, '#b7b1a2', True); sd.box('gran', 0, sd.L, -.55, 0, .25, 1.85, '#d6d0c0', True); sd.sign('s_stone', sd.L / 2 + .55, .02, 1.02, .46, 2, .03); sd.sign('s_stone_en', sd.L / 2 + .55, .02, .72, .17, 2, .02); G.quad('s_logo', sd.p(.45, .03, .72), sd.p(1.35, .03, .72), sd.p(1.35, .03, 1.42), sd.p(.45, .03, 1.42), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
for i in range(26): q = sd.xz(rnd.uniform(-.8, sd.L + .8), rnd.uniform(.5, 1.7)); E_.ico(V(*q, gh(*q) + .15), rnd.uniform(.22, .42), ('#9a8f7c', '#8a806e', '#a99d88')[i % 3], i, .8, 'rockc')
# 큰 벽 현수막 자리(비어 있음)·한글박물관 로고 자리
sw = Side(fx(1046), fx(1130), P0, B); sw.quad('s_banner', (1, .16, 5), (sw.L - 1, .16, 5), (sw.L - 1, .16, 28.5), (1, .16, 28.5), uv=((0, 1), (1, 1), (1, 0), (0, 0)), T=G)
# ══ 국립한글박물관 ══ 아래는 유리·루버, 위는 기둥에 얹힌 돌 상자. 북서 모서리가 가장 높고 뾰족하다
hc = [np.array(R(*p)) for p in c6((985, 460), (1335, 598), (1255, 890), (940, 768))]; hm = sum(hc) / 4; hy = HL / S; ins_ = lambda d: [p + (hm - p) * d / np.hypot(*(hm - p)) * S for p in hc]
FL1 = 2.6; G1 = ins_(8.5); flat('gslab', HAN.buffer(-.3, join_style=2), C((hy + FL1) * S), 0, None, True, H_); prism(H_, HAN.buffer(-.3, join_style=2), HL - 1, (hy + FL1) * S, 'hanst', cap=False)
gp = Polygon([tuple(p) for p in G1]); prism(H_, gp, (hy + FL1) * S, (hy + 6.6) * S, 'rglass', cap=False); mp = Polygon([tuple(p) for p in ins_(4.5)]); prism(H_, mp, (hy + 6.4) * S, (hy + 10.4) * S, 'louv', cap=False); flat('paint', mp, C((hy + 6.4) * S), 0, '#c9c7c0', False, H_)
LOW, TOP = [12.6, 9.0, 7.8, 8.2], [23.5, 18.0, 16.8, 17.6]; out_ = [hc[0] + (hc[0] - hm) / np.hypot(*(hc[0] - hm)) * 3.2 * S, hc[1], hc[2], hc[3]]; vb = [V(*p, (hy + h) * S) for p, h in zip(hc, LOW)]; vt = [V(*p, (hy + h) * S) for p, h in zip(out_, TOP)]; vi = [V(*p, (hy + 10.2) * S if i else (hy + 10.9) * S) for i, p in enumerate(ins_(4.5))]
for i in range(4):
    j = (i + 1) % 4; L = np.hypot(*(hc[j] - hc[i])) / S; k = 4.8; H_.quad('hanst', vb[j], vb[i], vt[i], vt[j], uv=((0, -LOW[j] / k), (L / k, -LOW[i] / k), (L / k, -TOP[i] / k), (0, -TOP[j] / k))); H_.quad('hanst', vi[j], vi[i], vb[i], vb[j], uv=((0, 0), (L / k, 0), (L / k, 1), (0, 1)), col='#c9c6bd')
    a, b = [np.array(v) for v in (vt[i], vt[j])]; H_.bar('paint', a, b, .22, '#d5d2c8', 4)
rf = [np.array(v) - (0, 1.0, 0) for v in vt]; H_.tri('paint', [rf[2], rf[1], rf[0], rf[0], rf[3], rf[2]], col='#d6d4cc'); ct = PG(c6((1060, 570), (1100, 585), (1230, 632), (1225, 668), (1090, 620), (1055, 606))); prism(H_, PG(c6((1040, 560), (1300, 655), (1210, 810), (1010, 740))), (hy + 15.0) * S, (hy + 18.6) * S, 'hanst', 'paint', tcol='#8d8f8e'); prism(H_, ct, (hy + 18.5) * S, (hy + 18.7) * S, 'paint', 'rglass', col='#8b8b87')
wf = Side(hc[3], hc[0], HL, H_); wf = wf if (wf.xz(0, 1) - hc[3]) @ (hc[3] - hm) > 0 else Side(hc[0], hc[3], HL, H_); NWs = 0 if np.hypot(*(wf.a - hc[0])) < 1 else 1      # 서쪽 면
def onw(s, f, dd=.06):                                   # 기운 벽면 위의 점: s 0(북서)~1(남서), f 0(밑)~1(위)
    p0, p1 = np.array(vb[0]) * (1 - f) + np.array(vt[0]) * f, np.array(vb[3]) * (1 - f) + np.array(vt[3]) * f; return p0 * (1 - s) + p1 * s + np.array((wf.o[0], 0, wf.o[1])) * dd
for s0, s1, f0, f1 in ((.34, .96, .18, .4), (.62, .96, .62, .74)):      # 비스듬한 띠창
    n = 14
    for i in range(n): a, b = s0 + (s1 - s0) * i / n + .004, s0 + (s1 - s0) * (i + 1) / n - .004; H_.quad('rglass', onw(a, f0), onw(b, f0), onw(b, f1), onw(a, f1), uv=((0, .5), (.25, .5), (.25, 0), (0, 0)))
n_ = np.array((wf.o[0], 0, wf.o[1])); hq = lambda k, s0, s1, f0, f1, d=.1: G.quad(k, onw(s0, f0, d), onw(s1, f0, d), onw(s1, f1, d), onw(s0, f1, d), uv=((0, 1), (1, 1), (1, 0), (0, 0))); Lw = np.hypot(*(hc[3] - hc[0])) / S
h_ = 1.25; w_ = h_ * SA['s_han'] / Lw; f_ = .74; df = h_ / 10.; hq('s_han', .1, .1 + w_, f_, f_ + df); hq('s_han_en', .1, .1 + .42 * SA['s_han_en'] / Lw, f_ - .055, f_ - .055 + .042); hq('s_hlogo', .045, .045 + 1.9 / Lw, f_ - .05, f_ + df)
for s, k in ((.06, 1), (.34, .9), (.7, .8)):             # 기운 둥근 기둥
    b_ = hc[0] + (hc[3] - hc[0]) * s + (hm - hc[0]) / np.hypot(*(hm - hc[0])) * 5 * S; t_ = hc[0] + (hc[3] - hc[0]) * (s + .1) + (hm - hc[0]) / np.hypot(*(hm - hc[0])) * 2.0 * S; H_.bar('paint', V(*b_, (hy + FL1 - .2) * S), V(*t_, (hy + 10.9 - 2.6 * s) * S), .62, '#eceae4', 14)
b_ = hc[0] + (hc[1] - hc[0]) * .3 + (hm - hc[0]) / np.hypot(*(hm - hc[0])) * 4 * S; H_.bar('paint', V(*b_, (hy + FL1 - .2) * S), V(*(b_ + (hc[1] - hc[0]) * .06), (hy + 10.4) * S), .62, '#eceae4', 14)
nst = 16; sA = 3. if NWs == 0 else wf.L - 21.; [wf.box('gran', sA, sA + 18, -.4, .36 * (nst - i), -.2, FL1 * (i + 1) / nst) for i in range(nst)]; [H_.bar('steel', wf.p(q, .1, FL1 + .95), wf.p(q, .36 * nst, 1.0), .04, n=6) for q in (sA + 6, sA + 12)]      # 큰 계단
gl = [wf.xz(q, -.5) for q in ((sA + 18.2, wf.L - .5) if NWs == 0 else (.5, sA - .2))]; rail([tuple(p) for p in gl], 1.1, C((hy + FL1) * S), glass=True, T=H_)
gs = [Side(a, b, (hy + FL1) * S, H_) for a, b in ((G1[0], G1[3]),)]; gs = [s if (s.o @ (s.a - hm)) > 0 else Side(s.b, s.a, s.y0, H_) for s in gs]; gs[0].face('doors', gs[0].L * .3, gs[0].L * .7, .08, 0, 3.0); gs[0].box('paint', gs[0].L * .28, gs[0].L * .72, 0, 1.4, 3.1, 3.4, '#b9bab6')
n2 = Side(hc[0], hc[1], HL, H_); n2 = n2 if n2.o @ (hc[0] - hm) > 0 else Side(hc[1], hc[0], HL, H_); qn = (lambda q: q) if np.hypot(*(n2.a - hc[0])) < 1 else (lambda q: n2.L - q); a, b = sorted((qn(6), qn(22))); [n2.box('paint', a + (b - a) * i / 8 - .05, a + (b - a) * i / 8 + .05, 0, 4.2, -.2, 5.2, '#8c9a9a') for i in range(9)]; n2.face('glassr', a, b, 4.2, 0, 5.2); n2.box('skyg', a - .2, b + .2, 0, 4.4, 5.2, 5.4)      # 북쪽 유리 계단실
prism(H_, HANX, HL - 1, HL + 4.6 * S, 'hanst', 'zinc', tcol='#c9ced0'); parapet(H_, HANX, HL + 4.6 * S, .35, .4, 'hanst'); xs = max(sides(HANX, HL, H_), key=lambda s: s.L if s.o[1] > 0 else 0); winrow(xs, .6, 3.4, 4.2, 1.2, 'tglass')
# ══ 보존과학센터·북쪽 작은 건물 ══ (사진을 못 구해 겉모습은 어림)
CY = -36.4; prism(B, CONS, CY - 2, CY + 14.6 * S, 'cons', 'paint', tcol='#dedcd5'); parapet(B, CONS, CY + 14.6 * S, 1.0, .5, 'paint', '#e6e4de'); b_ = PG(c8((1185, 378), (1388, 393), (1385, 416), (1182, 400))); prism(B, b_, CY + 14.6 * S, CY + 15.9 * S, 'paint', 'rglass', col='#d7d5cf')
for q4, h in ((c8((1138, 360), (1190, 364), (1188, 396), (1136, 392)), 3.2), (c8((1075, 392), (1122, 396), (1119, 428), (1072, 424)), 2.6)): prism(B, PG(q4), CY + 14.6 * S, CY + (14.6 + h) * S, 'paint', 'roofc', col='#dcdad4', tcol='#e2e0da')
prism(B, TOIL, -38, -36.5 + 4.2 * S, 'wallst', 'roofc'); parapet(B, TOIL, -36.5 + 4.2 * S, .5, .35); ts = max(sides(TOIL, -36.5, B), key=lambda s: s.L if s.o[1] > 0 else 0); winrow(ts, 1.9, 2.9, 2.4, 1.6)
for q4, h, c_ in ((c8((722, 314), (850, 320), (848, 364), (720, 352)), 3.2, '#3f7fc0'), (c8((726, 366), (796, 370), (794, 404), (724, 398)), 2.6, '#c9ced0')): prism(M, PG(q4), NR - .5, NR + h * S, 'paint', 'paint', col='#d5d8d8', tcol=c_)      # 마당의 가설 창고
# ══ 북쪽 정원 그늘 시렁·담 ══
for q4 in (c8((56, 165), (78, 166), (72, 320), (50, 318)), c8((322, 243), (347, 244), (345, 281), (320, 280))):
    p4 = [np.array(R(*p)) for p in q4]; L = np.hypot(*(p4[3] - p4[0])); n = max(2, int(L / 5)); y = NG + 2.9 * S
    for i in range(n + 1): a, b = p4[0] + (p4[3] - p4[0]) * i / n, p4[1] + (p4[2] - p4[1]) * i / n; E_.bar('paint', V(*a, y), V(*b, y), .07, '#5f8d86', 4); [E_.bar('paint', V(*p, NG), V(*p, y), .09, '#5f8d86', 5) for p in (a, b) if i % 2 == 0]
    flat('glassc', Polygon([tuple(p) for p in p4]), C(y + .2), 0, None, True, E_)
tw = [R(*p) for p in c8((20, 410), (150, 405))]; 
# ══ 광장 살림: 네모 나무화분·긴 의자·그늘막·둥근 꽃화분·가로등 ══
PLT = c3((305, 537), (357, 523), (380, 590), (420, 557), (238, 630), (312, 633), (270, 683), (170, 678), (376, 677), (443, 686), (385, 730), (325, 748), (487, 750), (72, 712), (76, 776), (150, 805), (120, 720), (180, 730), (118, 598), (650, 838), (707, 807), (655, 945), (540, 830), (375, 800), (230, 790)) + c5((1305, 165), (870, 42))
for i, p in enumerate(PLT):
    q = np.array(R(*p))
    if not LPL.buffer(-3).contains(Point(q)): continue
    y = gh(*q) / S; M.box('gran', (X(q[0]), Z(q[1])), (1, .25), 1.15, 1.15, y - .1, y + .42); M.box('grass', (X(q[0]), Z(q[1])), (1, .25), .95, .95, y + .42, y + .46); leaf(F, *q, .74 + .1 * (i % 3), ('#6b9440', '#5f8a3c', '#7b9c46')[i % 3], i)
def bench(px, u):
    q = np.array(R(*px)); y = gh(*q) / S; M.box('wood', (X(q[0]), Z(q[1])), u, 1.2, .3, y + .34, y + .46); [M.box('gran', (X(q[0]) + u[0] * s, Z(q[1]) + u[1] * s), u, .16, .26, y - .1, y + .34) for s in (-.75, .75)]
for p in c3((140, 575), (205, 720), (275, 745), (410, 795), (350, 470), (460, 460), (490, 590), (210, 800)): bench(p, (.92, .39))
for p in c5((1285, 850), (1180, 700), (1130, 1000)): LPL.contains(Point(R(*p))) and bench(p, (.92, .39))
for i, x in enumerate(np.linspace(1356, 1510, 8)): parasol(np.array(R(x, 648 + (x - 1356) * .06)), '#24483f')
for i in range(9):                                       # 벽 앞 대나무 화분: 가는 줄기와 작은 잎덩이
    p = np.array(R(1362 + i * 20, 641.5 + i * 1.33)); y = P0 / S; lathe(M, 'paint', p, [(.42, P0), (.55, P0 + .8 * S)], 10, '#cfc9bc'); [M.bar('paint', (X(p[0]) + a, y + .7, Z(p[1]) + b), (X(p[0]) + a * 2.2, y + 4.3, Z(p[1]) + b * 2), .03, '#8a9a4a', 4) for a, b in ((-.15, 0), (.12, .1), (0, -.15))]; F.ico((X(p[0]), y + 3.6, Z(p[1])), .85, '#a9ad52', i, 1.5)
for k in range(6):                                       # 계단 옆 둥근 꽃화분
    t = radians(219 + k * .7); r_2 = 262 - k * 8; q = np.array((FC[0] + r_2 * K * 1. * cos(t), FC[1] + r_2 * K * 1. * sin(t)))
    if FAN.buffer(-2).contains(Point(q)): y = gh(*q); lathe(M, 'paint', q, [(.35, y), (.8, y + .45 * S), (.95, y + .8 * S)], 14, '#8b8d8b'); M.ico(V(*q, y + .95 * S), .78, ('#d98a3a', '#e0b63c')[k % 2], k, .5)
def longpl(a, b, w=1.1, col='#8d8f4c'):                   # 긴 화단과 억새
    a, b = np.array(R(*a)), np.array(R(*b)); u = b - a; L = np.hypot(*u); n = max(1, int(L / 9))
    for i in range(n): p, q = a + u * i / n, a + u * (i + 1) / n; c = (p + q) / 2; y0, y1 = gh(*p) / S, gh(*q) / S; M.box('gran', (X(c[0]), Z(c[1])), u, L / n / 2 / S, w / 2, min(y0, y1) - .3, y0 + .5, y1b=y1 + .5); [M.ico((X(e[0]), (gh(*e)) / S + .8, Z(e[1])), .62, ('#a39a58', col, '#7f8a44')[int(t * 9 + i) % 3], int(t * 50) + i, .9) for t in (.2, .5, .8) for e in [p + (q - p) * t]]
for a, b in (((510, 98), (640, 92)), ((445, 64), (638, 58)), ((678, 88), (772, 80)), ((410, 138), (372, 245)), ((440, 148), (400, 258)), ((352, 290), (318, 398)), ((388, 296), (342, 404))): longpl(*c3(a, b))
def lamp(px, h=4.6):
    q = np.array(R(*px)); y = gh(*q) / S; M.bar('paint', (X(q[0]), y - .1, Z(q[1])), (X(q[0]), y + h, Z(q[1])), .06, '#8d9294', 6); M.box('paint', (X(q[0]), Z(q[1])), (1, 0), .18, .18, y + h - .1, y + h + .45, col='#eef0ea')
for l, st, off in ((RING, 24, 5), (HPATH2, 26, 3), (OP1, 26, 3), (OP2, 26, 3)):
    for d in np.arange(6, l.length, st): a, b = [np.array(l.interpolate(d + k).coords[0]) for k in (-.4, .4)]; v = (b - a) / np.hypot(*(b - a)); q = (a + b) / 2 + np.array((-v[1], v[0])) * off; SITE.contains(Point(q)) and lamp(((q[0] - TX) / K, (q[1] - TZ) / K))
for p in ((1040, 150), (1090, 240), (1120, 340), (900, 335), (800, 335), (748, 480), (1470, 752), (1620, 760), (1760, 770), (1265, 1205), (1330, 1245)): lamp(p)
for d in np.arange(20, NRD.length - 10, 55): a, b = [np.array(NRD.interpolate(d + k).coords[0]) for k in (-.4, .4)]; v = (b - a) / np.hypot(*(b - a)); q = (a + b) / 2 + np.array((v[1], -v[0])) * 7.2; lamp(((q[0] - TX) / K, (q[1] - TZ) / K), 6.5)
# 미르폭포 바위
for i in range(40): t = rnd.uniform(-2.7, -.3); q = np.array((MIR.centroid.x, MIR.centroid.y)) + np.array((cos(t), sin(t))) * rnd.uniform(15, 23); MIR.contains(Point(q)) or E_.ico(V(*q, gh(*q) + .5 + 1.5 * rnd.rand()), rnd.uniform(.7, 1.9), ('#7e7c74', '#8c887d', '#6f6d66')[i % 3], i, .75, 'rockc')
q = np.array((MIR.centroid.x + 3, MIR.centroid.y - 15)); E_.quad('water', V(q[0] - 2.5, q[1] + 2.5, -43.), V(q[0] + 1, q[1] + 2.5, -43.), V(q[0] + .7, q[1], -38.6), V(q[0] - 2, q[1], -38.6), col='#dfe9ea')
# ══ 숲과 나무 ══ (나무 규칙: 소나무·둥근 활엽수·단풍, 9m 넘게 띄움)
paved = unary_union([g for n, g, f, m in REG if n not in ('floor', 'lawn', 'ter', 'gard', 'isl', 'soil', 'podi')])
no = unary_union([b.buffer(6) for b in BLDS]).union(paved.buffer(3.2)).union(POND.buffer(5)).union(Point(PAV).buffer(9)).union(Point(BELL).buffer(16)).union(unary_union([SAND, MORAN, MIR, LOT1, LOT2]).buffer(3)).union(GSUN).union(PODI.buffer(4))
for p in (NAMGYE, GALH1, GALH2, (1547, 1151), (1592, 1183), (1680, 1126), (1681, 1186)): no = no.union(Point(R(*p)).buffer(13))
no = no.union(HLAWN.buffer(-3)).union(Polygon([R(1480, 1120), R(1560, 1050), R(1600, 1140), R(1500, 1160)]))
no = no.union(NSOIL.buffer(-1))
fre = SITE.difference(no).buffer(-1.5); shapely.prepare(fre); b = SITE0.bounds; opn = unary_union([LAWN, STN]); shapely.prepare(opn); pen = PENI.union(PG(c9((480, 320), (1000, 260), (900, 500), (640, 560)))).union(PG(c3((500, 130), (1460, 110), (1060, 300), (560, 330)))); shapely.prepare(pen)
CAND = np.stack([rnd.uniform(b[0], b[2], 40000), rnd.uniform(b[1], b[3], 40000)], 1); CAND = CAND[shapely.contains_xy(fre, *CAND.T)]; gr_ = {}; TR = []
for p in CAND:
    pk = shapely.contains_xy(opn, *p); gap = 23. if pk else 18.; k_ = (int(p[0] // 23), int(p[1] // 23)); nb_ = [q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in gr_.get((k_[0] + i, k_[1] + j), [])]
    if all(np.hypot(*(p - q)) > gap for q in nb_): gr_.setdefault(k_, []).append(p); TR.append((p, pk))
CL = ('#5f8a3c', '#6c9442', '#507a38', '#7d9a45', '#587f3e'); FALLC = ('#b8863c', '#a85a34', '#c49a48')
print('나무', len(TR), '터인 곳', sum(k for _, k in TR))
for i, (p, pk) in enumerate(TR):
    k_ = .84 + .4 * rnd.rand(); q = rnd.rand(); pn = .8 if shapely.contains_xy(pen, *p) else .42
    pine(F, *p, k_, i) if q < pn else leaf(F, *p, k_, FALLC[i % 3] if rnd.rand() < .1 else CL[rnd.randint(5)], i)
for g, st in ((PROM, 12),):                              # 보신각 길 가운데 나무 줄
    for x in (1512, 1527, 1560, 1584, 1620, 1642, 1680, 1706, 1735, 1772, 1792, 1830, 1858): q = np.array(R(x, 769 + (x - 1512) * .066)); leaf(F, *q, .6, '#5f8a3c', x)
for p in c5((1285, 400), (1268, 440), (1250, 495), (1215, 560), (1205, 610), (1392, 455), (1372, 510), (1335, 600), (1322, 650), (1305, 690)): q = np.array(R(*p)); leaf(F, *q, .72, '#6b9440', int(p[0]))
bs = unary_union([LAWN, *ISL, *BISL, TER1, GSUN]).intersection(SITE).difference(no.buffer(-1.5)).buffer(-.6); shapely.prepare(bs); nb = 0; bb = bs.bounds
while nb < 240:
    p = (rnd.uniform(bb[0], bb[2]), rnd.uniform(bb[1], bb[3]))
    if shapely.contains_xy(bs, *p): nb += 1; F.ico(V(*p, gh(*p) + .5), .55 + .5 * rnd.rand(), ('#4f7a34', '#6d7f38', '#8a5a3c', '#5c8238')[rnd.randint(4)], nb, .7)
