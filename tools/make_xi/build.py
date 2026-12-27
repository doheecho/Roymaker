# 금호센트럴자이·하이리버 2단지 블록 만들기 — python3 build.py 출력폴더
#   base.glb(땅·옹벽·담·나무) 와 상가 GLB(앞벽 + 간판)를 만든다. 기존 동 모델은 merge.mjs가 base.glb에 합친다
from kit import *; import tex
from place import PL, foot
from shapely.ops import substring
_t, _c, CELL2 = tex.textures(); TX.update(_t); CELL.update(_c)
OUT = sys.argv[1]; YD = Y(D); BLK = '#2a2a2d'
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
# ════ 땅과 옹벽 ════
WM = dict(gate='lstone', gatewalk='lstone', dk1='lstone', dk2='lstone', deck='gstone', free='gstone', house='lstone', jlot='lstone')
def ground():
    for n, g, f, m in REG:
        t = TX[m][1]; flat = n in ('deck', 'lane', 'dk1', 'dk2', 'plant', 'house', 'jlot', 'play0', 'play1', 'pin')
        for q_ in ([g] if flat else cells(g, 4 if n in ('free', 'rampw', 'wgate', 'sgate', 'ggate') else 8)):
            V, T = earcut(q_)
            for a, b, c in T:
                P = [V[i] for i in (a, b, c)]
                if (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0]) > 0: P = [P[0], P[2], P[1]]
                Q = [(X(x), Y(f(x, z)), Z(z)) for x, z in P]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
        for ri, ring in enumerate([g.exterior, *g.interiors]):
            P = list(ring.coords); ccw = Polygon(P).exterior.is_ccw; P = P[::-1] if (ccw if ri == 0 else not ccw) else P; P = P[::-1]; run = 0
            for a, b in zip(P, P[1:]):                   # 진행 왼쪽(화면)이 안
                L = hypot(b[0] - a[0], b[1] - a[1])
                if L < .03: continue
                k = max(1, ceil(L / 3)); nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
                if g.buffer(.01).contains(Point((a[0] + b[0]) / 2 + nx * .06, (a[1] + b[1]) / 2 + nz * .06)): nx, nz = -nx, -nz
                for i in range(k):
                    p, r = [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in (i, i + 1)]; e = .12; m0 = lambda s: (s[0] + nx * e + ((p[0] + r[0]) / 2 - s[0]) * .05, s[1] + nz * e + ((p[1] + r[1]) / 2 - s[1]) * .05)
                    h1 = [f(*p), f(*r)]; out = not SITE.contains(Point(m0(p))) or not SITE.contains(Point(m0(r))); h2 = [edge_h(*m0(s)) - .6 for s in (p, r)] if out else [gh(*m0(s)) for s in (p, r)]
                    d = max(h1[0] - h2[0], h1[1] - h2[1]); w = L / k / S; u0 = run; run += w
                    if out:                                # 둘레 보도가 안쪽 바닥보다 높으면 안쪽을 보는 턱벽
                        h3 = [edge_h(*s) for s in (p, r)]
                        if max(h3[0] - h1[0], h3[1] - h1[1]) > .06:
                            t = TX['lstone'][1]; A, B_, ha, hb = (r, p, 1, 0) if nx * (r[1] - p[1]) - nz * (r[0] - p[0]) < 0 else (p, r, 0, 1); quad('lstone', V3(A, Y(h1[ha] - .3)), V3(B_, Y(h1[hb] - .3)), V3(B_, Y(max(h3[hb], h1[hb]))), V3(A, Y(max(h3[ha], h1[ha]))))
                    if d < .04: continue
                    m2 = 'curb' if d < 1.1 else 'aptb' if n == 'deck' and Point(p).distance(GR) < 17 and p[0] > R_(1340, 0)[0] else 'rib' if n == 'free' and Point(p).distance(GR) < 16 else WM.get(n, 'lstone'); t = TX[m2][1]; lo = [Y(min(h1[j], h2[j]) - .3) for j in (0, 1)]; hi = [Y(v) for v in h1]; top = YD if m2 == 'aptb' else 0
                    A, B_ = (p, r); vv = lambda y: (top - y) / t[1]
                    if nx * (r[1] - p[1]) - nz * (r[0] - p[0]) > 0: A, B_, lo, hi, uu = r, p, lo[::-1], hi[::-1], (-(u0 + w) / t[0], -u0 / t[0])
                    else: uu = (u0 / t[0], (u0 + w) / t[0])
                    quad(m2, V3(A, lo[0]), V3(B_, lo[1]), V3(B_, hi[1]), V3(A, hi[0]), ((uu[0], vv(lo[0])), (uu[1], vv(lo[1])), (uu[1], vv(hi[1])), (uu[0], vv(hi[0]))))
ground()
# ════ 담·난간 ════
def along(line, st):                                    # 선을 st(raw)마다 나눈 점
    n = max(1, round(line.length / st)); return [(lambda p: (p.x, p.y))(line.interpolate(i / n, normalized=True)) for i in range(n + 1)]
def fence(P, m, h, col, post=.09, base=0, bm='conc', every=1, yf=gh, ph=.08):
    u = 0
    for i, (a, b) in enumerate(zip(P, P[1:])):
        ya, yb = Y(yf(*a)), Y(yf(*b)); w = hypot(b[0] - a[0], b[1] - a[1]) / S
        if base:
            f = Fr(*a, -atan2(b[1] - a[1], b[0] - a[0]))
            for s in (-.13, .13): q_ = [f(0, s, ya - .3), f(w, s, yb - .3), f(w, s, yb + base), f(0, s, ya + base)]; quad(bm, *(q_ if s > 0 else [q_[1], q_[0], q_[3], q_[2]]))
            quad('curb', f(0, .16, ya + base), f(w, .16, yb + base), f(w, -.16, yb + base), f(0, -.16, ya + base))
        t = TX[m][1]; q_ = [V3(a, ya + base), V3(b, yb + base), V3(b, yb + base + h), V3(a, ya + base + h)]; uv = ((u / t[0], h / t[1]), ((u + w) / t[0], h / t[1]), ((u + w) / t[0], 0), (u / t[0], 0)); uv = ((uv[0][0], 1), (uv[1][0], 1), (uv[1][0], 0), (uv[0][0], 0)) if m in MASK else uv
        quad(m, *q_, uv)
        if m not in MASK: quad(m, q_[1], q_[0], q_[3], q_[2], (uv[1], uv[0], uv[3], uv[2]))
        u += w
        if i % every == 0: bar('paint', V3(a, ya), V3(a, ya + base + h + ph), post, col)
def pier(p, w, h, m='gstone', y=None):
    y = Y(gh(*p)) if y is None else y; f = Fr(*p); box3(m, f, -w / 2, w / 2, -w / 2, w / 2, y - .4, y + h, faces='nsew'); box3('paint', f, -w / 2 - .06, w / 2 + .06, -w / 2 - .06, w / 2 + .06, y + h, y + h + .12, '#8b8783')
IN = SITE.buffer(-.55, join_style=2).exterior
pj = lambda px, py: IN.project(Point(R_(px, py)))
def sub(a, b):                                          # 둘레선에서 a→b(px) 짧은 쪽
    s, e = pj(*a), pj(*b); l = substring(IN, min(s, e), max(s, e))
    if l.length > IN.length / 2: k = [substring(IN, max(s, e), IN.length), substring(IN, 0, min(s, e))]; l = LineString([*k[0].coords, *k[1].coords])
    return l if Point(l.coords[0]).distance(Point(R_(*a))) < Point(l.coords[-1]).distance(Point(R_(*a))) else LineString(l.coords[::-1])
W18 = [((668, 650), (893, 790)), ((911, 790), (1210, 828)), ((1234, 838), (1276, 868))]   # 나무판 담(무수막18길)
for a, b in W18: fence(along(sub(a, b), 3.6), 'wood', 1.9, '#4e6173', .13)
fence(along(sub((1276, 868), (1296, 968)), 4), 'gfence', 1.7, '#5d9a50', .07)
wl = sub((1300, 1004), (1172, 1408)); fence(along(wl, 3.4), 'fence', 1.0, '#4a4340', .05, base=.75, bm='lstone')   # 하이리버 서쪽 담
for p in along(wl, 19): pier(p, .62, 2.05)
def rim(g, keep, h=1.1):                                 # 데크 가장자리 난간: 바깥이 1.6 넘게 낮은 변만
    P = along(LineString(g.exterior.coords), 3.2); run = []; hh = gh(*g.representative_point().coords[0])
    for a, b in zip(P, P[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); L = hypot(b[0] - a[0], b[1] - a[1]); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L); n = n if not g.contains(Point(m[0] + n[0], m[1] + n[1])) else (-n[0], -n[1]); o = (m[0] + n[0] * 1.6, m[1] + n[1] * 1.6)
        low = (gh(*o) if SITE.contains(Point(o)) else edge_h(*o)) < hh - 1.6
        if low and keep(m):
            i = lambda s: (s[0] - n[0] * .5, s[1] - n[1] * .5); fence([i(a), i(b)], 'rail', h, BLK, .05, base=.3, bm='gstone', yf=lambda x, z: hh)
for n, g, *_ in REG:
    if n in ('deck', 'dk1', 'dk2'): rim(g, lambda m: True)
# ════ 정문(블록 남동쪽) ════
_d = next(d for d in np.arange(0, 40, .5) if SITE.contains(GR.interpolate(d)) and SITE.exterior.distance(GR.interpolate(d)) > 3.5); gx, gz = GR.interpolate(_d).x, GR.interpolate(_d).y; g2 = GR.interpolate(_d + 6); ga = atan2(g2.y - gz, g2.x - gx); gf = Fr(gx, gz, -ga); yg = Y(gate_h(gx, gz)); hw = 12.4 / S      # a = 안쪽, b = 진행 오른쪽(북)
for s in (1, -1): box3('bstone', gf, -.6, .9, s * hw - .7, s * hw + .7, yg - .5, yg + 5.4)
box3('bstone', gf, -.9, 1.3, -hw - .7, hw + 3.2, yg + 5.0, yg + 6.7, faces='nsewt'); box3('paint', gf, -.7, 5.2, -hw, hw, yg + 4.75, yg + 5.0, '#3a3a3d', 'nsewtb')
for i in range(9): b = -hw + 1 + i * (2 * hw - 2) / 8; box3('paint', gf, -.5, 5, b - .06, b + .06, yg + 4.66, yg + 4.76, '#8b8d90', 'nsewb')
box3('paint', gf, 5.4, 7.2, -.6, .6, yg, yg + .2, '#c9c6bc'); box3('paint', gf, 5.7, 6.0, -.18, .18, yg, yg + 1.1, '#d9dadb')
for s in (1, -1): bar('paint', gf(5.85, 0, yg + 1), gf(5.85, s * 4.4, yg + 1), .1, '#e9e6dd')
box3('paint', gf, 1.2, 1.5, hw - 3.0, hw + .2, yg, yg + 2.9, BLK); box3('front', gf, 1.0, 1.2, hw - 2.8, hw, yg + .1, yg + 2.7, faces='w')       # 보행자 유리문
# 안길 끝: 지하주차장 문
e = GR.length; pe = GR.interpolate(e - .2); pf = Fr(pe.x, pe.y, -ga); ye = Y(gate_h(pe.x, pe.y)); yt = Y(gh(pe.x + cos(ga) * 6, pe.y + sin(ga) * 6)); yt = max(yt, ye + 6.2)
box3('gstone', pf, -.4, .6, -7.8, 7.8, ye - .4, yt, faces='nsewt'); box3('paint', pf, -.46, .1, -4.4, 4.4, ye + .02, ye + 3.5, '#101113', 'w'); box3('bstone', pf, -.9, .2, -4.9, 4.9, ye + 3.5, ye + 4.5)
q0 = pf(-.45, 4.9, ye + 4.75); q1 = pf(-.45, -4.9, ye + 4.75); q_ = [pf(-.46, -4.9, ye + 4.7), pf(-.46, 4.9, ye + 4.7), pf(-.46, 4.9, min(yt, ye + 6.3)), pf(-.46, -4.9, min(yt, ye + 6.3))]; quad('mural', q_[0], q_[1], q_[2], q_[3], ((0, 1), (1, 1), (1, 0), (0, 0)))
# 104동 아래 주차장 문(안길 북쪽 벽)
gd = min((p for p in along(LineString([p for p in DECK.exterior.coords]), .5) if p[1] > 340 and Point(p).distance(GR) < 20), key=lambda p: abs(p[0] - R_(1440, 0)[0])); GD = Fr(*gd, -ga); yd = Y(GH)
box3('paint', GD, -4.4, 4.4, -.6, .14, yd, yd + 3.0, '#121315', 's'); box3('bstone', GD, -4.9, 4.9, -.2, .9, yd + 3.0, yd + 3.9); box3('paint', GD, -.2, .2, 0, .3, yd, yd + 3, '#e0b83a', 'nsew')
# ════ 하이리버 동쪽: 데크 옆면 기둥·띠와 주차장 문 ════
de = [p for p in along(LineString(unary_union([DK1, DK2]).buffer(.01).exterior.coords), 1.5)]
def outn(p, q_): L = hypot(q_[0] - p[0], q_[1] - p[1]); return ((q_[1] - p[1]) / L, -(q_[0] - p[0]) / L)
DU = unary_union([DK1, DK2]).buffer(.02); acc = 9
for a, b in zip(de, de[1:]):
    n = outn(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = n if not DU.contains(Point(m[0] + n[0] * .5, m[1] + n[1] * .5)) else (-n[0], -n[1]); acc += 1.5
    if m[0] < R_(1350, 0)[0] + (m[1] - 400) * -.25 or PIN.buffer(1.5).contains(Point(m)) or RAMPW.distance(Point(m)) < 5: continue
    if os.environ.get('DBG') and int(acc * 2) % 6 == 0: print([round(v) for v in m], round(H1, 1), round(gh(m[0] + n[0] * .8, m[1] + n[1] * .8), 1), matat(m[0] + n[0] * .8, m[1] + n[1] * .8))
    hi = Y(H1 if m[1] < R_(0, 1226)[1] else H2); lo = Y(gh(m[0] + n[0] * .8, m[1] + n[1] * .8))
    if hi - lo < 2: continue
    o = lambda p, d: (p[0] + n[0] * d, p[1] + n[1] * d); A, B_ = (a, b) if (b[0] - a[0]) * n[1] - (b[1] - a[1]) * n[0] > 0 else (b, a)
    def strip(m_, d, y0, y1, col=None): quad(m_, V3(o(A, d), y0), V3(o(B_, d), y0), V3(o(B_, d), y1), V3(o(A, d), y1), None, col)
    strip('lstone', .5, hi - 1.35, hi + .3); quad('paint', V3(o(A, .5), hi - 1.35), V3(o(A, 0), hi - 1.35), V3(o(B_, 0), hi - 1.35), V3(o(B_, .5), hi - 1.35), None, '#5d5b58')
    if hi - lo > 4: strip('paint', .06, max(lo, hi - 7.5), hi - 1.35, '#4b4947')
    if hi - lo > 6: strip('paint', .4, hi - 4.7, hi - 4.2, '#a7a49e')
    if acc >= 9: acc = 0; f = Fr(*o(a, .45), -atan2(b[1] - a[1], b[0] - a[0])); box3('gstone', f, -.45, .45, -.35, .35, lo - .3, hi + .7); box3('paint', f, -.1, .1, -.38, .38, lo, hi + .6, '#b9b6b0', 'ns')
pc = (PE0.x + PN[0] * 9, PE0.y + PN[1] * 9); pa = atan2(PN[1], PN[0]); PF = Fr(*pc, -pa); yp = Y(PH)
box3('bstone', PF, -.2, 3.2, -5.6, 5.6, yp - .3, Y(H1) + .6); box3('paint', PF, -.28, .1, -3.7, 3.7, yp + .02, yp + 2.9, '#121315', 'w')
for b in (-4.6, -2.2, 1.2, 3.4): box3('paint', PF, -.27, .1, b, b + .7, yp + 3.8, Y(H1) + .3, '#0d0e10', 'w')
box3('paint', PF, -2.2, -1.9, -.2, .2, yp, yp + 1.2, '#d9dadb'); [bar('paint', PF(-2.05, 0, yp + 1.05), PF(-2.05, s * 3.2, yp + 1.05), .1, '#e9d9b0') for s in (1, -1)]
# 하이리버·자이 쪽문
def wicket(px, py, w=2.6, roof='#7d6a5a', col='#4a4340', ang=None, mat='gstone', arch=False):
    p = R_(px, py); s = IN.project(Point(p)); a = IN.interpolate(s); b = IN.interpolate(s + 1); f = Fr(a.x, a.y, -atan2(b.y - a.y, b.x - a.x)); y = Y(gh(a.x, a.y)) + .02
    for i in (-1, 1): box3(mat, f, i * (w / 2 + .3) - .3, i * (w / 2 + .3) + .3, -.3, .3, y - .3, y + 2.5)
    if arch: box3('paint', f, -w / 2, w / 2, -.05, .05, y, y + 1.9, '#8a6a30'); [box3('paint', f, -w / 2 + .15 + i * .3, -w / 2 + .3 + i * .3, -.07, .07, y + .2, y + 1.7, '#2f2a22') for i in range(int(w / .3))]
    else: box3('front', f, -w / 2, w / 2, -.05, .05, y, y + 2.3); box3('paint', f, -w / 2 - .7, w / 2 + .7, -.9, .9, y + 2.55, y + 2.68, roof)
    return f, y
WGF = wicket(1301, 987); wicket(1222, 832, 2.4, BLK, BLK, mat='bstone'); wicket(902, 790, 2.6, arch=True)
# ════ 금옥소공원·주민센터 마당 ════
def drape(P, w, m, dy=.09):
    l = LineString(P); Q = along(l, 1.4); t = TX[m][1]; u = 0
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        L = hypot(b[0] - a[0], b[1] - a[1]); 
        def nn(j): a_, b_ = Q[max(0, j - 1)], Q[min(len(Q) - 1, j + 1)]; k = hypot(b_[0] - a_[0], b_[1] - a_[1]); return ((b_[1] - a_[1]) / k * w / 2, -(b_[0] - a_[0]) / k * w / 2)
        n0, n1 = nn(i), nn(i + 1); c = [(a[0] - n0[0], a[1] - n0[1]), (b[0] - n1[0], b[1] - n1[1]), (b[0] + n1[0], b[1] + n1[1]), (a[0] + n0[0], a[1] + n0[1])]; q_ = [V3(p, max(Y(gh(*p)), Y(gh(*((a, b, b, a)[k])))) + dy) for k, p in enumerate(c)]; quad(m, *q_, ((u / t[0], 0), ((u + L / S) / t[0], 0), ((u + L / S) / t[0], w / S / t[1]), (u / t[0], w / S / t[1]))); u += L / S
PATH = P_((664, 366), (672, 392), (700, 430), (722, 470), (708, 508)); drape(PATH, 4.6, 'yblock'); drape(P_((768, 384), (748, 400), (712, 432)), 3.6, 'yblock'); drape(P_((680, 418), (648, 430), (628, 452)), 3.4, 'yblock')
_rust = sub((622, 382), (570, 428)); fence(along(_rust, 3.2), 'fence', 1.15, '#a5563a', .12, base=.35, bm='conc')
for m in list(G):
    pass
fence(along(sub((690, 345), (838, 412)), 4), 'fence', 1.0, '#6b5a48', .1)
def bench(px, py, ang=0): f = Fr(*R_(px, py), ang); y = Y(gh(*R_(px, py))); box3('paint', f, -.9, .9, -.22, .22, y + .4, y + .48, '#a5673c'); [box3('paint', f, a - .05, a + .05, -.2, .2, y, y + .4, '#3b3b3d') for a in (-.7, .7)]; box3('paint', f, -.9, .9, -.26, -.2, y + .6, y + .85, '#a5673c')
for b in ((690, 412, .9), (735, 462, .3), (712, 486, 1.2)): bench(*b)
jf = Fr(*R_(618, 493), radians(-46.5)); yl = Y(LOT)
for i, (a, c_) in enumerate(((5.5, '#2c3a8c'), (8.2, '#eceef0'), (10.9, None))): p = jf(a, 10.2, 0); q0 = [jf(a + s * 1.25, b, yl + .035) for s, b in ((-1, 12.7), (1, 12.7), (1, 7.7), (-1, 7.7))]; quad('park', *q0, ((0, 0), (1, 0), (1, 1), (0, 1))); c_ and car(p[0] * S + OX, p[2] * S + OZ, atan2(jf(0, 1, 0)[2] - jf(0, 0, 0)[2], jf(0, 1, 0)[0] - jf(0, 0, 0)[0]), c_)
# ════ 단지 안: 놀이터·찻길 표시·가로등·차 ════
slide(*R_(1192, 594), .3); swing(*R_(1172, 618), .2)
for k, (x, y, a) in enumerate(((1520, 921, 0), (1390, 862, 0))): p = R_(x, y)
def hump(d, w=16.0): p = GR.interpolate(d); f = Fr(p.x, p.y, -ga); y = Y(gate_h(p.x, p.y)); h = w / 2 / S; quad('hump', f(-1.2, h, y + .04), f(-1.2, -h, y + .04), f(1.2, -h, y + .04), f(1.2, h, y + .04), ((0, 0), (1.6, 0), (1.6, 1), (0, 1)))
hump(34); hump(78)
def flat(P, col, dy=.045): Q = [V3(p, Y(gate_h(*p)) + dy) for p in P]; quad('paint', *Q, None, col)
for i in range(18):
    a, b = [GR.interpolate(18 + i * 5.4 + t) for t in (0, 2.8)]; n = (-sin(ga) * .16, cos(ga) * .16)
    if b.distance(Point(GR.coords[-1])) > 6: flat([(a.x + n[0], a.y + n[1]), (a.x - n[0], a.y - n[1]), (b.x - n[0], b.y - n[1]), (b.x + n[0], b.y + n[1])], '#e0b73c')
for x, y in ((1540, 912), (1440, 868), (1010, 505), (1130, 560), (1260, 610), (880, 480), (1420, 640), (960, 726), (1130, 762), (1340, 950), (1420, 1180), (1290, 1200), (1370, 1260), (1215, 1390)): lamp(*R_(x, y))
for x, y, a in ((1352, 640, .3), (1330, 700, 1.2), (960, 500, .25)): car(*R_(x, y), a)
p = GR.interpolate(60); car(p.x + sin(ga) * -5.4, p.y + cos(ga) * 5.4, ga, '#e3b91f'); p = GR.interpolate(26); car(p.x - sin(ga) * 3.6, p.y + cos(ga) * 3.6, ga, '#25272a')
# ════ 나무(적당히) ════
bl = unary_union([foot(k).buffer(5) for k in PL]); hard = unary_union([bl, GATEWALK.buffer(2.5), PIN.buffer(3), RAMPW.buffer(6), WG.buffer(4), SG.buffer(4), GG.buffer(3), LANE.buffer(4.4), PLAY0.buffer(3), PLAY1.buffer(3), LineString(PATH).buffer(4.5), JLOT.buffer(1), HLOT.buffer(2)]); T = []
def plant(poly, n, kinds, gap, s=(.8, 1.1), tries=2500, avoid=hard):
    b = poly.bounds; k = 0; pp = prepared.prep(poly); ha = prepared.prep(avoid)
    for _ in range(tries):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3])); q_ = Point(p)
        if not pp.contains(q_) or ha.contains(q_) or any(hypot(p[0] - t[0], p[1] - t[1]) < gap for t in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
_IN2 = SITE.buffer(-3.2)
plant(G_((620, 300), (900, 380), (846, 455), (735, 525), (690, 560), (600, 440)).intersection(_IN2), 26, ['round', 'round', 'pine', 'maple'], 9)
plant(G_((660, 600), (735, 690), (850, 750), (1010, 768), (1190, 796), (1262, 812), (1240, 880), (640, 800)).intersection(_IN2), 26, ['pine', 'pine', 'round'], 10)
plant(PLANT.buffer(-1), 34, ['round', 'pine', 'maple'], 12, (.6, .85), avoid=unary_union([hard, G_((640, 620), (735, 690), (1300, 860), (1300, 800), (1000, 720), (850, 690), (690, 600))]))
plant(G_((1290, 850), (1590, 985), (1520, 1010), (1290, 900)).intersection(_IN2), 7, ['pine'], 9, (.7, .9))
plant(DK1.buffer(-2.5), 12, ['pine', 'round'], 13, (.6, .8)); plant(DK2.buffer(-2.5), 9, ['pine', 'round'], 13, (.6, .8))
plant(SITE.buffer(-3).difference(unary_union([DECK, DK1, DK2]).buffer(1.5)).intersection(G_((1400, 960), (1650, 960), (1450, 1460), (1200, 1460), (1330, 1300))), 12, ['round', 'maple'], 10, (.55, .75))
for m in ('front',): pass
save(os.path.join(OUT, 'base.glb'), 'GeumhoXiBlock'); G.clear()
exec(open(os.path.join(HERE, 'shops.py'), encoding='utf8').read())
