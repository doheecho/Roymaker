# 신당KCC스위첸·신당파인힐하나유보라·난계로변 주택 모델 — python3 build.py 출력폴더 → hana·mall·houses·kcc·signs .glb (공통 함수는 make_haengdang·make_prugio build.py를 쓴다)
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); rd_ = lambda p: open(os.path.join(HERE0, p), encoding='utf8').read(); sys.path.append(os.path.join(HERE0, '../make_xi'))
_hd, _pr = rd_('../make_haengdang/build.py'), rd_('../make_prugio/build.py')
_hd = _hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")].replace("exec(_g); exec(", "_g = _g.replace(\"'conc' if ea[i] - ha[i] > 1.2\", \"wmat(p) if ea[i] - ha[i] > 1.2\").replace(\"else 'conc', lo[0]\", \"else wmat(p), lo[0]\"); exec(_g); exec(", 1); exec(_hd); import ground as GR
def wmat(p):                                            # 옹벽 무늬
    q = Point(p)
    if B_.distance(q) < .5: return 'kst'
    return 'gren' if LANE.distance(q) < 5 or STR.distance(q) < .3 else 'hst'
_q = random.Random(9); VR = lambda x, y, h: (X(D(x, y)[0]), h, Z(D(x, y)[1])); G0 = lambda x, y: Y(hp(gha, x, y)); YGp = lambda x, y: YG(*D(x, y))
NOT = unary_union([F_(k, 3) for k in FPR] + [r[1] for r in REG if r[0] in ('stair', 'path', 'drive', 'garage', 'walk', 'front', 'play', 'plaza', 'gate', 'lane', 'yard', 'alley', 'pod', 'ring', 'island')] + [PD.buffer(2)])
exec(_pr[_pr.index('def scatter('):_pr.index('# ══ 단지와 땅')])
def fw(p, q, to):                                       # px 두 점 벽, 앞면이 to(px)를 본다
    w = Wall(D(*p), D(*q)); c = w.P(w.L / 2, 0, 0); t = VR(*to, 0); return w if (np.array((t[0] - c[0], t[2] - c[2])) @ w.n) > 0 else Wall(D(*q), D(*p))
def facing(W_, to): t = VR(*to, 0); return max((w for w in W_ if w.L > 2), key=lambda w: (lambda c: (np.array((t[0] - c[0], t[2] - c[2])) / hypot(t[0] - c[0], t[2] - c[2])) @ w.n)(w.P(w.L / 2, 0, 0)))
def bdl(w, k, c, y0, h, o=.14, bg='#2a2c2f', dp=.12):    # 판 간판: 뒤에 얇은 상자
    v = btex.b.SIGNS[k]; b_ = h * v[0] / v[1]; w.box('paint', c - b_ / 2 - .04, c + b_ / 2 + .04, o - dp, o - .01, y0 - .04, y0 + h + .04, bg, 'frltb'); tx_(w, k, c, y0, h, o)
def rail_(P, m, h, ys__=None, col=None, post=.06, ev=2): fence(P, m, h, col, [float(gha(*p)[0]) for p in P] if ys__ is None else ys__, post, ev)
def pts(line, st=3.0): return along(line, st)
def panel_fence(Lpx, m, h, y=None, st=3.0): P = pts(L_(*Lpx), st); rail_(P, m, h, None if y is None else [y] * len(P))
REG_ALL = REG
def groundof(B): global REG; REG = [r for r in REG_ALL if B.buffer(.2).contains(r[1].representative_point())]; ground(); REG = REG_ALL
# ══════ 하나·유보라 단지 땅 ══════
PART[0] = '하나·유보라'; groundof(A_); cen = FC
# 회차로 가운데 분수 화단
c = D(*FC); cx, cz = X(c[0]), Z(c[1]); g = Y(HP); cyl('hst', cx, cz, g, g + .55, 21 * KP / S + .25, n=28, cap=False); cyl('hst', cx, cz, g + .2, g + 1.5, 1.5, 1.3, 16, cap=True); blob(cx, g + 1.9, cz, 1.3, .6, 1.3, '#5f8a3c')
for a in np.linspace(0, 2 * pi, 12)[:-1]: blob(cx + 3.0 * cos(a), g + .62, cz + 3.0 * sin(a), .75, .5, .75, _q.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c96a7a']))
# ── 문주 ── 길을 가로지르는 회색 판 지붕과 기둥 둘
w = fw((211, 727), (211, 843), (150, 785)); L = w.L; yg = Y(fG(*[np.array([v]) for v in D(211, 786)])[0]); yb = yg + 4.5
w.box('hmet', 0, L, -2.0, 0, yb, yb + 1.15, None, 'frltbk'); w.box('paint', .05, L - .05, -1.95, -.05, yb - .03, yb, '#5d6265', 'b')
for s0, s1 in ((.0, 1.5), (L - 8.2, L - 6.4)): w.box('hmet', s0, s1, -2.0, -.05, yg - 1.2, yb, None, 'frlk')
tx_(w, 'hgate', L - 4.6, yb + .18, .8, .06); [w.box('paint', L - 7.9 + i * .38, L - 7.6 + i * .38, -.06, -.02, yg + 1.5, yg + 1.8, c_, 'f') for i, c_ in enumerate(('#5f8f86', '#e6e8e8', '#5f8f86'))]
# 경비실
gp = G_((224, 826), (262, 826), (262, 842), (224, 842)); yg2 = Y(HP) + .1; W_ = mass(gp, 'hst', yg2 - .6, yg2 + 3.0, 'croof', .35)
for w in W_: band(w, 'w_low', .5, w.L - .5, yg2 + 1.0, yg2 + 2.6, .06)
w = facing(W_, (240, 780)); lab(w, 'guard', w.L / 2, yg2 + 2.65, .45)
# 차단기·안내봉
for x, s in ((250, 1), (268, -1)):
    f = Fr(*D(x, 787), 0); y = YGp(x, 787); box3('paint', f, -2.6, 2.6, -.45, .45, y - .1, y + .16, '#d8b62c'); box3('paint', f, -.3, .3, -.3, .3, y + .1, y + 1.5, '#3a78a8'); box3('paint', f, .9, 1.3, -.2, .2, y + .1, y + 1.9, '#2a2c2e'); e = f(0, s * 4.6, 0); bar('paint', f(0, 0, y + 1.25), (e[0], y + 1.25, e[2]), .1, '#f0f0ee')
for x, y_ in ((196, 786), (182, 786), (300, 790), (312, 796)): c = D(x, y_); cyl('paint', X(c[0]), Z(c[1]), YG(*c), YG(*c) + .75, .05, n=6, col='#e2622e')
# ── 놀이터 둘 ──
slide(*D(446, 526), .2, '#e0a83c', '#8a8f92', '#d8633a'); swing(*D(486, 536), 0); [bench(*D(x, y)[:0] or (x, y), a) for x, y, a in ((412, 506, 1.57), (412, 540, 1.57), (500, 510, 0), (470, 550, 0))]
def arch3(x, y, a, r, l, cs):                           # 둥근 터널 놀이대
    f = Fr(*D(x, y), a); g = YGp(x, y); n = 9
    for k in range(3):
        for i in range(n): t0, t1 = pi * i / n, pi * (i + 1) / n; q = [f(r * cos(t), -l / 2 + l * (k + e) / 3, g + r * sin(t)) for t, e in ((t0, 0), (t0, 1), (t1, 1), (t1, 0))]; quad('paint', *q, None, cs[(i + k) % len(cs)]); quad('paint', *q[::-1], None, cs[(i + k) % len(cs)])
slide(*D(352, 1006), -.2, '#b0553a', '#7a5a4a', '#e0a83c'); arch3(300, 1008, 1.2, 1.9, 5.2, ('#e0863c', '#f0c04a', '#c9503a', '#3f8f6a')); arch3(322, 1018, .3, 1.5, 3.6, ('#c9503a', '#e0a04a')); [bench(x, y, a) for x, y, a in ((392, 990, .2), (404, 1014, -.6), (276, 1002, .6))]
pav(356, 974, 1.9, 4, '#55585b', 2.5)                   # 산책로 정자
# ── 안마당: 환기탑·계단실·벤치·화단 ──
gv = G_((236, 486), (264, 486), (264, 526), (236, 526)); mass(gv, 'hst', Y(HP) - .3, Y(HP) + 1.3, 'grate', .15)
gs = G_((334, 492), (350, 486), (351, 536), (338, 528)); W_ = mass(gs, 'hst', Y(HP) - .3, Y(HP) + 2.7, 'croof', .3); [band(w, 'pgl3', .3, w.L - .3, Y(HP) + .3, Y(HP) + 2.4, .05) for w in W_ if w.L > 3]
ge = G_((520, 592), (541, 592), (541, 612), (520, 612)); mass(ge, 'hst', Y(HP) - .3, Y(HP) + 1.2, 'grate', .15); mass(G_((367, 378), (393, 380), (392, 394), (367, 392)), 'hst', Y(HP), Y(-5.6) + 2.6, 'croof', .2)
for x, y, rx, ry in ((280, 530, 24, 18), (300, 560, 16, 9), (420, 480, 16, 5), (480, 572, 24, 6), (430, 745, 18, 6), (300, 712, 20, 5), (460, 812, 30, 7), (460, 764, 30, 6)):
    for a in np.linspace(0, 2 * pi, 8)[:-1]: p = D(x + rx * cos(a), y + ry * sin(a)); SITE.contains(Point(p)) and not unary_union([F_(k, 1) for k in FPR]).contains(Point(p)) and bush(*p, _q.uniform(.7, 1.05), _q.choice(['#4f7a38', '#5f8a3c', '#476f33', '#7a9a4a']))
[bench(x, y, a) for x, y, a in ((400, 620, 1.57), (400, 660, 1.57), (344, 620, 1.57), (344, 560, 1.57), (440, 782, 0), (500, 782, 0), (470, 958, .2), (260, 958, -.4))]
[lamp(*D(x, y)) for x, y in ((348, 480), (402, 480), (346, 600), (400, 600), (398, 700), (346, 700), (306, 748), (240, 748), (440, 798), (520, 798), (350, 850), (394, 900), (350, 930), (250, 984), (440, 952), (520, 966), (228, 480), (228, 580), (228, 690))]
# 105·106동 단: 옹벽 위 난간, 가운데 오름길 난간
for P in (((184, 843), (345, 843)), ((396, 843), (545, 843))): panel_fence(P, 'krail', 1.0, HS_)
for s in (-1, 1): srail([(x + s * 20.5, y) for x, y in PSG], '#8f9497', 1.0, .05, 2.4)
# 바깥 둘레: 동쪽 담 난간, 서쪽(주택 위) 난간, 남쪽 길가 가드레일
panel_fence(((547, 436), (547, 838)), 'krail', 1.25, HP); panel_fence(((545, 846), (545, 968)), 'krail', 1.25, HS_); panel_fence(((228, 492), (184, 521), (198, 570), (209, 614), (176, 636), (215, 672), (212, 738)), 'krail', 1.25, HP); panel_fence(((214, 402), (228, 490)), 'krail', 1.25, HP)
P = [p for p in pts(R10.line.parallel_offset(R10.half - .5, 'left'), 3) if 205 < P_(*p)[0] < 545]; H_ = [float(outer(*p)[0]) + .45 for p in P]
for a, b_, h0, h9 in zip(P, P[1:], H_, H_[1:]): [quad('paint', V3(u, Y(i) + .55), V3(v, Y(j) + .55), V3(v, Y(j) + .88), V3(u, Y(i) + .88), None, '#b9bdbf') for u, v, i, j in ((a, b_, h0, h9), (b_, a, h9, h0))]; cyl('paint', X(a[0]), Z(a[1]), Y(h0) - .2, Y(h0) + .9, .07, n=6, col='#9ba0a3'); quad('conc', V3(a, Y(h0) - .1), V3(b_, Y(h9) - .1), V3(b_, Y(h9) + .4), V3(a, Y(h0) + .4)); quad('conc', V3(b_, Y(h9) - 1.4), V3(a, Y(h0) - 1.4), V3(a, Y(h0) + .4), V3(b_, Y(h9) + .4))
# 모퉁이 바위 화단
def rocks(Lpx, st=2.6, r=.75, off=0, top=.0):
    for p in pts(L_(*Lpx), st):
        if not SITE.buffer(-.6).contains(Point(p)): continue
        u = _q.uniform(.75, 1.25); cyl('paint', X(p[0]), Z(p[1]), YG(*p) - .5, YG(*p) + .55 * u + top, r * u * 1.05, r * u * .7, 7, _q.choice(['#a9a8a3', '#9a9994', '#b7b6b1', '#8d8c87', '#a2a39c']))
rocks(((204, 1006), (222, 1000), (246, 1003), (262, 1010))); rocks(((180, 962), (176, 982), (190, 984)))
# 난계로변 안길: 흰 울타리(초록 물결), 오르는 계단 난간, 주차된 차
lw = [p for p in pts(LANE.parallel_offset(3.5, 'right'), 3) if 318 < P_(*p)[1] < 640]
if Point(lw[0]).distance(NAN) > LANE.distance(NAN): lw = [p for p in pts(LANE.parallel_offset(3.5, 'left'), 3) if 318 < P_(*p)[1] < 640]
rail_(lw, 'lrail', 1.15, [float(outer(*p)[0]) + .45 for p in lw]); rail_(lw[::-1], 'lrail', 1.15, [float(outer(*p)[0]) + .45 for p in lw[::-1]])
for a, b_, w_, h0, h9 in STAIR[:1]:
    u = (b_ - a) / np.hypot(*(b_ - a)); v = np.array((-u[1], u[0])); [srail([P_(*(a + v * o)), P_(*(b_ + v * o))], '#c4c8ca', 1.0, .05, 2.2, lambda t: h0 + (h9 - h0) * t) for o in (-w_ / 2 + .2, w_ / 2 - .2)]
for x, y, a in ((71, 506, 1.08), (84, 531, 1.08), (98, 556, 1.1), (112, 582, 1.12)): car(*D(x, y), a)
# 나무: 둘레와 정원에 적당히
scatter(G_((268, 484), (330, 484), (334, 580), (236, 580), (236, 536), (268, 532)), 6, ('round', 'pine', 'maple'), 12, (.75, .95)); scatter(G_((402, 462), (540, 462), (540, 500), (402, 500)).union(G_((402, 560), (540, 560), (540, 606), (402, 606))), 6, ('round', 'pine'), 13, (.7, .9)); scatter(G_((222, 400), (545, 455), (545, 470), (222, 470)), 5, ('pine', 'round'), 14, (.7, .9)); scatter(G_((200, 520), (222, 490), (222, 735), (213, 735), (176, 636)), 7, ('round', 'pine', 'round'), 13, (.75, .95), 2.2)
scatter(G_((400, 700), (545, 706), (545, 775), (430, 775)).union(G_((430, 800), (545, 800), (545, 838), (400, 838))), 7, ('pine', 'round', 'maple'), 13, (.75, .95), 2.2); scatter(G_((166, 842), (196, 842), (196, 968), (160, 980)), 6, ('pine',), 13, (.85, 1.05), 1.8); scatter(G_((240, 950), (330, 962), (330, 982), (262, 1000)).union(G_((395, 965), (470, 985), (540, 990), (540, 1010), (430, 1012))), 7, ('round', 'maple', 'pine'), 13, (.7, .9), 2); scatter(G_((230, 595), (300, 595), (300, 612), (230, 612)).union(G_((224, 694), (300, 694), (340, 735), (224, 735))), 4, ('round', 'pine'), 12, (.7, .9))
for k in ('HN101', 'HN102', 'HN103', 'HN104', 'HN105', 'HN106'):        # 동 둘레 낮은 관목
    l = F_(k, 1.9).exterior
    for s in np.arange(0, l.length, 8.5): p = l.interpolate(s + _q.uniform(0, 3)).coords[0]; SITE.contains(Point(p)) and not NOT.difference(F_(k, 3)).contains(Point(p)) and not PD.buffer(1).contains(Point(p)) and bush(*p, _q.uniform(.6, .9))
out('hana', 'HanaUbora'); print('hana')
# ══════ 왕십리로 상가 ══════
exec(open(os.path.join(HERE, 'mall.py'), encoding='utf8').read())
# ══════ 난계로변 주택 ══════
exec(open(os.path.join(HERE, 'houses.py'), encoding='utf8').read())
# ══════ KCC스위첸 ══════
exec(open(os.path.join(HERE, 'kcc.py'), encoding='utf8').read())
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
out('signs', 'SdkhSigns'); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
