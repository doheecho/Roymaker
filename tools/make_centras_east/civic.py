# 센트라스 동쪽에 새로 만드는 건물: 삼성교회, 도선고등학교, 꽃재교회. 저마다 원점이 따로다(CIV: 이름 → 자리). build.py가 불러 쓴다
CIV = {'samsung': D(654, 794), 'dosun': D(945, 250), 'kkot': D(1240, 248)}
def begin(k): layout.OX, layout.OZ = CIV[k]; PART[0] = {'samsung': '삼성교회', 'dosun': '도선고등학교', 'kkot': '꽃재교회'}[k]; return len(SQ)
def end(k, n0):                                          # 간판은 단지 간판 GLB 원점으로 옮긴다
    dx, dz = (CIV[k][0] - 510.0) / S, (CIV[k][1] + 2040.0) / S
    for q in SQ[n0:]: q[1] += dx; q[3] += dz
    save(os.path.join(OUTD, k + '.glb'), k); G.clear(); layout.OX, layout.OZ = 510.0, -2040.0
def rect(x0, x1, y0, y1): return dict(n=Wall(D(x1, y0), D(x0, y0)), s=Wall(D(x0, y1), D(x1, y1)), w=Wall(D(x0, y0), D(x0, y1)), e=Wall(D(x1, y1), D(x1, y0)))
def roof(g, y, m='paint', col='#b4b6b4', h=.9, wm_='white'): flat(g, y, m, col); P = list(g.exterior.coords)[:-1]; P = P[::-1] if g.exterior.is_ccw else P; [(lambda v: (v.box(wm_, -.05, v.L + .05, -.3, .06, y - .5, y + h, None, 'ftk')))(Wall(a, b)) for a, b in zip(P, P[1:] + P[:1])]
# ── 삼성교회: 유리벽 7층, 서면에 갈색 세로 루버와 이름, 동·북면은 흰 돌 ──
n0 = begin('samsung'); y = Y(HSAM); R_ = rect(*SAMS); H_ = 27.4
for k in 'sw':
    v = R_[k]; v.face('gran2', 0, v.L, 0, y - 1.2, y + .3); recess(v, .3, v.L - .3, 1.4, y, y + 3.9, 'dkgr', 'paver'); v.pic('shop0', .3, v.L - .3, -1.4, y, y + 3.6, max(1, round(v.L / 6))); [v.box('white', a - .35, a + .35, -.9, .02, y - .5, y + 3.9, None, 'frl') for a in np.linspace(.5, v.L - .5, max(3, round(v.L / 5.4)))]
    [v.pic('scur', .6, v.L - .6, .02, y + 3.9 + i * 3.8, y + 3.9 + (i + 1) * 3.8 if i < 5 else y + H_ - .8, max(1, round(v.L / 8))) for i in range(6)]; v.box('gran2', 0, .7, -.2, .25, y + 3.7, y + H_, None, 'frltb'); v.box('gran2', v.L - .7, v.L, -.2, .25, y + 3.7, y + H_, None, 'frltb'); v.box('gran2', 0, v.L, -.3, .3, y + H_ - .9, y + H_, None, 'frltbk')
v = R_['w']; v.box('brlv', v.L - 3.6, v.L - 1.0, 0, .28, y + 4.2, y + H_ - 1.0, None, 'frltb'); v.sg('samv', v.L - 2.9, v.L - 1.7, .34, y + H_ - 8.4, y + H_ - 2.6)
v = R_['s']; v.sg('samh', 1.6, 6.4, .34, y + H_ - 2.6, y + H_ - 1.2); [v.box('paint', a, b, .02, .3, y + c, y + d, '#2b2e30', 'frltb') for a, b, c, d in ((v.L - 2.4, v.L - 2.1, 13.5, 21.5), (v.L - 3.8, v.L - .7, 18.6, 18.9))]
for k in 'en': v = R_[k]; v.face('white', 0, v.L, 0, y - 1.2, y + H_)
v = R_['e']; v.pic('scur', .5, 2.6, .05, y + 4.4, y + H_ - 1.2, .25); [v.pic('winb', a, a + .9, .05, y + 18.4, y + 19.8, .2) for a in (7.2, 9.0)]; v.sg('samh', 3.4, 7.4, .08, y + H_ - 2.6, y + H_ - 1.4); v = R_['n']; [v.pic('winb', a, a + 3, .05, y + 4.4 + 3.8 * i, y + 6.2 + 3.8 * i, .6) for i in range(5) for a in (4, 12, 20)]
roof(BX(*SAMS), y + H_ - .5, 'paint', '#a9a49c', .5); boxp((612, 778), (624, 808), y + H_ - .5, y + H_ + 2.2, 'gran2', '#8f9294'); boxp((676, 780), (690, 800), y + H_ - .5, y + H_ + 1.4, 'gran2', '#8f9294'); bar('paint', V3(D(604, 814), y + H_), V3(D(604, 814), y + H_ + 3.6), .16, '#e8eaea'); a = V3(D(604, 814), y + H_ + 2.6); bar('paint', (a[0] - .8, a[1], a[2]), (a[0] + .8, a[1], a[2]), .16, '#e8eaea')
end('samsung', n0)
# ── 도선고등학교: 회색 돌띠와 벽돌, 파란 창틀 ──
n0 = begin('dosun'); y = Y(HSCH); FH_ = 3.9
def school(q, nf, faces='nsew', piloti='', ph=0):
    R_ = rect(*q); h = y + nf * FH_ + .9
    for k in faces:
        v = R_[k]; n = max(1, round(v.L / 8)); v.face('gran2', 0, v.L, 0, y - 1.2, y)
        for i in range(nf):
            if i == 0 and k in piloti: recess(v, .2, v.L - .2, 5.5, y - .1, y + FH_ - .3, 'gran2', 'conc'); v.face('gran2', 0, v.L, 0, y + FH_ - .3, y + FH_); [v.box('schb', a - .35, a + .35, -.7, .02, y - .3, y + FH_ - .3, None, 'frl') for a in np.linspace(.6, v.L - .6, max(2, round(v.L / 7) + 1))]; continue
            v.pic('schw', 0, v.L, 0, y + i * FH_, y + (i + 1) * FH_, n)
        v.face('white', 0, v.L, .02, h - .95, h)
    return R_, h
R_, h = school(SCH['w'], 5); roof(BX(*SCH['w']), h, 'paint', '#b9bcbb', .7); R_, hm = school(SCH['m'], 5); roof(BX(*SCH['m']), hm, 'paint', '#b4b7b6', .7)
flat(BX(911, 1076, 274, 338), hm + .75, 'paint', '#39434f'); [bar('paint', V3(D(911, z), hm + .78), V3(D(1076, z), hm + .78), .1, '#8b98a4') for z in range(282, 338, 9)]      # 태양광판
R_c, hc = school(SCH['con'], 4, 'nsew', 'n'); roof(BX(*SCH['con']), hc, 'paint', '#b4b7b6', .7); R_g, hg = school(SCH['gar'], 4); roof(BX(*SCH['gar']), hg, 'grass', None, 1.0); flat(EL(1046, 168, 21, 27), hg + .08, 'clay')
[boxp(a, b, hc, hc + c, 'white', '#9ea3a5') for a, b, c in (((985, 162), (1010, 200), 3.2), ((950, 166), (975, 200), 1.4))]; boxp((870, 300), (900, 335), hm, hm + 2.2, 'white', '#a9adaf')
R_ = rect(*SCH['gym']); h = 17.6                          # 강당: 북쪽(마장로)에 이름과 색유리 창
for k in 'nsew': R_[k].face('gran2' if k != 'n' else 'schb', 0, R_[k].L, 0, y - 1.2, y + h); R_[k].face('white', 0, R_[k].L, .02, y + h - 1.4, y + h)
v = R_['n']; a = v.L * .62; v.face('gran2', a, v.L, .06, y - .3, y + h - 3.4); v.pic('winb', a + 1.5, a + 5, .1, y + 9.4, y + 11, .7); v.face('gran2', 0, v.L, .04, y + h - 3.0, y + h - 1.4); [v.pic('winb', 1.0 + i * 2.6, 2.4 + i * 2.6, .07, y + h - 4.8, y + h - 3.5, .25) for i in range(12)]; v.box('gran2', 3.4, 17.4, .02, .16, y + 7.0, y + 11.9, None, 'frltb')
for i in range(11):
    for j in range(3): v.face('paint', 3.8 + i * 1.22, 4.7 + i * 1.22, .19, y + 7.4 + j * 1.45, y + 8.7 + j * 1.45, None, ('#7a3f35', '#3f5a86', '#8a5a3a', '#4a6a8a', '#94543f')[(i * 2 + j) % 5])
recess(v, 1.0, a - 1, 5, y - .1, y + 3.4, 'gran2', 'asphalt'); [v.box('schb', s - .4, s + .4, -.8, .05, y - .3, y + 3.5, None, 'frl') for s in np.linspace(1.0, a - 1, 5)]; v.pic('winb', 2.0, a - 2, .07, y + 4.3, y + 5.6, 3); v.sg('dosun', 1.0, 15.5, .1, y + h - 1.35, y + h + .05, True)
for k in 'ew': v = R_[k]; [v.pic('winb', s, s + 3.4, .05, y + 10.5, y + 13, .7) for s in np.arange(2, v.L - 4, 5)]
v = R_['s']; [v.pic('winb', s, s + 3.4, .05, y + 10.5, y + 13, .7) for s in np.arange(2, v.L - 4, 5)]; roof(BX(*SCH['gym']), y + h - .2, 'paint', '#eceded', .3); n = 6
for i in range(n): a0, a1 = 792 + 50 * i / n, 792 + 50 * (i + 1) / n; q = [V3(D(a0, 268), y + 3.0), V3(D(a1, 268), y + 3.0), V3(D(a1, 249), y + 3.7), V3(D(a0, 249), y + 3.7)]; c = ('#4a90b8', '#e8c23a', '#5aa06a', '#eef0ee')[i % 4]; quad('paint', *q, None, c); quad('paint', *q[::-1], None, c)
w = Wall(D(930, 345.6), D(990, 345.6)); w.box('gran2', 4, w.L - 4, 0, 3.0, y + 3.6, y + 4.2, None, 'frltb'); [w.box('gran2', a, a + .5, 2.3, 2.9, y - .2, y + 3.6, None, 'frlk') for a in (4.2, w.L - 4.8)]
end('dosun', n0)
# ── 꽃재교회: 흰 타공판이 휘어 오르는 아치, 청록 유리 원통(위는 하늘정원) ──
n0 = begin('kkot'); y = Y(HCHU); x0, x1, z0, z1 = CHUR['tw']; HP, HC = 41.0, 18.5
C_ = [(1237, 186), (1266, 184), (1296, 184), *[(1310 + 73 * cos(t), 250 + 66 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 19)], (1296, 315), (1266, 315), (1237, 314)]; pts = D_(*C_)
for i, (a, b) in enumerate(zip(pts[1:], pts)):           # 원통: 바깥에서 보아 왼→오른이 되게 뒤집어 돈다
    v = Wall(a, b); n = max(.4, round(v.L / 3) / 3); v.face('gran2', 0, v.L, 0, y - 1.5, y); [v.pic('gcur', 0, v.L, 0, y + j * 3.7, y + (j + 1) * 3.7, n) for j in range(5)]; [v.box('white', 0, v.L, 0, .35, y + j * 3.7 - .12, y + j * 3.7 + .12, None, 'ftb') for j in range(2, 5)]; v.box('white', 0, v.L, -.5, .45, y + HC - .2, y + HC + .7, None, 'ftbk')
flat(Polygon(pts), y + HC, 'grass'); inn = [(1250 + (p[0] - 1250) * .74, 250 + (p[1] - 250) * .74) for p in C_]; fr = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
for i in range(4, 23):                                    # 하늘정원 둘레 유리 지붕 고리
    a, b, c, d = D(*C_[i]), D(*C_[i + 1]), D(*inn[i + 1]), D(*inn[i]); q = [V3(a, y + HC + .7), V3(b, y + HC + .7), V3(c, y + HC + 3.4), V3(d, y + HC + 3.4)]; m = '#dfe4e4' if i % 3 == 0 else '#7fb8bc'; quad('paint', *q[::-1], None, m); quad('paint', *q, None, m); v = Wall(d, c); v.pic('gcur', 0, v.L, .02, y + HC, y + HC + 3.4, .5); v.back('gcur', 0, v.L, .0, y + HC, y + HC + 3.4)
R_ = rect(x0, x1, z0, z1); prof_ = lambda z: 26 + (HP - 26) * max(0, sin(pi * min(1, max(0, (z - z0 + 14) / (z1 - z0 + 20))))) ** .8      # 남북 방향 아치 높이
Zs = np.linspace(z0, z1, 17); xa = lambda z: (x0 + 8 + 26 * sin(pi * (z - z0) / (z1 - z0)), x1 - 8 - 14 * sin(pi * (z - z0) / (z1 - z0)))      # 지붕 띠: 가운데가 잘록하다
for a, b in zip(Zs, Zs[1:]):
    ha, hb = y + prof_(a), y + prof_(b); q = [V3(D(xa(a)[0], a), ha), V3(D(xa(b)[0], b), hb), V3(D(xa(b)[1], b), hb), V3(D(xa(a)[1], a), ha)]; t = [(v[0] / 3.2, v[2] / 3.2) for v in q]; quad('perf', *q, t); dn = [(v[0], v[1] - .5, v[2]) for v in q]; quad('paint', *dn[::-1], None, '#c9cdce')
    for e in (0, 1): p, r = V3(D(xa(a)[e], a), ha), V3(D(xa(b)[e], b), hb); k = [(p[0], p[1] - 1.2, p[2]), (r[0], r[1] - 1.2, r[2]), r, p]; quad('paint', *k, None, '#eef0f0'); quad('paint', *k[::-1], None, '#eef0f0')
for k, x in (('w', x0 + 6), ('e', x1 - 1)):               # 긴 옆벽: 층마다 가로 유리띠가 있는 흰 벽, 위로 갈수록 안쪽 층이 물러난다
    A = (D(x, z0 + 2), D(x, z1 - 2)); v = Wall(*(A if k == 'w' else A[::-1])); L = v.L
    for j in range(10):
        ya = y + (0 if k == 'w' else 0) + j * 3.6; g = lambda s: prof_(z0 + 2 + (z1 - z0 - 4) * (s / L if k == 'w' else 1 - s / L)) - 2.0; S_l = [s for s in np.linspace(0, L, 41) if g(s) >= j * 3.6 + 3.6]
        if len(S_l) > 2: v.pic('slitw', min(S_l), max(S_l), 0, ya, ya + 3.6, max(1, round((max(S_l) - min(S_l)) / 9)))
        S_l and v.top('paint', min(S_l), max(S_l), -4, .0, ya + 3.6, '#cfd3d3')
    v.face('gran2', 0, L, .02, y - 1.5, y + .4)
for k, z in (('n', z0), ('s', z1)): v = R_[k]; v.face('white', 0, v.L, -.3, y - 1.5, y + 24)
v = R_['s']; [v.pic('slitw', 1, v.L - 1, -.25, y + j * 3.6, y + j * 3.6 + 3.6, 2) for j in range(1, 6)]
boxp((1163, 306), (1242, 334), y - 1.5, y + 15.4, 'white', '#b9bcbc'); boxp((1176, 300), (1200, 330), y + 15.4, y + 19, 'white', '#9ea2a4')
# 북쪽 앞면 타공판: 서쪽 끝이 가장 높고 동쪽으로 휘어 내려오며 원통을 감싼다
NP_ = [(x0 - 1, z0 - 3), (1170, z0 - 4), (1195, z0 - 4), (1220, z0 - 4), (1245, z0 - 4), (1270, z0 - 4), (1296, z0 - 3), *[(1310 + 80 * cos(t), 250 + 73 * sin(t)) for t in np.linspace(-pi / 2, -.25, 8)]]
l_ = LineString(D_(*NP_)); LT_ = l_.length; up = lambda t: y + 21.5 + (HP - 21.5) * (1 - sm(np.array((t - .16) / .42))) * 1.0 - 1.2 * max(0, .12 - t) / .12; lo = lambda t: y + 14.6 - 4.6 * exp(-((t - .30) / .17) ** 2) + 5.0 * sm(np.array((t - .72) / .28)); n = 40
for i in range(n):
    t0, t1_ = i / n, (i + 1) / n; a, b = [(lambda p: (p.x, p.y))(l_.interpolate(t * LT_)) for t in (t0, t1_)]; u0, u1, d0, d1 = float(up(t0)), float(up(t1_)), float(lo(t0)), float(lo(t1_)); s0, s1 = t0 * LT_ / S, t1_ * LT_ / S; q = [V3(b, d1), V3(a, d0), V3(a, u0), V3(b, u1)]; uv = [(-s1 / 3.2, -d1 / 3.2), (-s0 / 3.2, -d0 / 3.2), (-s0 / 3.2, -u0 / 3.2), (-s1 / 3.2, -u1 / 3.2)]; quad('perf', *q, uv); quad('perf', *q[::-1], uv[::-1]); [bar('paint', V3(a, e), V3(b, g_), .35, '#eceeee') for e, g_ in ((u0, u1), (d0, d1))]
v = R_['n']; [v.pic('gcur', 1, v.L - 1, .0, y + j * 3.7, y + (j + 1) * 3.7, 3) for j in range(4)]; v.pic('shop0', 6, 14, .06, y, y + 3, 2)
for x in (1158, 1186, 1214, 1242, 1270): cyl('paint', *V3(D(x, z0 - 6), 0)[::2], y - .5, y + 12, .55, n=12, col='#d3d6d6', cap=False)
w = Wall(D(1296, z0 - 4.6), D(1212, z0 - 4.6)); w.sg('kkot', 4, 15.5, .1, y + 15.2, y + 18.6); w = Wall(D(1170, z0 - 6.2), D(1158, z0 - 6.2)); w.box('paint', 0, 2.6, -.1, 0, y + 6.0, y + 7.0, '#1f5a48', 'frltbk'); w.sg('kkots', .05, 2.55, .03, y + 6.05, y + 6.95)
end('kkot', n0)
