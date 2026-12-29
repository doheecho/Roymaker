# 텐즈힐 2단지: 땅·텐즈힐몰(201~205동 아래 상가)·커뮤니티 시설·녹지 다리·후문 문주·이암요양원·왕십리중앙교회·주민센터 — python3 build.py 출력폴더
import sys, os
HERE2 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE2); sys.path.append(os.path.join(HERE2, '../make_xi'))
from kit import *; import btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire')); OUTD = sys.argv[1]; b0 = SITE.bounds
exec(cut('build.py', '_src = open', 'V3 = lambda').replace('HERE,', 'T1,')); V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
exec(cut('build.py', "_g = _src[", 'def rims():      ').replace("'deckend')", "'deckend', 'plaza', 'terr', 'mid')")); 
_ns = unary_union([BX(300, 470, 1024, 1086), BX(470, 650, 1150, 1215), BX(560, 672, 790, 836), BX(476, 640, 300, 420)]); wm = lambda p: 'nstone' if _ns.contains(Point(p)) else 'gran'
exec(cut('build.py', 'def rims():      ', 'SKIPR ='))
_wl = LineString(D_(*WL)); SKIPR = unary_union([_wl.buffer(9), LineString(D_(NE2, NE_, NW)).buffer(9), BRGG.buffer(1), NURG.buffer(3), GUG.buffer(3), CHG.buffer(3)])
ground(); rims()
exec(cut('build.py', 'class Wall:', '# ── 상가 밑동'))
def W2(a, b, **k): return Wall(D(*a), D(*b))
# ════ 텐즈힐몰 ════
yN, yS = Y(YN), Y(YS)
def seg(k, a=None, c=None): p, q = SEG[k]; return W2((WX(p), p), (WX(q), q)), Y(FL[k])
def cap(w, s0, s1, top, yd): w.back('gran', s0, s1, -.4, yd - .4, top); w.top('paint', s0 - .02, s1 + .02, -.42, .16, top + .02, '#8b8a8e'); w.box('paint', s0, s1, -.1, .16, top - .22, top + .02, '#77767b', 'fb')
def shop(w, s0, s1, y, im, h=3.1, d=.45, awn=None, fr=None):
    recess(w, s0, s1, d, y, y + h); w.pic(im, s0, s1, -d, y, y + h, max(1, round((s1 - s0) / 5)))
    if fr: [w.box('paint', a, b_, -.1, .07, y, y + h, fr, 'frl') for a, b_ in ((s0, s0 + .16), (s1 - .16, s1))]; w.box('paint', s0, s1, -.1, .07, y + h - .2, y + h, fr, 'fb')
    if awn:
        n = max(6, round((s1 - s0) / .3)); c0, c1 = awn if isinstance(awn, tuple) else (awn, awn)
        for i in range(n): a, b_ = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; c = c0 if i % 2 else c1; q = [w.P(a, 1.25, y + 2.45), w.P(b_, 1.25, y + 2.45), w.P(b_, .02, y + 3.05), w.P(a, .02, y + 3.05)]; quad('paint', *q, None, c); quad('paint', *q[::-1], None, '#3a3c40'); w.face('paint', a, b_, 1.26, y + 2.2, y + 2.45, None, c)
def louv(w, s0, s1, y0, y1, o=.45): w.box('grand', s0, s1, -.2, o, y0, y1, None, 'frltb'); w.face('louvb', s0 + .5, s1 - .5, o + .02, y0 + .45, y1 - .45); [w.box('paint', s - .04, s + .04, o, o + .06, y0 + .45, y1 - .45, '#7d858a', 'frl') for s in np.linspace(s0 + .5, s1 - .5, max(3, round((s1 - s0) / 2.2) + 1))]
def piers(w, S_, y, h=3.2, t=.45, o=.06): [w.box('gran', max(0, s - t), min(w.L, s + t), -.5, o, y - .7, y + h, None, 'frl') for s in S_]
def onew(w, k, s0, s1, y0, y1): w.box('paint', s0 - .07, s1 + .07, .0, .07, y0 - .07, y1 + .07, '#3a3e42', 'frltb'); w.sg(k, s0, s1, .09, y0, y1, False)
for k in ('A', 'B', 'C', 'E'): w, y = seg(k); w.top('grass', 0, w.L, -7.6 * .357, -.3, (yS if k == 'E' else yN) + .07)
# ── 201동 아래 A: 큰 창 덩이 + 유리 틈 + 열린 2층 복도 ──
PART[0] = '텐즈힐몰 201동 아래'; w, y = seg('A'); L = w.L; TA = 11.6; TB = 10.6
w.face('gran', 0, 21.5, 0, y + 3.1, y + TA); piers(w, (0, 5.4, 10.6, 15.9, 21.5), y); cap(w, 0, 21.5, y + TA, yN); w.rt('gran', 21.5, -1.6, 0, y - .5, y + TA)
for i, (k, a, b_, aw, im) in enumerate((('manbok', .5, 4.9, ('#23538c', '#1f4a7e'), 'shop4'), ('seoreung', 5.9, 10.1, ('#262c3c', '#262c3c'), 'shop1'), ('yogurt', 11.1, 15.4, ('#2f6fd0', '#2a63bd'), 'shop3'), (None, 16.4, 21, None, 'shop4'))): shop(w, a, b_, y, im, awn=aw, fr='#dedad0' if k == 'seoreung' else None); k and w.sg(k, a, b_, .14, y + 3.3, y + 4.2)
for i in range(6): s = 1.4 + i * 3.35; onew(w, f'm{i + 1}', s, s + (2.3 if i < 3 else 1.9), y + 4.95, y + 8.3)
louv(w, 9.2, 21.3, y + 8.9, y + 11.9)
w.face('cwall', 21.5, 23.4, -1.6, y, y + 10.2); recess(w, 21.5, 23.4, 1.6, y - .4, y + 10.2, 'gran', 'paver')
s0 = 23.4; n = 8; bw = (L - s0) / n; piers(w, [s0 + i * bw for i in range(n + 1)], y, t=.3); w.face('gran', s0, L, 0, y + 3.1, y + 5.35); w.box('gran', s0, L, -.4, .12, y + 5.0, y + 5.4, None, 'fltb')
AW = {'gogo': ('#8a5a4a', '#e0d4c4'), 'nomore': '#c8553a', 'chunji': '#1f5a50', 'paik': '#e0b52a', 'petsalon': '#57b0c0', 'jangheung': ('#eceae2', '#4a8a94'), 'galtoe': '#4a4648'}
for i, k in enumerate(('', 'gogo', 'nomore', 'chunji', 'paik', 'petsalon', 'jangheung', 'galtoe')):
    a, b_ = s0 + i * bw + .3, s0 + (i + 1) * bw - .3; shop(w, a, b_, y, f'shop{i % 5}', awn=AW.get(k), fr={'paik': '#e8c02a', 'galtoe': '#9a5a2c', 'petsalon': '#dfeaea'}.get(k)); k and w.sg(k, a - .25, b_ + .25, .13, y + 3.45, y + 4.55)
recess(w, s0, L, 2.2, y + 5.4, y + 7.8); w.face('inner', s0, L, -2.2, y + 5.4, y + 7.8, None); [w.pic('wina', s0 + .6 + i * 4.2, s0 + 4.3 + i * 4.2, -2.12, y + 5.7, y + 7.3) for i in range(int((L - s0 - 1) // 4.2))]
[(lambda p: cyl('gran', p[0], p[2], y + 5.3, y + 7.85, .42, n=12, cap=False))(w.P(s, -.45, 0)) for s in np.linspace(s0 + .5, L - .5, 6)]; w.face('gran', s0, L, 0, y + 7.8, y + TB); cap(w, s0, L, y + TB, yN); [w.box('gran', s - .35, s + .35, 0, .1, y + 7.8, y + TB, None, 'frl') for s in np.linspace(s0 + .5, L - .5, 6)[1:-1:2]]
for k, a, b_ in (('james', 0, 3.4), ('violin', 9.2, 13.6), ('fur', 13.6, 17.4), ('sarang', 17.4, 22.4), ('tenph', 22.4, 25.2)): w.sg(k, s0 + a, min(L, s0 + b_), .14, y + 7.9, y + 8.7)
for k, a, b_, z in (('bigtree', 11, 17.2, 9.4), ('spia', 17.8, 22.6, 9.35), ('cheonggye', 22.7, 25.2, 9.3)): w.sg(k, s0 + a, min(L, s0 + b_), .16, y + z, y + z + .95)
# ── 입구 E1·E2: 어두운 화강석 들보 + 안쪽 유리벽과 층별 광고판 ──
for e, bd in (('E1', 'bd1'), ('E2', 'bd2')):
    PART[0] = {'E1': '텐즈힐몰 입구(201·202동 사이)', 'E2': '텐즈힐몰 입구(202·203동 사이)'}[e]; w, y = seg(e); L = w.L; w.box('grand', 0, L, -.5, .1, y + 3.1, y + 5.9, None, 'fltbk'); w.sg('mall', L * .3, L * .98, .16, y + 3.75, y + 5.1); recess(w, 0, L, 3.4, y - .3, y + 3.1, 'grand', 'paver'); w.pic('shop4', 0, L, -3.4, y - .2, y + 3.1, 2)
    d = 17 * .357; w.top('paver', 0, L, -d, .1, y + 5.03); w.bot('paint', 0, L, -d, 0, y + 3.1, '#4a4644'); w.face('gwall', 0, L, -d + .05, y + 5.0, y + 10.4); w.box('paint', 0, L, -d - .2, -d + .2, y + 10.3, y + 10.6, '#8d9196'); bd == 'bd1' and w.sg(bd, .3, L - .3, -d + .16, y + 5.4, y + 9.9); bd == 'bd2' and w.sg(bd, .3, L - .3, -d + .16, y + 7.4, y + 10.1); w.rt('gwall', .04, -d, -.3, y + 5, y + 10.2); w.lt('gwall', L - .04, -d, -.3, y + 5, y + 10.2); w.back('gran', 0, L, -d - .25, yN - .3, y + 10.4)
# ── 202동 아래 B: 긴 세로창 23개 ──
PART[0] = '텐즈힐몰 202동 아래'; w, y = seg('B'); L = w.L; TB = 11.7; w.face('gran', 0, L, 0, y + 3.2, y + TB); cap(w, 0, L, y + TB, yN); w.lt('gran', 0, -6.2, 0, y + 3.1, y + TB); w.rt('gran', L, -6.2, 0, y + 3.1, y + TB); n = 10; bw = L / n
recess(w, 0, L, 1.5, y - .3, y + 3.2, 'gran', 'paver'); piers(w, [i * bw for i in range(n + 1)], y, t=.42)
for i in range(n): w.pic(f'shop{(i * 3) % 5}', i * bw + .1, (i + 1) * bw - .1, -1.48, y, y + 3.2, 1)
for i in range(6): p = w.P(43 + i * 1.05, .3, y + 2.75); blob(*p, .22, .26, .22, '#c8302a')
B1 = [('compose', 5), ('kimga', 5), ('ssodo', 3.2), ('haebara', 4.4), ('yeonten', 4), ('theyuk', 4.2), ('gogi', 4.2), ('midam', 3.8), ('tensre', 4), ('kb', 4.6), ('jugwan', 4.2), ('chili', 6)]; t_ = sum(v for _, v in B1); s = 0
for k, v in B1: v = v * L / t_; w.sg(k, s + .15, s + v - .15, .14, y + 3.55, y + 4.55); s += v
WN = ['w0'] * 7 + [f'w{i}' for i in (0, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 18)]; dw = (L - 1.6) / len(WN)
for i, k in enumerate(WN): s = .8 + i * dw; onew(w, k, s + .36, s + dw - .36, y + 5.1, y + 8.55)
for k, a, b_ in (('khchin', 2.4, 8.6), ('salon', 9.6, 14.6), ('yeppeun', 17, 25.8), ('junjae', 26.6, 32), ('gochi', 32.8, 38.6), ('goldline', 39, 43.8), ('sereni', 44, 49.4)): w.sg(k, a, min(L, b_), .16, y + 8.85, y + 9.7)
louv(w, 1.2, 14.6, y + 9.85, y + 12.9); w.sg('mall', L - 11, L - 3.5, .18, y + 10.0, y + 11.5)
# ── 203동 아래 C ──
PART[0] = '텐즈힐몰 203동 아래'; w, y = seg('C'); L = w.L; TB = 10.4; w.face('gran', 0, L, 0, y + 3.2, y + TB); cap(w, 0, L, y + TB, yN); w.lt('gran', 0, -6.2, 0, y + 3.1, y + TB); w.rt('gran', L, -1.2, 0, y + 3.1, y + TB); n = 9; bw = L / n; recess(w, 0, L, 1.3, y - .3, y + 3.2, 'gran', 'paver'); piers(w, [i * bw for i in range(n + 1)], y, t=.42)
for i in range(n): w.pic(('shop3', 'shop4', 'shop0', 'shop1', 'shop2', 'shop3', 'shop0', 'shop1', 'shop4')[i], i * bw + .1, (i + 1) * bw - .1, -1.28, y, y + 3.2); i == 0 and [w.box('paint', a, a + .14, -1.28, -1.2, y, y + 3, '#4fa7ae', 'frl') for a in (.5, 1.8, 3.1, 4.1)]
for k, a, b_, z, h in (('glastar', .3, 4.6, 3.3, .8), ('glasses', .2, 2.8, 4.35, 1.0), ('glapink', 4.4, 6.1, 4.4, .95), ('takeout', 6.6, 8.4, 3.5, .7), ('kkanbu', 8.8, 12.4, 3.4, 1.0), ('superk', 12.8, 17.2, 3.45, .85), ('manwol', 17.4, 22, 3.45, .9), ('cubrock', 22.2, 26, 3.5, .75), ('tang', 26.2, 30, 3.5, .75), ('norang', 30.2, 33.6, 3.4, .8), ('cu', 33.8, 38.6, 3.45, .75), ('dosirak', 38.6, 41.6, 3.45, .75), ('pbanner', 27.2, 30, 4.4, 1.3)): w.sg(k, a, min(b_, L - .1), .14, y + z, y + z + h)
w.sg('yonsei', .8, 9.6, .16, y + 7.5, y + 8.3); onew(w, 'implant', .8, 9.8, y + 5.4, y + 7.3)
for a, b_ in ((11.4, 16), (18.6, 23), (24.4, 28.4), (29.8, 33.4)): w.pic('winb', a, b_, .06, y + 5.5, y + 7.3); w.box('paint', a, b_, 0, .1, y + 5.42, y + 5.5, '#c9cccd')
w.sg('dogology', 13.4, 16.2, .2, y + 7.4, y + 8.9); w.sg('cheonsu', 18.8, 21.2, .2, y + 6.6, y + 7.7); w.sg('livarts', 30.4, 33, .2, y + 6.1, y + 7.5); w.box('paint', 34.6, 41, 0, .1, y + 5.4, y + 7.0, '#e0a02e'); [w.box('paint', 34.9 + i * 1.52, 36.2 + i * 1.52, .1, .13, y + 5.6, y + 6.8, '#f0bf5a', 'f') for i in range(4)]; w.box('paint', 34.2, 41.4, 0, 1.0, y + 7.05, y + 7.15, '#c86a6a'); w.sg('okid', 34.8, 40.8, .16, y + 7.3, y + 8.1)
louv(w, .4, 14.2, y + 8.5, y + 11.7)
def poly(w, P, o, y0, m='paint', col=None):              # 벽에 붙인 도형(바깥에서 본 왼→오른, 위)
    V, T_ = earcut(Polygon(P))
    for a, b_, c in T_:
        q = [V[i] for i in (a, b_, c)]
        if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) < 0: q = [q[0], q[2], q[1]]
        t = TX.get(m, (0, (1, 1)))[1]; tri(m, *[w.P(p[0], o, y0 + p[1]) for p in q], [(p[0] / t[0], -p[1] / t[1]) for p in q], col)
cl = lambda cx, cy, r: Point(cx, cy).buffer(r, 6)
for cx, cy in ((25.4, 8.9), (34.4, 8.95)): g = unary_union([cl(cx - 1.6, cy, .32), cl(cx - .8, cy + .2, .5), cl(cx, cy + .55, .62), cl(cx + .7, cy + .25, .5), cl(cx + 1.6, cy, .34), cl(cx + .3, cy + 1.0, .3)]); [poly(w, q.exterior.coords, .14, y, col='#e9ebed') for q in geoms(g, .1)]
poly(w, geoms(cl(38.6, 9.4, .85).difference(cl(38.9, 9.75, .78)), .1)[0].exterior.coords, .16, y, col='#e0b22e')
for dy, c in ((0, '#7f9a94'), (.35, '#8a97b0'), (.6, '#a9b7b4')): P = [w.P(19 + 13 * t, .14, y + 9.9 + dy - 2.2 * sin(pi * min(1, t * 1.15)) ** 1.2 * .8 + t * .5) for t in np.linspace(0, 1, 14)]; [bar('paint', a, b_, .13, c) for a, b_ in zip(P, P[1:])]
# ── GS 앞 광장 D: 기둥 위 광고판 들보와 떠 있는 돌 다리 ──
PART[0] = '텐즈힐몰 광장(203·204동 사이)'; w, y = seg('D'); L = w.L; w.box('gran', 0, L, -1.0, 0, y + 3.2, y + 6.5, None, 'fltbk')
for s in (.6, 8.4, 16.6, L - .6): p = w.P(s, -.5, 0); cyl('gran', p[0], p[2], y - .5, y + 3.25, .48, n=12, cap=False)
P_ = [(-.5, 8.4), (L * .35, 8.9), (L * .72, 7.7), (L + .4, 7.3)]; Q_ = [(-.5, 10.4), (L * .35, 10.5), (L * .72, 9.6), (L + .4, 9.0)]
for i in range(3):
    (a, h0), (b_, h1), (_, k0), (_, k1) = P_[i], P_[i + 1], Q_[i], Q_[i + 1]; q = lambda o: [w.P(a, o, y + h0), w.P(b_, o, y + h1), w.P(b_, o, y + k1), w.P(a, o, y + k0)]; F, K_ = q(-.2), q(-2.4); quad('gran', *F); quad('gran', *K_[::-1]); quad('gran', K_[0], K_[1], F[1], F[0]); quad('gran', F[3], F[2], K_[2], K_[3])
for s in (.4, L - .6): w.box('gran', s - .5, s + .5, -2.4, -.2, y + 6.4, y + 9.4, None, 'frlk')
for r, (z, row) in enumerate(((5.6, [('garam', 2.0), ('mungu', 3.2), ('jeonpil', 3.2), ('purple', 2.8), ('marble', 3.4), ('gsf', 6.6), ('livart', 4.4)]), (4.72, [('bondo', 2.0), ('hansot', 3.2), ('goeun', 2.0), ('curves', 4.4), ('shb', 6.6), ('salaria', 4.4)]), (3.84, [('daljyu', 2.0), ('yspoon', 5.6), ('seorae', 4.2), ('minthai', 3.4)]))):
    t_ = 25.2; s = .2 if r == 0 else 1.2 if r == 1 else 3.6
    for k, v in row: v = v * L / t_ * .985; w.sg(k, s, min(s + v, L - .05), .06, y + z, y + z + .82, False); s += v
c = Wall(D(346, 774.6), D(WX(774) + 2, 774.6)); c.pic('gwall', .4, 6.6, .05, y, y + 5.2); c.sg('gsin', 1.2, 5.6, .12, y + 2.9, y + 5.0); c.box('paint', .6, 6.4, 0, 1.4, y + 2.7, y + 2.85, '#3a3f44'); c.pic('shop0', 6.9, c.L - .3, .05, y, y + 3.0); c = Wall(D(WX(706) + 2, 705.4), D(346, 705.4)); c.pic('shop4', .4, c.L - .4, .05, y, y + 3.1, 2); c.sg('glory', 4.4, 8.6, .1, y + 3.4, y + 6.0, False)
for px, py in ((322, 730), (322, 742)): f = Wall(D(px, py - 2.4), D(px, py + 2.4)); g_ = YG(*D(px, py)); f.box('paint', 0, f.L, -.12, .0, g_, g_ + 2.3, '#d8582e', 'frltbk'); f.sg('boards', .05, f.L - .05, .03, g_ + .1, g_ + 2.2, False)
# ── 204·205동 아래 E ──
PART[0] = '텐즈힐몰 204·205동 아래'; w, y = seg('E'); L = w.L; TB = 9.4; w.face('gran', 0, L, 0, y + 3.2, y + TB); w.face('lgran2', 0, L, .015, y + 7.4, y + 7.9); cap(w, 0, L, y + TB, yS); w.lt('gran', 0, -1.2, 0, y - .5, y + TB); recess(w, 0, L, 1.2, y - .3, y + 3.2, 'gran', 'paver')
E1 = [('yangeun', 12.5, 2, '#e8b82a', None), ('namsan', 11.5, 4, None, None), ('stella', 5, 1, '#e8b82a', None), ('kyochon', 7.5, 4, None, '#4a4d56'), ('anchef', 5, 4, None, '#3a55a0'), ('', 5, 3, None, '#2f5fc0'), ('icewine', 10, 0, None, None), ('gumbit', 4, 4, None, None), ('', 5, 4, None, None), ('myeongga', 6, 2, None, None), ('kimred', 4.5, 1, None, None), ('ferment', 4, 0, None, None), ('honcham', 6.5, 4, None, None), ('suhyup', 14, 3, None, None)]; t_ = sum(v[1] for v in E1); s = 0; AT = {}
for k, v, im, fr, aw in E1:
    v = v * L / t_; a, b_ = s + .4, s + v - .4; AT[k] = (a, b_); n = max(1, round(v / 5.5)); piers(w, (s,), y, t=.4); w.pic(f'shop{im}', s, s + v, -1.18, y, y + 3.2, n)
    if fr: w.box('paint', a, b_, -1.15, -1.0, y, y + .9, fr, 'ft'); w.box('paint', a, b_, -1.15, -1.0, y + 2.9, y + 3.2, fr, 'fb')
    if aw: q = [w.P(a, 1.5, y + 2.5), w.P(b_, 1.5, y + 2.5), w.P(b_, .02, y + 3.2), w.P(a, .02, y + 3.2)]; quad('paint', *q, None, aw); quad('paint', *q[::-1], None, '#2b2d33'); w.face('paint', a, b_, 1.51, y + 2.25, y + 2.5, None, aw)
    k and w.sg(k, s + .15, s + v - .15, .14, y + 3.4, y + 4.45); s += v
a, b_ = AT['gumbit']; w.sg('l2a', b_ + .7, b_ + 4.4, .16, y + 4.4, y + 5.0); w.sg('l2b', b_ + .6, b_ + 4.6, .16, y + 3.6, y + 4.25); louv(w, a - 3.6, a + 8.6, y + 5.4, y + 9.9); a, b_ = AT['kyochon']; w.sg('mall', a - .5, b_ + .6, .18, y + 6.4, y + 8.0); a, b_ = AT['honcham']; w.sg('fitban', a + .2, b_ - .1, -.2, y + .1, y + 2.4); a, b_ = AT['suhyup']; w.sg('shwin', a, b_, -1.05, y, y + 3.15, False)
S2 = Wall(D(WX(1022), 1022), D(440, 1022)); S2.face('gran', 0, S2.L, 0, y - 1, y + TB); S2.face('lgran2', 0, S2.L, .015, y + 7.4, y + 7.9); cap(S2, 0, S2.L, y + TB, yS); S2.sg('suhyup', .8, 10.6, .12, y + 3.5, y + 4.3); [S2.box('paint', a, a + 1.5, 0, .06, y + .4, y + 3.0, '#5aa8d8', 'frlt') for a in (1.0, 5.0, 7.4, 9.8)]; S2.box('paint', 2.9, 4.4, 0, .08, y, y + 2.7, '#4a4d52', 'frlt'); S2.pic('shop4', 13, 19, .05, y + .5, y + 2.9, 2)
_p = D(WX(1022) + 14, 1034); f = Wall((_p[0], _p[1] - 1), (_p[0], _p[1] + 1)); g_ = YG(*_p); f.box('paint', 0, f.L, -.3, .3, g_, g_ + 6.4, '#e9edf2', 'frltk'); f.sg('shpole', .04, f.L - .04, .33, g_ + .4, g_ + 6.3, False)
# ── 24길 쪽 벽, 북동쪽 유리 계단실, 북서 모서리 둥근 기둥 자리 ──
PART[0] = '텐즈힐몰 북쪽'; y = Y(FL['A']); TN = 11.4; w = Wall(D(*NE_), D(*NW)); g0 = min(Y(float(OUT(*D(*NE_))[0])), y) - 1.2; w.face('gran', 0, w.L, 0, g0, y + TN); w.face('lgran2', 0, w.L, .015, y + 8.8, y + 9.4); cap(w, 0, w.L, y + TN, yN); [w.pic('ribbon', a, a + 5, .05, y + 1.2, y + 2.4, .5) for a in (10, 20, 30)]
w = Wall(D(*NE2), D(*NE_)); w.face('gran', 0, w.L, 0, g0, y + TN); cap(w, 0, w.L, y + TN, yN); w.face('gwall', w.L - 9, w.L - 1.2, .08, g0 + 1.4, y + TN - .5); w.face('gwall', w.L - 15.5, w.L - 11.5, .08, g0 + 1.4, y + TN - 1.4); w.sg('mallw', w.L - 8.8, w.L - 1.4, .14, y + TN - 2.6, y + TN - .7)
arc = D_(*CORN); y1, y2 = y + 8.5, y + 12.2; pts = [np.array(p) for p in arc]; rs = LineString(arc); m = 12; Q_ = [(lambda p: (p.x, p.y))(rs.interpolate(i / m, normalized=True)) for i in range(m + 1)]
SG = [Wall(a, b_) for a, b_ in zip(Q_, Q_[1:])]
for w in SG: w.face('gran', -.02, w.L + .02, .1, y1, y2); w.face('lgran2', 0, w.L, .12, y1 + 1.7, y1 + 2.4); w.back('gran', 0, w.L, -.5, y1, y2); w.top('paint', -.05, w.L + .05, -.5, .14, y2, '#8b8a8e'); w.bot('gran', 0, w.L, -.5, .1, y1)
_rp = Polygon(D_(*CORN, (WX(262) + 13, 262), (326, 250))); V, T_ = earcut(_rp)
for a, b_, c in T_:
    if (V[b_][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b_][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b_, c = c, b_
    tri('lattice', *[V3(V[i], y1 + .3) for i in (a, c, b_)], [(V[i][0] / 6, V[i][1] / 6) for i in (a, c, b_)]); tri('grass', *[V3(V[i], y2 - .5) for i in (a, b_, c)], [(V[i][0] / 9, V[i][1] / 9) for i in (a, b_, c)])
for q in (.25, .62): p = rs.interpolate(q, normalized=True); cyl('gran', X(p.x), Z(p.y), y - .6, y1 + .2, .75, n=16, cap=False)
g = Wall(D(326, 250.2), D(WX(262) + 12, 262.4)); g.face('gwall', 0, g.L, .06, y + 3.6, y1 + .3); g.pic('shop4', 0, g.L, .06, y, y + 3.4, 2); g.box('paint', 0, g.L, 0, .2, y + 3.35, y + 3.65, '#33363a'); g.sg('melamine', g.L * .3, g.L * .98, .14, y + 4.4, y + 7.2); _w = Wall(D(WX(262) + 12, 262.4), D(WX(262), 262.4)); _w.face('gran', 0, _w.L, 0, y - .3, y2); _w = Wall(D(326, 240), D(326, 250.2)); _w.face('gran', 0, _w.L, 0, y - .3, y2)
mg = Wall(Q_[2], Q_[9]); mg.sg('mall', mg.L * .2, mg.L * .8, 1.75, y1 + .9, y1 + 2.6)
# ════ 단지 안 시설 ════
exec(cut('build.py', 'def portal(', "_q = D_(*PARKR)"))
def pend(L, w, y0, h, d, lab, top=1.0):                 # 길 끝에 굴 입구
    a, b_ = np.array(L.coords[-2]), np.array(L.coords[-1]); n = (a - b_) / dist(a, b_); u = np.array((n[1], -n[0])); return portal(tuple(b_ - u * w), tuple(b_ + u * w), y0, h, d, lab, top)
pend(PK, 5.4, -43.4, 3.0, 5, 'pmall', 1.3); pend(P4, 5.8, float(fP4(*P4.coords[-1]).ravel()[0]), 3.0, 5, 'p4', 1.7); pend(DRV, 5.2, -42.2, 3.0, 5, None, 1.2)
# 길 따라 난 벽(가운데 단지 바닥 밑의 주민공동시설): 문·창
q = lambda v, off: (lambda s: (lambda p, r: (p.x + (r.y - p.y) * off, p.y - (r.x - p.x) * off))(GR.line.interpolate(s), GR.line.interpolate(s + 1)))(GR.line.project(Point(D(705, v))))
A_, B_ = q(708, 0), q(676, 0); u = np.array(B_) - A_; u /= np.hypot(*u); nL = np.array((-u[1], u[0])) * -1; wl = Wall(tuple(np.array(A_) + nL * (GE + 13.6)), tuple(np.array(B_) + nL * (GE + 13.6))); yb = Y(RG(690)) + .12
wl.box('gran', 0, wl.L, -.6, .1, yb - .6, yb + 4.0, None, 'frlt'); wl.box('grand', 3.2, 6.4, .1, .4, yb, yb + 3.0, None, 'frlt'); wl.pic('shop4', 3.5, 6.1, .43, yb + .02, yb + 2.5); wl.pic('winb', 8.0, wl.L - .8, .14, yb + 1.0, yb + 2.4); c = wl.P(4.8, .5, 0); k0, k1 = wl.P(2.6, .42, 0), wl.P(7.0, .42, 0); _sign0('comm', (k0[0], k0[2]), (k1[0], k1[2]), yb + 3.1, yb + 3.75, 0)
# 긴 갈색 지붕 건물(단지 가운데 커뮤니티 시설)
y = Y(HC); Q = D_(*COM); H_ = 7.2
for i in range(4):
    w = Wall(Q[(i + 1) % 4], Q[i]); w.face('gran', 0, w.L, 0, y - .5, y + 3.4); w.face('lgran2', 0, w.L, 0, y + 3.4, y + H_); n = max(1, int(w.L // 5.4)); g_ = w.L / n; w.box('paint', -.6, w.L + .6, -.5, .6, y + H_, y + H_ + .4, '#a9adae', 'frltbk')
    for j in range(n): a, b_ = j * g_ + .8, (j + 1) * g_ - .8; w.pic('shop4' if j % 3 != 1 else 'fitg', a, b_, .05, y + .15, y + 2.9); w.pic('winb', a, b_, .05, y + 4.4, y + 6.2); w.box('paint', a, b_, 0, .1, y + 4.3, y + 4.4, '#c9cccd')
    if i == 1: w.box('grand', w.L / 2 - 2.6, w.L / 2 + 2.6, 0, 1.5, y + 3.0, y + 3.9, None, 'frltb'); p, r = w.P(w.L / 2 - 2.2, 1.55, 0), w.P(w.L / 2 + 2.2, 1.55, 0); _sign0('comm', (p[0], p[2]), (r[0], r[2]), y + 3.15, y + 3.78, 0)
o_ = [V3(p, y + H_ + .3) for p in Q]; c0, c1 = [tuple(np.array(V3(((Q[a][0] + Q[b_][0]) / 2, (Q[a][1] + Q[b_][1]) / 2), y + H_ + 2.0)) + np.array((0, 0, s))) for a, b_, s in ((0, 1, 5), (3, 2, -5))]
for a, b_, c, d in ((o_[1], o_[0], c0, None), (o_[3], o_[2], c1, None), (o_[2], o_[1], c0, c1), (o_[0], o_[3], c1, c0)): (tri('brownp', a, b_, c, ((0, 0), (5, 0), (2.5, 2))) if d is None else quad('brownp', a, b_, c, d))
# 녹지 다리(정문길 위)
yt = Y(BRT); dk = D_(*BRG2); wn_, ws_ = Wall(dk[1], dk[0]), Wall(dk[3], dk[2]); ym = Y(float(np.ravel(GR.h(*D(696, 777)))[0]))
for w, sd in ((wn_, 1), (ws_, 0)):
    w.box('gran', 0, w.L, -.4, .15, yt - 1.1, yt + .45, None, 'frltk'); n = round(w.L / 2.4); [w.pic('signglass', i * w.L / n, (i + 1) * w.L / n, 0, yt + .45, yt + 1.5) for i in range(n)]; [w.back('signglass', i * w.L / n, (i + 1) * w.L / n, -.02, yt + .45, yt + 1.5) for i in range(n)]
    c = GR.line.interpolate(GR.line.project(Point(D(697, 763 if sd else 791)))); m = float((np.array((X(c.x), Z(c.y))) - w.a) @ w.u); w.box('paint', m - 5.6, m + 5.6, .15, .3, yt - 1.16, yt - .92, '#e5bb2c'); p, r = w.P(m - 4.4, .2, 0), w.P(m + 4.4, .2, 0); _sign0('p5', (p[0], p[2]), (r[0], r[2]), yt - .9, yt + .42, 0)
a = [V3(p, yt - .02) for p in dk]; quad('grass', a[3], a[2], a[1], a[0]); b_ = [V3(p, yt - 1.1) for p in dk]; quad('conc', *b_)
for off, sg_ in ((GE + .2, -1), (-GE - .2, 1)):
    P = [q(v, 0) for v in (761, 777, 793)]; r = [(lambda s: (lambda p, t: (p.x + (t.y - p.y) * off, p.y - (t.x - p.x) * off))(GR.line.interpolate(s), GR.line.interpolate(s + 1)))(GR.line.project(Point(D(697, v)))) for v in (762, 792)]; r = r if sg_ > 0 else r[::-1]; w = Wall(*(r if (lambda t: float(t.n @ (np.array((X(D(697, 777)[0]), Z(D(697, 777)[1]))) - t.a)) > 0)(Wall(*r)) else r[::-1])); w.face('gran', 0, w.L, 0, ym - .4, yt - 1.0)
    if D(697, 777)[0] < X(0) * 0 + (r[0][0] + r[1][0]) / 2: w.face('paint', 1.2, w.L - 1.2, .05, ym - .1, yt - 1.15, None, '#15171a'); w.box('paint', 1.0, w.L - 1.0, 0, .3, yt - 1.35, yt - 1.15, '#e5bb2c')
for x_ in np.linspace(660, 732, 9): [blob(*V3(D(x_, z_), yt + .35), 1.0, .6, 1.0, R0.choice(['#5f8a3c', '#4f7a38'])) for z_ in (767, 787)]
exec(cut('build.py', 'def srail(', "srail((1688")); srail((692, 712), (676, 750), 5.6, RG(716), BRT); srail((775, 507), (749, 498), 5.2, RG(494), DK - .4); srail((346, 734), (392, 734), 9.6, FL['D'], YS)
exec(cut('build.py', 'def loop(', 'for k, (g, h) in TEN'))
for k, (g, h) in COURT.items():
    q_ = list(g.exterior.coords)[:4]; c = np.mean(q_, axis=0); y = Y(h) + .03; loop([tuple(c + (np.array(p) - c) * .8) for p in q_], y); a, b_ = [(np.array(q_[i]) + np.array(q_[i + 1])) / 2 for i in (0, 2)]; bar('paint', V3(c + (a - c) * .8, y), V3(c + (b_ - c) * .8, y), .07, '#f1f2ee'); fence(along(LineString([*q_, q_[0]]), 5), 'wire', 3.2, '#3f6a50', None, .09)
slide(*D(520, 742), .3); swing(*D(496, 728), .2); slide(*D(548, 936), .4); swing(*D(580, 926), 0); slide(*D(724, 502), .2); slide(*D(792, 604), 1.3); swing(*D(790, 646), 1.3); slide(*D(738, 940), 1.2); swing(*D(720, 962), 0); slide(*D(714, 1130), 1.4)
f = Fr(*D(706, 498), .3); y = YG(*D(706, 498)); blob(*f(0, 0, y + 1.0), 1.5, .9, .8, '#3f7fd0'); blob(*f(1.7, 0, y + 1.1), .7, .7, .6, '#3f7fd0'); [cyl('paint', *f(a, b_, 0)[::2], y, y + .9, .22, n=7, col='#3a74c0', cap=False) for a in (-.9, .9) for b_ in (-.4, .4)]
for px, py, r in ((646, 696, 1.5), (657, 704, 1.2), (652, 694, 1.0), (660, 698, .8)): blob(*V3(D(px, py), YG(*D(px, py)) + r * .4), r, r * .7, r, '#a39d92')
exec(cut('build.py', 'def pavil(', 'pavil(1572')); pavil(588, 536); pavil(546, 552); pavil(462, 742); pavil(382, 398); pavil(474, 828); pavil(398, 1040)
exec(cut('build.py', 'def bench(', 'def snap('))
for px, py in ((544, 562), (556, 574)): f = Fr(*D(px, py)); y = YG(*D(px, py)); cyl('paint', *f(0, 0, 0)[::2], y, y + 2.3, .04, n=6, col='#8a8d90', cap=False); [tri('paint', f(1.5 * cos(t), 1.5 * sin(t), y + 2.0), f(1.5 * cos(t + pi / 3), 1.5 * sin(t + pi / 3), y + 2.0), f(0, 0, y + 2.6), ((0, 0),) * 3, '#c8402e') for t in np.arange(0, 2 * pi, pi / 3)]; [tri('paint', f(1.5 * cos(t + pi / 3), 1.5 * sin(t + pi / 3), y + 2.0), f(1.5 * cos(t), 1.5 * sin(t), y + 2.0), f(0, 0, y + 2.6), ((0, 0),) * 3, '#8a2a1e') for t in np.arange(0, 2 * pi, pi / 3)]; cyl('paint', *f(0, 0, 0)[::2], y + .6, y + .7, .6, n=10, col='#d9dad6')
def recyc_(px, py, ang): exec(cut('build.py', 'def recyc(', 'recyc(1022').replace('c_ = snap(px, py, 5)', 'c_ = D(px, py)'), globals()); recyc(px, py, ang)
recyc_(478, 1024, pi / 2); recyc_(612, 1010, 0); recyc_(744, 890, 0); recyc_(822, 512, .3); recyc_(462, 484, pi / 2)
def post(k, px, py, a=0, h=2.2, w_=.75): c = D(px, py); f = Fr(*c, a); y = YG(*c); box3('paint', f, -w_ / 2, w_ / 2, -.12, .12, y - .1, y + h, '#5b6470', 'nsewt'); [(lambda p, r: _sign0(k, (p[0], p[2]), (r[0], r[2]), y + .1, y + h - .02, 0))(f(-s * w_ / 2, s * .13, 0), f(s * w_ / 2, s * .13, 0)) for s in (1, -1)]
post('pst', 768, 528, .4); post('p13', 662, 988); post('dir', 700, 1192); post('dir', 838, 420, .3); c = D(566, 306); f = Fr(*c, -.4); y = YG(*c); [cyl('paint', *f(a, 0, 0)[::2], y, y + 2.6, .06, n=6, col='#8a8f94', cap=False) for a in (-.6, .6)]; box3('paint', f, -1.1, 1.1, -.1, .1, y + 1.6, y + 3.2, '#d9dcdd', 'nsewtb'); [(lambda p, r: _sign0('pside', (p[0], p[2]), (r[0], r[2]), y + 1.62, y + 3.18, 0))(f(-s * 1.08, s * .12, 0), f(s * 1.08, s * .12, 0)) for s in (1, -1)]
# 차단기, 게시판, 상가 앞 난간·화단은 게임 보도 위라 만들지 않는다
c = GR.line.interpolate(GR.line.project(Point(D(680, 1140))))
for px, py, a in ((835, 492, 1.57), (850, 492, 1.57), (878, 492, 1.57), (716, 1066, 0), (742, 1068, pi), (718, 1186, 1.57), (718, 1206, 1.57), (620, 372, .2), (374, 1156, 1.57), (398, 1158, 1.57), (430, 1160, 1.57)): car(*D(px, py), a)
# ── 나무 ──
av = unary_union([foot(k, 'base').buffer(4.5) for k in PL if k != '정문2'] + [g.buffer(b_) for g, b_ in ((COMG, 4), (NURG, 5), (GUG, 9), (CHG, 12))] + [EAST(5).intersection(BX(780, 940, 505, 1090)), Point(D(684, 1186)).buffer(25), Point(D(815, 410)).buffer(24)] + [r[1].buffer(1.6) for r in REG if r[0] in ('drive', 'stair', 'path', 'play', 'court', 'front', 'walk', 'lot', 'plaza', 'terr', 'pod')] + [BRGG.buffer(1), GR.line.buffer(GE + 2), wl and LineString([tuple(np.array(A_) + nL * (GE + 9)), tuple(np.array(B_) + nL * (GE + 9))]).buffer(6)]); T = []
exec(cut('build.py', 'def plant(', 'av0 = av'))
I = SITE.buffer(-2.6); K_ = ['round', 'round', 'pine', 'pine', 'ginkgo', 'ginkgo', 'maple']; edge = LineString(D_(NE_, *CORN[:1], *WL)).buffer(9)
plant(YARDN.intersection(edge).buffer(-1.5), 26, ['pine', 'pine', 'round'], 8, (.6, .85)); plant(YARDS.intersection(edge).buffer(-1.5), 14, ['pine', 'round', 'round'], 8, (.6, .85)); plant(YARDN.buffer(-3), 22, K_, 11, (.6, .85)); plant(YARDS.buffer(-3), 12, K_, 11, (.6, .85)); plant(I.intersection(BX(500, 700, 700, 800)), 34, ['pine', 'round', 'pine', 'maple', 'ginkgo'], 8.5, (.75, 1.05)); plant(I.intersection(LGD.buffer(6)), 9, ['pine'], 9, (.9, 1.15)); plant(I.intersection(BLK['w']), 104, K_, 10.5, (.65, 1.0)); plant(I.intersection(BLK['e']), 74, K_, 10.5, (.65, 1.0))
for i in range(170):
    p = (R0.uniform(*b0[::2]), R0.uniform(*b0[1::2]))
    if shapely.contains_xy(I.difference(av), *p): [bush(p[0] + R0.uniform(-2.4, 2.4), p[1] + R0.uniform(-2.4, 2.4), R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 4 == 0 else '#5f8a3c'])) for _ in range(3)]
for (L_1, f_), wd in PATHS:
    for k in range(1, int(L_1.length // 34) + 1): p, r = L_1.interpolate(k * 34 - 12), L_1.interpolate(k * 34 - 11); n = np.array((-(r.y - p.y), r.x - p.x)); c = np.array((p.x, p.y)) + n * (wd / 2 + 1.6); shapely.contains_xy(I, *c) and not av.buffer(-1.8).contains(Point(c)) and lamp(*c)
# ── 212~214동 GLB에 이미 있는 간판 위에 사진에서 읽은 간판을 덧댄다(마장로19길 쪽) ──
OS = json.load(open(os.path.join(HERE2, 'osign.json')))
for k, key in {'212/Shop1F_Sign_0': 'tenjung', '212/Shop1F_Sign_1': 'hayan', '212/Shop2F_Sign_0': 'bongju', '213/Sign_7Eleven': 'seven', '213/Sign_ChaNail': 'chanail', '213/Sign_WooriRE': 'gaon', '214/Sign_MG_Bank': 'mg', '214/Sign_AcademyLounge': 'acad', '214/Sign_Caffeine': 'caffeine', '214/Sign_BostonPizza': 'boston', '214/Sign_HaneulRE': 'haneul', '214/Sign_BeautyDay': 'beauty', '214/Sign_WooriRE': 'woori', '214/Shop1F_Glass_3': 'kimchi'}.items():
    d = k[:3]; PART[0] = f'{d}동 상가(마장로19길)'; x0, z0, x1, z1, lo, hi = OS[k]; P_2 = [(PL[d][0] + S * SC[d] * a, PL[d][1] + S * SC[d] * b_) for a, b_ in (turn(p, ROT[d]) for p in ((x0, z0), (x1, z1)))]; w = Wall(*P_2); yb = Y(BASE0[d]); v = btex.b.SIGNS[key]; h = (hi - lo) * SC[d]; m = yb + (lo + hi) / 2 * SC[d]
    if 'Glass' in k: m = yb + 3.65 * SC[d]; h = .75
    b_ = max(w.L, h * v[0] / v[1] * .9); q0 = (w.L - b_) / 2; w.box('paint', q0 - .03, w.L - q0 + .03, .02, .15, m - h / 2 - .05, m + h / 2 + .05, '#2b2d30', 'frltb'); w.sg(key, q0, w.L - q0, .17, m - h / 2, m + h / 2, False)
save(os.path.join(OUTD, 'danji.glb'), 'Tenshill2'); G.clear()
exec(open(os.path.join(HERE2, 'bldg.py'), encoding='utf8').read())
# ── 간판 모음 ──
exec(cut('build.py', 'SLOT = {}').replace("'TenshillSigns'", "'Tenshill2Signs'").replace("os.path.join(HERE, 'shop_slots.json')", "os.path.join(HERE2, 'shop_slots.json')"))
