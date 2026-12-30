# 서울숲삼부 단지 땅·왕십리역 광장·마을마당·지하차도 입구·주차장 고가 램프(danji.glb), 왕십리로 상가(shops.glb), 간판(signs.glb) — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ts = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
_sign0 = sign; SQ = []; PART = ['']
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1]), PART[0]])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
RMPG = unary_union([LineString([a, b]).buffer(w + 2, cap_style=2) for a, b, w in RAMP.values()]); IRG = IR.buffer(14)
wm = lambda p: 'wall' if RMPG.contains(Point(p)) else 'nstone' if IRG.contains(Point(p)) and p[0] < 1965 else 'conc'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('base', 'hcap'); f = f or base_h").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)").replace('contains_xy(SITE,', 'contains_xy(ALLP,')
SKIPW = [h.buffer(.8) for _, h in HOLES]; _g = _g.replace('run += w; p, r,', 'run += w\n                if n != "base" and any(k.contains(Point(mid[i])) for k in SKIPW): continue\n                p, r,'); assert 'SKIPW' in _g
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')]); exec(_ts[_ts.index('class Wall:'):_ts.index('def recess(')])
def lab(w, k, c, y0, h, o=.06): v = btex.b.SIGNS[k]; b = h * v[0] / v[1]; p, q = w.P(c - b / 2, o, 0), w.P(c + b / 2, o, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), y0, y0 + h, 0)
def oriented(m, q, inward, uv=None):                      # inward 쪽을 보게 뒤집어 그린다
    a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); f = np.dot(a, inward) >= 0; quad(m, *(q if f else [q[1], q[0], q[3], q[2]]), (uv if f or uv is None else (uv[1], uv[0], uv[3], uv[2])))
def tunnel(line, hf, wl, wr, H, m='utile', st=4, ceil_='conc', lamp_=True, back=False, floor_=None, pillar=None):      # 굴 안쪽: 벽·천장·등. wl·wr = 진행 방향 왼쪽·오른쪽 폭(raw)
    n_ = max(2, round(line.length / st)); ds = np.linspace(0, line.length, n_ + 1); C = np.array([line.interpolate(d).coords[0] for d in ds]); T_ = np.gradient(C, axis=0); T_ /= np.hypot(*T_.T)[:, None]; N_ = np.c_[T_[:, 1], -T_[:, 0]]; t = TX[m][1]; run = 0
    for i in range(n_):
        ya, yb_ = Y(hf(ds[i])), Y(hf(ds[i + 1])); l = (ds[i + 1] - ds[i]) / S; P = lambda j, o: C[j] + N_[j] * o
        for o, sg in [(wl, -1), (-wr, 1)] + ([(pillar + .5, 1), (pillar - .5, -1)] if pillar is not None else []):
            a, b = P(i, o), P(i + 1, o); u0, u1 = run / t[0], (run + l) / t[0]; oriented(m, [V3(a, ya - .3), V3(b, yb_ - .3), V3(b, yb_ + H), V3(a, ya + H)], (N_[i][0] * sg, 0, N_[i][1] * sg), ((u0, H / t[1]), (u1, H / t[1]), (u1, 0), (u0, 0)))
        oriented(ceil_, [V3(P(i, wl), ya + H), V3(P(i + 1, wl), yb_ + H), V3(P(i + 1, -wr), yb_ + H), V3(P(i, -wr), ya + H)], (0, -1, 0)); oriented(floor_ or 'conc', [V3(P(i, wl), ya - .06), V3(P(i + 1, wl), yb_ - .06), V3(P(i + 1, -wr), yb_ - .06), V3(P(i, -wr), ya - .06)], (0, 1, 0))
        if lamp_ and i % 2 == 0:
            for o in (wl * .55, -wr * .55): oriented('paint', [V3(P(i, o + .3), ya + H - .05), V3(P(i + 1, o + .3), yb_ + H - .05), V3(P(i + 1, o - .3), yb_ + H - .05), V3(P(i, o - .3), ya + H - .05)], (0, -1, 0)); s_ = G['paint'][3]; s_[-4:] = [lin('#fff3c8')] * 4
        run += l
    if back: a, b = C[-1] + N_[-1] * wl, C[-1] - N_[-1] * wr; h = Y(hf(ds[-1])); oriented('paint', [V3(a, h - .3), V3(b, h - .3), V3(b, h + H), V3(a, h + H)], (-T_[-1][0], 0, -T_[-1][1])); G['paint'][3][-4:] = [lin('#0d0e0f')] * 4
def dec(k, x, z, ang, w, dy=.06):                        # 바닥 글씨: ang = 읽는 사람이 보는 쪽
    m, u0, v0, u1, v1 = CELL[k]; v = btex.b.SIGNS[k]; h = w * v[1] / v[0]; f = np.array((cos(ang), sin(ang))); r = np.array((-f[1], f[0])); c = np.array((x, z)); q = [c - r * w / 2 * S - f * h * S / 2, c + r * w / 2 * S - f * h * S / 2, c + r * w / 2 * S + f * h * S / 2, c - r * w / 2 * S + f * h * S / 2]
    quad(m, *[V3(p, YG(*p) + dy) for p in q], ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
ground()
# ── 도로 옆 방음벽·난간 ──
E_ = LineString(SITE.exterior.coords); inn = LineString(max(geoms(SITE.buffer(-.9)), key=lambda t: t.area).exterior.coords)
def edge(a, b, st=4):                                    # 부지 둘레 안쪽 선에서 a→b 토막(짧은 쪽)
    L = inn.length; s, t = inn.project(Point(a)), inn.project(Point(b)); d = (t - s) % L
    if d <= L / 2: D_ = [s + d * i / max(1, round(d / st)) for i in range(max(1, round(d / st)) + 1)]
    else: d = L - d; D_ = [s - d * i / max(1, round(d / st)) for i in range(max(1, round(d / st)) + 1)]
    return [(lambda p: (p.x, p.y))(inn.interpolate(v % L)) for v in D_]
def eh(P): q = [E_.interpolate(E_.project(Point(p))) for p in P]; c = np.array([(2 * a.x - p[0], 2 * a.y - p[1]) for a, p in zip(q, P)]); return np.maximum(outer(*c.T) + .45, ys(P))
P = edge((1899, -1050), (1949, -880)); H_ = eh(P); fence(P, 'nbar', 3.4, None, H_)
for (a, b, h, g) in zip(P, P[1:], H_, H_[1:]):           # 위쪽은 길 쪽으로 꺾인 판
    d = np.array((b[1] - a[1], a[0] - b[0])); d /= np.hypot(*d); d = d if d[0] > 0 else -d; c, e = np.array(a) + d * 1.4, np.array(b) + d * 1.4; q = [V3(a, Y(h) + 3.4), V3(b, Y(g) + 3.4), V3(e, Y(g) + 4.3), V3(c, Y(h) + 4.3)]; quad('nbar', *q); bar('paint', V3(a, Y(h) - .3), V3(a, Y(h) + 3.4), .16, '#6e7477'); bar('paint', V3(a, Y(h) + 3.4), V3(c, Y(h) + 4.3), .14, '#6e7477')
P = edge((1952, -872), (1989, -712)); H_ = eh(P); u = 0
for (a, b, h, g) in zip(P, P[1:], H_, H_[1:]): w = dist(a, b) / S; t = ((u / 3.2, 1), ((u + w) / 3.2, 1), ((u + w) / 3.2, 0), (u / 3.2, 0)); q = [V3(a, Y(h)), V3(b, Y(g)), V3(b, Y(g) + 1.9), V3(a, Y(h) + 1.9)]; quad('signtbar', *q, t); quad('signtbar', q[1], q[0], q[3], q[2], (t[1], t[0], t[3], t[2])); bar('paint', q[0], q[3], .09, '#c9cdce'); bar('paint', q[3], q[2], .07, '#d9dcdd'); u += w
inn2 = LineString(max(geoms(SITE.buffer(-2.3)), key=lambda t: t.area).exterior.coords)
def cover(P, H_):                                        # 높은 길 옆 콘크리트 옹벽: 길 가장자리에서 벽 앞면까지 이어 덮는다
    O_ = [(lambda q: (q.x, q.y))(E_.interpolate(E_.project(Point(p)))) for p in P]; F_ = [(lambda q: (q.x, q.y))(inn2.interpolate(inn2.project(Point(p)))) for p in P]
    for i in range(len(P) - 1):
        h, g = H_[i], H_[i + 1]; a, b = F_[i], F_[i + 1]; la, lb = gh(*a), gh(*b)
        if max(h - la, g - lb) < .5: continue
        q = [V3(a, Y(la) - .4), V3(b, Y(lb) - .4), V3(b, Y(g) + .06), V3(a, Y(h) + .06)]; [quad('bconc', *t) for t in (q, [q[1], q[0], q[3], q[2]])]; q = [V3(a, Y(h) + .06), V3(b, Y(g) + .06), V3(O_[i + 1], Y(g) + .06), V3(O_[i], Y(h) + .06)]; quad('conc', *(q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] > 0 else q[::-1]))
cover(edge((1952, -872), (1989, -712), 3), eh(edge((1952, -872), (1989, -712), 3))); cover(edge((1845, -750), (1982, -704), 3), eh(edge((1845, -750), (1982, -704), 3)))
P = edge((1862, -741), (1982, -704)); fence(P, 'prail', 1.05, None, eh(P))
P = edge((1893, -1075), (1899, -1052)); fence(P, 'wfence', .9, None, eh(P))
# ── 단지 담: 상가 뒤 붉은 벽돌 낮은 담, 숲 쪽 초록 철망 ──
def lowwall(P, m, h, th=.22, cap='#d5d0c6'):
    for a, b in zip(P, P[1:]):
        w = Wall(a, b)
        for p, q, s in ((a, b, 1), (b, a, -1)): v = Wall(p, q); ha, hb = YG(*p), YG(*q); t = TX[m][1]; quad(m, v.P(0, th / 2, ha - .3), v.P(v.L, th / 2, hb - .3), v.P(v.L, th / 2, hb + h), v.P(0, th / 2, ha + h), ((0, h / t[1]), (v.L / t[0], h / t[1]), (v.L / t[0], 0), (0, 0)))
        ha, hb = YG(*a) + h, YG(*b) + h; quad('paint', w.P(0, th / 2 + .04, ha), w.P(w.L, th / 2 + .04, hb), w.P(w.L, -th / 2 - .04, hb), w.P(0, -th / 2 - .04, ha), None, cap)
lw = LineString([(1641, -1093), (1668, -1064), (1686, -1040), (1699, -1022), (1710, -1002), (1714, -985), (1722, -969), (1736, -958), (1752, -944), (1764, -931), (1778, -924), (1788, -914), (1790, -893), (1773, -868)]); lowwall(along(lw, 6), 'redb', 1.15)
fence(along(LineString([(1722, -1102), (1731, -1086), (1743, -1088), (1772, -1061), (1776, -1057), (1893, -1069), (1900, -1060)]), 5), 'wire', 1.5, '#3f6a50', None, .07)
fence(along(LineString([(1833, -838), (1846, -824), (1904, -789), (1909, -775), (1925, -768), (1949, -764), (1955, -770)]), 5), 'bfence', 1.2, None)
# ── 지하주차장 램프: 흰 벽·난간·입구 ──
def bx(m, p, r, d, y0, y1, col=None, faces='nsewtb'): a, b = np.array(p, float), np.array(r, float); f = Fr(*a, -atan2(b[1] - a[1], b[0] - a[0])); box3(m, f, 0, dist(a, b) / S, -d / S, 0, y0, y1, col, faces)
for k, (a, b, u, L, w, h0, h1) in RH.items():
    n = np.array((-u[1], u[0])); y0, y1 = Y(h0), Y(h1)
    for sg in (1, -1): p, q = a + n * sg * (w + .5), b + n * sg * (w + .5); lowwall(along(LineString([p, q]), 5), 'wall', .9, .3, '#e7e6e0')
    r, l = b + n * w, b - n * w; e = Wall(l, r); assert e.n @ u < 0; tunnel(LineString([b, b + u * 24]), lambda d, h=h1: h, w, w, 2.5, 'conc', back=True); e.box('wall', -.5, e.L + .5, -5, .5, y1 + 2.5, y0 + 1.0, None, 'frltbk'); lab(e, 'park', e.L / 2, y1 + 2.62, .62, .54); lab(e, 'height', e.L / 2, y1 + 2.3, .24, .56)
# ── 행당지하차도 입구(두 칸, 색띠 벽) ──
yb, yt = Y(gh(*(HP - HPU * 3))), Y(TOP + .45); PW = Wall(HP + HPN * 15 - HPU * .1, HP - HPN * 15 - HPU * .1); c = PW.L / 2; hw = HDW / S; ho_ = HDK; pb = (hw + .6, hw + 2.6)      # 차 굴 + 오른쪽 사람 굴
for a, b in ((0, c - hw), (c + hw, c + pb[0]), (c + pb[1], PW.L)): PW.box('bconc', a, b, 0, 1.4, yb - .8, yt + .2, None, 'frltk')
PW.box('bconc', c - hw, c + pb[1], -5.4, 1.4, yb + ho_, yt + .2, None, 'frltbk'); PW.box('uband', 0, c - hw, 1.4, 1.44, yb + .3, yb + 2.3, None, 'f'); PW.box('uband', c + pb[1], PW.L, 1.4, 1.44, yb + .3, yb + 2.3, None, 'f')
_h0 = HP - HPU * 1.6; tunnel(LineString([_h0, *HDT.coords]), lambda d: HDH(max(0, d - 1.6)), HDW, HDW + 4.1, HDK, 'utile', pillar=-(HDW + .45)); lab(PW, 'hdg', c, yb + ho_ + .9, .95, 1.45); PW.box('paint', c - hw + .1, c + hw - .1, 1.4, 1.55, yb + ho_ - .34, yb + ho_ - .02, '#f3c62f'); lab(PW, 'h22', c - .4, yb + ho_ + .05, .7, 1.46); lab(PW, 'h17', c + (pb[0] + pb[1]) / 2, yb + ho_ + .05, .5, 1.46)
# ── 행당지하차도 동쪽 입구(마조로1길): 색 띠 있는 흰 벽, 블록 옹벽 + 방음벽 ──
ye, ytE = Y(EH_), Y(n1(2062, -727)); ey = -727; EW = Wall((EPX, ey + 13), (EPX, ey - 13)); EW = EW if EW.n[0] > 0 else Wall((EPX, ey - 13), (EPX, ey + 13)); c = EW.L / 2; sg_ = 1 if EW.P(1, 0, 0)[2] > EW.P(0, 0, 0)[2] else -1; hw = HDW / S; ex_ = [(c - hw, c + hw)]; pd = sorted((c + sg_ * (hw + .6), c + sg_ * (hw + 2.6)))      # 사람 굴은 남쪽(진행 방향 오른쪽)
hh = max(ytE + 1.5, ye + HDK + 1.1); lo_, hi_ = min(c - hw, pd[0]), max(c + hw, pd[1])
for a, b in ((0, lo_), (hi_, EW.L), ((pd[0] - .6, pd[0]) if sg_ > 0 else (pd[1], pd[1] + .6))): EW.box('wall', a, b, -.4, .5, ye - .8, hh, None, 'frltk')
EW.box('wall', lo_, hi_, -4.4, .5, ye + HDK, hh, None, 'frltbk')
for i, (q, col) in enumerate(zip(np.linspace(.5, EW.L - .6, 9), ('#e0a52a', '#5a86c0', '#c8483a', '#e0a52a', '#7a4a86', '#5a86c0', '#e0a52a', '#c8483a', '#5a86c0'))): lo_ < q < hi_ and EW.box('paint', q, q + .16, .5, .53, ye + HDK + .1, hh, col, 'f') or EW.box('paint', q, q + .16, .5, .53, ye - .3 if not lo_ < q < hi_ else ye + HDK + .1, hh, col, 'f')
lab(EW, 'hdg', c, ye + HDK + .45, .75, .56); lab(EW, 'h22', c, ye + HDK + .02, .4, .57); EW.box('paint', c - hw + .1, c + hw - .1, .5, .62, ye + HDK - .26, ye + HDK - .02, '#f3c62f')
def rwall(P):                                            # 철길 옆 블록 옹벽(길 쪽을 본다) + 회색 방음벽 + 투명판
    for a, b in zip(P, P[1:]):
        w = Wall(a, b); w = w if w.n[0] > 0 else Wall(b, a); g0 = min(float(outer(*(np.array(p) + (2.4, 0)))[0]) for p in (a, b)); t0 = max(float(nat(*p)[0]) for p in (a, b)) + .8; w.box('kwall', 0, w.L, -.3, .1, Y(g0) - .5, Y(t0), None, 'frltk')
        for f in (1, 0): (w.face if f else w.back)('nbar', 0, w.L, 0, Y(t0), Y(t0) + 1.5)
        q = [w.P(0, 0, Y(t0) + 1.5), w.P(w.L, 0, Y(t0) + 1.5), w.P(w.L, 0, Y(t0) + 2.9), w.P(0, 0, Y(t0) + 2.9)]; uv = ((0, .5), (1, .5), (1, 0), (0, 0)); quad('signtbar', *q, uv); quad('signtbar', q[1], q[0], q[3], q[2], (uv[1], uv[0], uv[3], uv[2])); bar('paint', w.P(0, .05, Y(t0) - .2), w.P(0, .05, Y(t0) + 3.0), .16, '#59626a')
rwall([(2066.4, z) for z in np.arange(-812, -740, 6.0)] + [(EPX - .3, -740.2)]); rwall([(EPX - .3, -717), (2071.5, -704), (2074.5, -694), (2077, -684), (2080, -672), (2082.5, -660)])
f = Fr(2071.8, -741.5, 0); yq = Y(float(outer(2072, -741)[0])) + .1; cyl('paint', *f(0, 0, 0)[::2], yq - .3, yq + 3.4, .1, n=7, col='#2f6fc0'); box3('paint', f, -.12, .12, -.8, .8, yq + 1.8, yq + 3.0, '#2f6fc0', 'nsewtb'); _sign0('warn', *[(p[0], p[2]) for p in (f(.14, .74, 0), f(.14, -.74, 0))], yq + 1.86, yq + 2.94, 0)
fence([tuple(HP + HPN * 11.5 - HPU * 1.8), tuple(HP - HPN * 11.5 - HPU * 1.8)], 'bfence', 1.2, None, [TOP + .6] * 2)
for d in np.arange(8, IR.length - 16, 9):                 # 길 가운데 노란 점선 두 줄
    a, b = IR.interpolate(d), IR.interpolate(d + 9); a, b = np.array(a.coords[0]), np.array(b.coords[0]); u = (b - a) / dist(a, b); n = np.array((-u[1], u[0]))
    for o in (-.45, .45): q = [a + n * (o + .16), b + n * (o + .16), b + n * (o - .16), a + n * (o - .16)]; quad('paint', *[V3(p, YG(*p) + .05) for p in q], None, '#d9a528')
dec('slow', 1850, -806, radians(35), 2.6); dec('slow', 1900, -775, radians(32), 2.6)
for sg in (1, -1):                                       # 내려가는 길 옆 난간
    P = along(substring(IR, IR.length - 62, IR.length - 6).parallel_offset(IRW / 2 + 4.6, 'left' if sg > 0 else 'right'), 5); fence(P, 'prail', 1.05, None)
# ── 성동지하차도 두 입구: 타일 벽·난간·어두운 굴 ──
for nm, v in UN.items():
    a, b, u, n, hw, h0, h1, L = [v[k] for k in ('a', 'b', 'u', 'n', 'hw', 'h0', 'h1', 'L')]; hf = lambda s: h0 + (h1 - h0) * s / L; ks = np.linspace(0, L, 13)
    for s, t in zip(ks, ks[1:]):
        for sg in (1, -1):
            e = sg * (hw - .25); g0, g1 = [max(float(outer(*(a + u * s_ + n * sg * (hw + 1.6)))[0]), hf(s_)) + .5 for s_ in (s, t)]; A_, B_ = a + u * s + n * e, a + u * t + n * e; y = [Y(hf(s)) - .2, Y(hf(t)) - .2, Y(g1) + .35, Y(g0) + .35]; tt = TX['utile'][1]; U = [(s / S / tt[0], y[0] / tt[1]), (t / S / tt[0], y[1] / tt[1]), (t / S / tt[0], y[2] / tt[1]), (s / S / tt[0], y[3] / tt[1])]; Q = [V3(A_, y[0]), V3(B_, y[1]), V3(B_, y[2]), V3(A_, y[3])]
            if sg > 0: Q, U = [Q[1], Q[0], Q[3], Q[2]], [U[1], U[0], U[3], U[2]]
            Q, U = ([Q[1], Q[0], Q[3], Q[2]], [U[1], U[0], U[3], U[2]]) if np.dot(np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])), (-n[0] * sg, 0, -n[1] * sg)) < 0 else (Q, U); quad('utile', *Q, U)
            C_, D2 = a + u * s + n * sg * (hw + 1.6), a + u * t + n * sg * (hw + 1.6); q4 = [V3(A_, y[3]), V3(B_, y[2]), V3(D2, y[2]), V3(C_, y[3])]; quad('conc', *(q4[::-1] if np.cross(np.subtract(q4[1], q4[0]), np.subtract(q4[2], q4[0]))[1] < 0 else q4)); q5 = [V3(C_, y[3] - 1.2), V3(D2, y[2] - 1.2), V3(D2, y[2]), V3(C_, y[3])]; quad('conc', *(q5 if np.dot(np.cross(np.subtract(q5[1], q5[0]), np.subtract(q5[2], q5[0])), (n[0] * sg, 0, n[1] * sg)) > 0 else q5[::-1]))
            m = [(np.array(p) + np.array(r)) / 2 for p, r in ((A_, C_), (B_, D2))]; fence([tuple(p) for p in m], 'prail', 1.05, None, [y[3] * S, y[2] * S])
    g = float(outer(*(b + u * 4))[0]) + .5; pl, pr = b + np.array((u[1], -u[0])) * hw, b - np.array((u[1], -u[0])) * hw; w = Wall(pl - u * .3, pr - u * .3); assert w.n @ u < 0; y0, y1 = Y(h1), Y(g) + .35; w.box('bconc', 0, w.L, -6.4, 2.2, y0 + 3.35, y1, None, 'frltbk'); lab(w, 'sdg', w.L / 2, y0 + 3.42, .8, 2.26); w.box('paint', .5, w.L - .5, 2.2, 2.3, y0 + 3.05, y0 + 3.33, '#f3c62f'); fence([tuple(pl - u * 1.5), tuple(pr - u * 1.5)], 'prail', 1.05, None, [y1 * S] * 2)
tunnel(SDT, SDH, UN['남서쪽']['hw'] - .25, UN['남서쪽']['hw'] - .25, 3.35, 'utile')
# ── 왕십리역 주차장 고가 램프 두 개: 베이지 콘크리트 + 나무색 가로살 ──
def ramp(L, hf, d0, d1, w=5.6):
    n_ = round((d1 - d0) / 3.5); ds = np.linspace(d0, d1, n_ + 1); C = [np.array(L.interpolate(d).coords[0]) for d in ds]; T_ = np.gradient(np.array(C), axis=0); T_ /= np.hypot(*T_.T)[:, None]; N_ = np.c_[-T_[:, 1], T_[:, 0]]; run = 0
    for i in range(n_):
        ya, yb_ = Y(hf(ds[i])), Y(hf(ds[i + 1])); r = lambda j, o: C[j] + N_[j] * o; o = w / 2; l = (ds[i + 1] - ds[i]) / S; q = [V3(r(i, o), ya), V3(r(i + 1, o), yb_), V3(r(i + 1, -o), yb_), V3(r(i, -o), ya)]; oriented('rampf', [(p[0], p[1] - .04, p[2]) for p in q], (0, 1, 0)); oriented('bconc', [(p[0], p[1] - .5, p[2]) for p in q], (0, -1, 0))
        gd = Y(STN) + .05; low = min(ya, yb_) - gd < 3.6
        for sg in (1, -1):
            a, b = r(i, sg * o), r(i + 1, sg * o)
            for f in (1, -1):
                p, s_ = (a, b) if (sg * f > 0) else (b, a); yp, yq = (ya, yb_) if (sg * f > 0) else (yb_, ya); v = Wall(p, s_); t = TX['bconc'][1]; k = ((run / t[0], 1), ((run + l) / t[0], 1), ((run + l) / t[0], .6), (run / t[0], .6)); off = 0 if f > 0 else -.22; bt = lambda y: gd - .4 if (low and f > 0) else y - .7
                quad('bconc', v.P(0, off, bt(yp)), v.P(v.L, off, bt(yq)), v.P(v.L, off, yq + .95), v.P(0, off, yp + .95), k); t = TX['louvw'][1]; quad('louvw', v.P(0, off, yp + .95), v.P(v.L, off, yq + .95), v.P(v.L, off, yq + 2.25), v.P(0, off, yp + 2.25), ((0, .87), (l / t[0], .87), (l / t[0], 0), (0, 0)))
            bar('bconc', V3(r(i, sg * (o - .17)), ya + 2.3), V3(r(i + 1, sg * (o - .17)), yb_ + 2.3), .24)
        if not low and i % 5 == 2 and not RGE.line.buffer(5.2).union(RGW.line.buffer(4.6)).contains(Point(C[i])): p = V3(C[i], 0); cyl('bconc', p[0], p[2], gd - .5, ya - .4, .55, n=8)
        run += l
    return C, N_
ramp(NRP.line, NRF, 17, NL - 5.5); ramp(SRP.line, SRF, 5.5, SL - 30)
y = Y(FLY); Q = [(1935.6, -991.5), (1951, -992.5), (1951, -979), (1937.4, -978.6)]; oriented('rampf', [V3(p, y - .04) for p in Q], (0, 1, 0)); oriented('bconc', [V3(p, y - .6) for p in Q], (0, -1, 0))
for a, b, c0 in ((Q[1], (1940.5, -991.8), 1), ((1941.6, -978.8), Q[2], -1), (Q[3], Q[0], 0)): v = Wall(a, b); v = v if v.n @ (np.array(((X(a[0]) + X(b[0])) / 2, (Z(a[1]) + Z(b[1])) / 2)) - (X(1944), Z(-985.5))) > 0 else Wall(b, a); v.box('bconc', 0, v.L, -.22, 0, y - .7, y + .95, None, 'frltk'); v.box('louvw', 0, v.L, -.2, 0, y + .95, y + 2.25, None, 'frltk')
v = Wall((1950.6, -979), (1950.6, -992.5)); v = Wall((1950.6, -992.5), (1950.6, -979)) if v.n[0] > 0 else v; v.box('bconc', -.6, v.L + .6, -.5, .1, y - .7, y + 4.2, None, 'frltk'); v.face('paint', .4, v.L - .4, .14, y, y + 2.8, None, '#121314'); lab(v, 'ptower', v.L / 2, y + 2.95, .9, .16); [cyl('bconc', X(p[0]), Z(p[1]), Y(STN) - .4, y - .5, .5, n=8) for p in ((1937.6, -989.5), (1949, -991), (1949, -980.5))]
# ── 정문: 경비실·파란 간판·차단기·청록 기둥 간판 ──
def hut(x, z, ang, lx, lz, h, m, rc, over=.5, win=True):
    f = Fr(x, z, ang); y = YG(x, z); a, b = lx / 2, lz / 2; box3(m, f, -a, a, -b, b, y - .4, y + h, None, 'nsew'); win and [box3('paint', f, -a - .02, a + .02, -b * .75, b * .75, y + .95, y + h - .35, '#4a5a62', 'ew'), box3('paint', f, -a * .75, a * .75, -b - .02, b + .02, y + .95, y + h - .35, '#4a5a62', 'ns')]
    q = [f(i * (a + over), j * (b + over), y + h) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; rl = max(0, a - b); r = [f(-rl, 0, y + h + min(a, b) * .7), f(rl, 0, y + h + min(a, b) * .7)]; quad('paint', q[0], q[1], r[1], r[0], None, rc); quad('paint', q[2], q[3], r[0], r[1], None, rc); tri('paint', q[1], q[2], r[1], ((0, 0),) * 3, rc); tri('paint', q[3], q[0], r[0], ((0, 0),) * 3, rc); quad('paint', *q[::-1], None, '#e6e2da'); return f, y
gd = radians(-30); f, y = hut(1789, -852.5, gd, 5.2, 3.6, 2.7, 'redb', '#4d5052', .7)
q = [f(i, j, y + 3.72 - abs(j) * .55) for i, j in ((-1.3, .35), (1.3, .35), (1.3, 1.6), (-1.3, 1.6))]; quad('paint', *[(p[0], p[1] + .02, p[2]) for p in (q[3], q[2], q[1], q[0])], None, '#22345c')
w = Wall((1775.5, -873), (1782, -864)); w = w if w.n[0] < 0 else Wall((1782, -864), (1775.5, -873)); g_ = YG(1779, -868)
for s in (.2, w.L - .2): p = w.P(s, 0, 0); cyl('paint', p[0], p[2], g_ - .2, g_ + 4.6, .09, n=6, col='#d9dcdd')
w.box('paint', 0, w.L, -.12, 0, g_ + 2.9, g_ + 4.7, '#1f4a92', 'frltbk'); lab(w, 'gate', w.L / 2, g_ + 2.95, 1.68, .03)
for a, b in (((1783, -861), (1777, -853)), ((1793, -844), (1798, -837))): p = V3(a, YG(*a)); box3('paint', Fr(*a, gd), -.2, .2, -.2, .2, p[1], p[1] + 1.05, '#e0a52a'); r = V3(b, YG(*b) + .95); bar('paint', (p[0], p[1] + .95, p[2]), r, .09, '#f1f2f2'); [bar('paint', tuple(np.array((p[0], p[1] + .95, p[2])) + (np.array(r) - (p[0], p[1] + .95, p[2])) * t), tuple(np.array((p[0], p[1] + .95, p[2])) + (np.array(r) - (p[0], p[1] + .95, p[2])) * (t + .12)), .1, '#d23a2f') for t in (.15, .45, .75)]
x, z = 1769.5, -862.5; f = Fr(x, z, radians(-55)); y = YG(x, z); box3('paint', f, -.3, .3, -.85, .85, y - .2, y + 8.2, '#1f8f8a', 'nsewt'); [_sign0('pylon', *[(p[0], p[2]) for p in (f(sg * .34, sg * .78, 0), f(sg * .34, -sg * .78, 0))], y + .7, y + 8.0, 0) for sg in (1, -1)]
for i in range(9): x, z = 1782 + R0.uniform(-6, 7), -871 + R0.uniform(-4, 4); blob(X(x), YG(x, z) + .3, Z(z), R0.uniform(.5, 1.1), R0.uniform(.5, .9), R0.uniform(.5, 1), R0.choice(['#8f8a80', '#7f7b72', '#a09a8e']))
for k in range(7): a = np.array((1770, -848)) + np.array((.62, .78)) * k * 2.1; quad('paint', *[V3(p, YG(*p) + .06) for p in (a, a + (.8, 1), a + (.8 + 6 * .78, 1 - 6 * .62), a + (6 * .78, -6 * .62))][::-1], None, '#f1efe6' if k % 2 else '#e3b43a')
# ── 주차 칸·차 ──
def stalls(p, r, side, w=2.55, d=4.9, occ=.42):          # p→r 줄을 따라 side 쪽으로 칸
    p, r = np.array(p, float), np.array(r, float); L = dist(p, r) / S; n = int(L // w); u = (r - p) / dist(p, r); v = np.array((-u[1], u[0])) * side; run = -1
    for i in range(n):
        a = p + u * i * w * S; q = [a, a + u * w * S, a + u * w * S + v * d * S, a + v * d * S]; q = q if side < 0 else [q[1], q[0], q[3], q[2]]; quad('pstall', *[V3(t, YG(*t) + .045) for t in q], ((0, 1), (1, 1), (1, 0), (0, 0)))
        if R0.random() < occ: c = a + u * w * S / 2 + v * d * S / 2; car(*c, atan2(v[1], v[0]) + (pi if R0.random() < .7 else 0))
for p, r, s in (((1788, -1001.5), (1848, -1007.5), -1), ((1795, -975.5), (1846, -981), 1), ((1812, -932), (1884, -940), 1), ((1846, -909), (1886, -913.5), 1), ((1812, -886.5), (1884, -894.5), -1), ((1826, -845), (1840, -846.5), 1), ((1716, -1026), (1708, -1010), 1), ((1731, -1012), (1727, -975), 1), ((1779, -1012), (1777.5, -990), -1), ((1782, -978), (1780, -950), -1), ((1667, -1078), (1692, -1049), 1), ((1751, -1063), (1771, -1040), -1), ((1904.5, -838), (1910, -788), 1)): stalls(p, r, s)
for x, z, a in ((1838, -998), (1784, -935), (1868, -856)) and ((1842, -1015, 0), (1801, -923, 0), (1880, -855.5, 0)): dec('fire', x, z, radians(-96), 6)
# ── 놀이터·재활용장·작은 경비실·가로등 ──
slide(1874, -1003, .2, '#2f6fc4', '#8f9699', '#3f8fd8'); swing(1886, -995, 1.4); [bench_ for bench_ in ()]
def bench(x, z, a=0, back=True): f = Fr(x, z, a); y = YG(x, z); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); back and box3('wood', f, -.9, .9, .2, .25, y + .55, y + .9, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .25, y, y + .85 if back else y + .4, '#2b2c2d', 'nsew') for s in (-.75, .75)]
for x, z, a in ((1855, -1014, 0), (1866, -1015, 0), (1880, -987, pi), (1858, -988, pi / 2)): bench(x, z, a)
def recyc(x, z, a):
    f = Fr(x, z, a); y = YG(x, z); [cyl('paint', *f(i, j, 0)[::2], y - .1, y + 2.5, .06, n=5, col='#8d9396', cap=False) for i in (-3, 3) for j in (-1.1, 1.1)]; q = [f(i, j, y + 2.5 + (.35 if j < 0 else 0)) for i, j in ((-3.3, 1.4), (3.3, 1.4), (3.3, -1.4), (-3.3, -1.4))]; quad('blroof', *q); quad('paint', *q[::-1], None, '#5a6064'); [box3('paint', f, i, i + 1.0, -.5, .5, y, y + 1.15, c) for i, c in ((-2.7, '#3f7fc4'), (-1.4, '#4f9a5a'), (-.1, '#e0b52e'), (1.2, '#d8dadb'))]
recyc(1782, -1024, .1); recyc(1893, -953, 1.45); recyc(1832, -849, 0)
for x, z, a in ((1764, -1036, 0), (1776, -940, 0), (1903, -874, 0)): hut(x, z, a, 2.0, 2.0, 2.4, 'redb', '#eceeed', .3)
def ilamp(x, z, h=3.6): p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1] - .1, p[1] + .5, .13, .08, 6, '#26292b', False); cyl('paint', p[0], p[2], p[1] + .4, p[1] + h, .05, n=5, col='#26292b'); bar('paint', (p[0] - .5, p[1] + h, p[2]), (p[0] + .5, p[1] + h, p[2]), .05, '#26292b'); [blob(p[0] + s * .5, p[1] + h - .22, p[2], .17, .19, .17, '#f4f1e4') for s in (-1, 1)]
for x, z in ((1770, -1032), (1815, -1015), (1850, -1016), (1897, -1022), (1783, -968), (1857, -978), (1790, -933), (1845, -937), (1890, -900), (1803, -884), (1850, -848), (1899, -846), (1707, -1034), (1744, -1024), (1911, -770), (1735, -967)): ilamp(x, z)
# 초록 철문(방음벽 쪽)
f = Fr(1901.5, -1000, pi / 2); y = YG(1901.5, -1000); [box3('paint', f, s, s + 1.3, -.05, .05, y, y + 2.1, '#2f7a52', 'nsewt') for s in (-1.4, .1)]
# ── 왕십리역 광장(남쪽) ──
av = unary_union([g.buffer(3.5) for g in [*AF.values(), *SF.values(), *STF.values()]] + [RMPG.buffer(1), COMP.difference(LAW), PLZ.buffer(1.4), IR.buffer(IRW / 2 + 5), MM.buffer(1), PAD.buffer(4)] + [r[1].buffer(1.2) for r in REG if r[0] in ('plaza', 'plazaN', 'stage', 'path', 'nroof', 'gate', 'shopw', 'yard', 'base', 'hcap', 'play', 'walk', 'lot')])
def planter(x, z, a, l=4.2, w=1.5, h=.62):
    f = Fr(x, z, a); y = YG(x, z); box3('gran', f, -l / 2, l / 2, -w / 2, w / 2, y - .1, y + h, None, 'nsewt'); [blob(*f(i, 0, y + h + .25), .62, .42, .55, R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38'])) for i in np.linspace(-l / 2 + .6, l / 2 - .6, 4)]
for x, z, a in ((1782, -1135, 0), (1798, -1112, 0), (1815, -1137, 0), (1838, -1108, 0), (1836, -1140, 0)): planter(x, z, a)
def dlamp(x, z, a, h=7.2): p = V3((x, z), YG(x, z)); f = Fr(x, z, a); box3('paint', f, -.12, .12, -.12, .12, p[1] - .2, p[1] + h, '#33373a', 'nsewt'); q = f(1.9, 0, p[1] + h + .35); bar('paint', (p[0], p[1] + h - .1, p[2]), q, .16, '#33373a'); bar('paint', q, f(.9, 0, p[1] + h + .12), .3, '#f1efe2')
for x, z, a in ((1772, -1118, 0), (1792, -1098, 0), (1824, -1098, pi / 2), (1852, -1106, pi), (1776, -1142, 0), (1820, -1147, 0), (1856, -1146, pi), (1758, -1232, 0), (1820, -1243, pi), (1764, -1202, 0), (1816, -1226, pi)): dlamp(x, z, a)
for i in range(13): x = 1768 + i * 7.4; z = -1149.6 + (x - 1768) * -.026; p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1] - .1, p[1] + .8, .11, n=7, col='#4a4d50')
def canopy(x, z, a, k, l=8.4, w=3.6):                    # 지하철 출구: 화강석 난간 + 유리 지붕 + 내려가는 계단 그림자
    f = Fr(x, z, a); y = YG(x, z); [box3('gran', f, -l / 2, l / 2, s * w / 2 - .15, s * w / 2 + .15, y - .2, y + 1.0) for s in (-1, 1)]; box3('gran', f, -l / 2 - .15, -l / 2 + .15, -w / 2, w / 2, y - .2, y + 1.0); n = 9
    for i in range(n): a0 = l / 2 - i * l / n; box3('paint', f, a0 - l / n, a0, -w / 2 + .15, w / 2 - .15, y + .02, y + .05 - 0 * i, ['#8d8b86', '#7a7874', '#605f5c', '#474644', '#2f2f2e', '#1f1f1f', '#161616', '#111111', '#0d0d0d'][i], 't')
    [box3('paint', f, i - .07, i + .07, s * w / 2 - .07, s * w / 2 + .07, y + 1, y + 2.9, '#6d7376', 'nsew') for i in (-l / 2, 0, l / 2) for s in (-1, 1)]; m = 6
    for i in range(m):
        t0, t1 = pi * i / m, pi * (i + 1) / m; g = lambda e, t: f(e, -cos(t) * (w / 2 + .35), y + 2.8 + sin(t) * .85); q = [g(-l / 2 - .3, t0), g(-l / 2 - .3, t1), g(l / 2 + .7, t1), g(l / 2 + .7, t0)]; q = q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] > 0 else q[::-1]; quad('signglass', *q, ((0, 1), (0, 0), (2, 0), (2, 1))); quad('signglass', *q[::-1], ((0, 1), (0, 0), (2, 0), (2, 1)))
    e0, e1 = f(l / 2 + .72, w / 2 - .1, 0), f(l / 2 + .72, -w / 2 + .1, 0); box3('paint', f, l / 2 + .5, l / 2 + .7, -w / 2, w / 2, y + 2.75, y + 3.6, '#1f2a30', 'nsewtb'); _sign0(k, (e0[0], e0[2]), (e1[0], e1[2]), y + 2.8, y + 3.55, 0)
canopy(1849, -1118, pi / 2 * -1, 'ex61'); canopy(1752, -1212, -pi / 2, 'ex4', 9.5, 4.2)
f = Fr(1630, -1136, 0); y = YG(1630, -1136); box3('gran', f, -3.2, 3.2, -1.7, -1.4, y - .2, y + 1.1); box3('gran', f, -3.2, 3.2, 1.4, 1.7, y - .2, y + 1.1); box3('gran', f, 2.9, 3.2, -1.4, 1.4, y - .2, y + 1.1); [box3('paint', f, -3.2 + i * .75, -2.45 + i * .75, -1.4, 1.4, y + .02, y + .05, c, 't') for i, c in enumerate(['#8d8b86', '#777571', '#5d5c59', '#444342', '#2c2c2b', '#1b1b1b', '#121212', '#0d0d0d'])]; p = f(-3.6, 1.9, 0); cyl('paint', p[0], p[2], y, y + 3.4, .06, n=6, col='#6d7376'); v = Wall((p[0] * S + OX - 1.9, p[2] * S + OZ + .3), (p[0] * S + OX + 1.9, p[2] * S + OZ + .3)); [lab(q_, 'ex7', q_.L / 2, y + 2.4, 1.0, .05) for q_ in (v, Wall((p[0] * S + OX + 1.9, p[2] * S + OZ + .2), (p[0] * S + OX - 1.9, p[2] * S + OZ + .2)))]
for x in np.arange(1843, 1857, 1.7):                      # 자전거 거치대
    p = V3((x, -1131), YG(x, -1131)); [bar('paint', (p[0], p[1], p[2] + s), (p[0], p[1] + .75, p[2] + s), .05, '#b9bdbf') for s in (-.35, .35)]; bar('paint', (p[0], p[1] + .75, p[2] - .35), (p[0], p[1] + .75, p[2] + .35), .05, '#b9bdbf')
for x, z, a in ((1790, -1120, 0), (1806, -1120, 0), (1826, -1118, 0), (1786, -1102, 0), (1812, -1100, pi), (1776, -1128, pi / 2)): bench(x, z, a, False)
# ── 북쪽 광장: 둥근 무대·흰 곡면 벽·시계 ──
nx, nz = NC; yn = YG(nx, nz); cyl('paint', X(nx), Z(nz), yn - .3, yn + .02, 13.4 / S, n=28, col='#77746f', cap=False); A0, A1_ = radians(196), radians(300); n = 16
for i in range(n):
    p, r = [(nx + 25 * cos(t), nz + 25 * sin(t)) for t in (A0 + (A1_ - A0) * i / n, A0 + (A1_ - A0) * (i + 1) / n)]
    for a, b in ((p, r), (r, p)): v = Wall(a, b); v.box('wall', 0, v.L, -.02, .15, yn - .5, yn + 2.1, None, 'ft')
for t in np.linspace(A0 + .1, A1_ - .1, 7): p = (nx + 21.5 * cos(t), nz + 21.5 * sin(t)); bench(*p, -t - pi / 2, False)
x, z = 1826, -1200; p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1] - .2, p[1] + 5.2, .16, .11, 8, '#2f3437'); f = Fr(x, z, 0)
box3('paint', f, -.65, .65, -.2, .2, p[1] + 5.0, p[1] + 6.3, '#2f3437', 'nsewtb')
for s in (1, -1): c = f(0, s * .22, p[1] + 5.65); k = 14; [tri('paint', c, *[(c[0] + .52 * cos(a) * s, c[1] + .52 * sin(a), c[2]) for a in (2 * pi * i / k, 2 * pi * (i + 1) / k)], ((0, 0),) * 3, '#f4f3ec') for i in range(k)]; bar('paint', (c[0], c[1], c[2] + s * .03), (c[0], c[1] + .4, c[2] + s * .03), .05, '#1d1f20'); bar('paint', (c[0], c[1], c[2] + s * .03), (c[0] + .26 * s, c[1] - .1, c[2] + s * .03), .06, '#1d1f20')
w = Wall((1750, -1194.5), (1772, -1195.4)); w.box('gran', 0, w.L, -.7, 0, YG(1761, -1195) - .3, YG(1761, -1195) + 1.0, None, 'frltk'); lab(w, 'sqr', w.L / 2, YG(1761, -1195) + .12, .76, .03)
# ── 행당마을마당: 정자 그늘·운동기구·안내판 ──
def perg(x, z, a, l=6.4, w=3.2): f = Fr(x, z, a); y = YG(x, z); [box3('wood', f, i - .1, i + .1, j - .1, j + .1, y - .2, y + 2.6, None, 'nsew') for i in (-l / 2, 0, l / 2) for j in (-w / 2, w / 2)]; [box3('wood', f, -l / 2 - .4, l / 2 + .4, j - .08, j + .08, y + 2.6, y + 2.8, None, 'nsewtb') for j in (-w / 2, w / 2)]; [box3('wood', f, i - .05, i + .05, -w / 2 - .4, w / 2 + .4, y + 2.8, y + 2.92, None, 'nsewtb') for i in np.arange(-l / 2, l / 2 + .1, .8)]; [box3('wood', f, -l / 2 + .4, l / 2 - .4, j - .2, j + .2, y + .4, y + .47, None, 'nsewtb') for j in (-w / 2 + .3, w / 2 - .3)]
perg(1836, -806, radians(-35)); perg(1888, -768.5, radians(-28), 5.2)
for x, z, c in ((1845, -797, '#d8a02a'), (1850, -793, '#3f7fc4'), (1841, -794, '#3f9a5a'), (1829, -815, '#d8a02a')): f = Fr(x, z, R0.random() * 3); y = YG(x, z); [cyl('paint', *f(i, 0, 0)[::2], y, y + 1.7, .06, n=6, col=c) for i in (-.5, .5)]; bar('paint', f(-.5, 0, y + 1.6), f(.5, 0, y + 1.6), .07, c); box3('paint', f, -.35, .35, -.25, .25, y + .35, y + .42, '#3a3d40', 'nsewtb')
for x, z, a in ((1822, -820, .5), (1857, -783, .6), (1872, -777, .3), (1826, -801, 2.2)): bench(x, z, a)
w = Wall((1799, -832.5), (1804, -828)); w = w if w.n[0] < 0 or w.n[1] > 0 else Wall((1804, -828), (1799, -832.5)); g_ = YG(1801, -830); [w.box('wood', s, s + .16, -.1, .06, g_ - .2, g_ + 2.3, None, 'frltk') for s in (.1, w.L - .26)]; w.box('wood', .1, w.L - .1, -.06, .02, g_ + .7, g_ + 2.2, None, 'frltbk'); lab(w, 'mdm', w.L / 2, g_ + .75, 1.4, .05)
# ── 나무 ──
T = []
def plant(poly, n, kinds, gap, s=(.8, 1.1)):
    poly = poly.difference(av); b = poly.bounds; k = 0; shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
I = SITE.buffer(-3); BX = lambda x0, x1, z0, z1: box(x0, z0, x1, z1); K1 = ['round', 'round', 'ginkgo', 'pine', 'round']
plant(I.intersection(BX(1700, 1900, -1150, -1058)), 74, ['round', 'round', 'pine', 'ginkgo'], 8, (.9, 1.25)); plant(I.intersection(BX(1893, 1962, -1060, -860)), 26, K1, 8, (.8, 1.1)); plant(I.intersection(BX(1940, 1990, -870, -690)), 22, K1, 8, (.8, 1.05)); plant(I.intersection(BX(1780, 1985, -850, -690)).difference(COMP), 52, K1, 8.5, (.75, 1.1)); plant(LAW.buffer(-1.6), 58, ['round', 'pine', 'ginkgo', 'round', 'maple'], 9.5, (.6, .9)); plant(NPL.buffer(-3), 42, ['round', 'round', 'pine', 'ginkgo'], 8, (.85, 1.2)); plant(_isl0 := unary_union([r[1] for r in REG if r[0] == 'isl']).buffer(-1), 6, ['pine', 'round'], 5, (.6, .8))
sh = unary_union([LAW.buffer(-1), I.difference(COMP)]).difference(av); shapely.prepare(sh); b0 = SITE.bounds
for i in range(260):
    p = (R0.uniform(b0[0], b0[2]), R0.uniform(b0[1], b0[3]))
    if shapely.contains_xy(sh, *p): bush(*p, R0.uniform(.6, 1.0), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 6 == 0 else '#5f8a3c']))
save(os.path.join(OUTD, 'danji.glb'), 'SambuGround'); G.clear()
exec(open(os.path.join(HERE, 'shops.py'), encoding='utf8').read())
