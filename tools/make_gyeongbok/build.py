"""경복궁 행각·연못·물길 GLB → models/place_경복궁_*.glb   (python3 tools/make_gyeongbok/build.py)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as Y, tex
from mesh import Mesh
from ground import base
S = Y.S; OUT = os.environ.get('OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../models/')
MT = tex.mats(); RD = '#8c3a2e'; WD = '#5a2620'; GR = '#4a7a62'; ST = '#c2b9a8'; TL = '#474c51'
rnd = random.Random(5)

# ════ 행각 ════ 좌표: local m. 한 채 = 기준선(용마루) 방향으로 t, 옆으로 u(+ = 마당 쪽)
class Wing:
    """axis 'x' 또는 'z', c = 용마루 자리, sgn = 마당 쪽 부호, a..b = 구간, m0·m1 = 끝 맞춤(0 = 곧게, ±1 = 45도 모서리)"""
    def __init__(w, M, axis, c, sgn, half, lift=0): w.M, w.ax, w.c, w.g, w.h, w.y = M, axis, c, sgn, half, lift
    def p(w, t, u, y): v = w.c + w.g * u; return (t, y + w.y, v) if w.ax == 'x' else (v, y + w.y, t)
    def face(w, k, t0, t1, u, y0, y1, n, uv=None, col=None):    # u에 선 세로 면, n = 보는 쪽(+1 마당)
        q = [w.p(t0, u, y0), w.p(t1, u, y0), w.p(t1, u, y1), w.p(t0, u, y1)]; w.M.out(k, q, w.p((t0 + t1) / 2, u - n, (y0 + y1) / 2), col, uv)
    def box(w, k, t0, t1, u0, u1, y0, y1, col=None, faces='nsewt'):
        A, B = w.p(t0, u0, y0), w.p(t1, u1, y1); w.M.box(k, min(A[0], B[0]), max(A[0], B[0]), min(A[1], B[1]), max(A[1], B[1]), min(A[2], B[2]), max(A[2], B[2]), col, faces)
EH, RH = 3.75, 6.35          # 처마·용마루 높이(바닥에서)
FL = .5                       # 기단 높이
def prof(h): return [(-h, EH), (-h * .52, EH + .92), (0, RH - .12), (h * .52, EH + .92), (h, EH)]
def roof(w, t0, t1, m0, m1, ends=(1, 1)):
    M, h, P = w.M, w.h, prof(w.h); E = lambda u: (t0 + m0 * u, t1 + m1 * u)
    def strip(k, ua, ya, ub, yb, up, su=1., col=None):          # 두 u 사이 면
        (a0, a1), (b0, b1) = E(ua), E(ub); L = math.hypot(ub - ua, yb - ya); s = MT[k].get('t', (1, 1))
        q = [w.p(a0, ua, ya), w.p(a1, ua, ya), w.p(b1, ub, yb), w.p(b0, ub, yb)]; uv = [(a0 / s[0], 0), (a1 / s[0], 0), (b1 / s[0], L / s[1]), (b0 / s[0], L / s[1])]
        M.out(k, q, w.p((a0 + a1) / 2, (ua + ub) / 2, -1e3 if up else 1e3), col, uv)
    for (ua, ya), (ub, yb) in zip(P, P[1:]): strip('roof', ua, ya, ub, yb, True)
    pit = .37; n0 = math.ceil((min(E(-h)[0], E(h)[0])) / pit)
    for i in range(n0, int(max(E(-h)[1], E(h)[1]) / pit) + 1):    # 수키와 골
        t = i * pit
        for s in (-1, 1):
            lo, hi = 0., h
            for m, te, d in ((m0, t0, 1), (m1, t1, -1)):          # d*(t - te - m*s*q) >= 0
                k = d * m * s; r = d * (t - te)
                if abs(k) < 1e-6:
                    if r < .1: lo = 9
                elif k > 0: hi = min(hi, r / k)
                else: lo = max(lo, r / k)
            if hi - lo < .25: continue
            pts = [q for q in (hi, h * .52, lo) if lo - 1e-6 <= q <= hi + 1e-6]; pts = sorted(set(pts), reverse=True)
            yy = lambda q: (EH + .92 * (h - q) / (h * .48)) if q > h * .52 else (EH + .92 + (RH - .12 - EH - .92) * (1 - q / (h * .52)))
            v = 0
            for a, b in zip(pts, pts[1:]):
                L = math.hypot(a - b, yy(a) - yy(b)); A, B = [w.p(t + e, s * a, yy(a) + f) for e, f in ((-.1, 0), (0, .1), (.1, 0))], [w.p(t + e, s * b, yy(b) + f) for e, f in ((-.1, 0), (0, .1), (.1, 0))]
                for j in (0, 1): M.out('rib', [A[j], A[j + 1], B[j + 1], B[j]], w.p(t, s * (a + b) / 2, yy(a) - 3), None, [(j / 2, v / 2.6), (j / 2 + .5, v / 2.6), (j / 2 + .5, (v + L) / 2.6), (j / 2, (v + L) / 2.6)])
                v += L
    for s in (-1, 1):                                            # 막새, 처마 밑 서까래
        a0, a1 = E(s * h); M.out('mak', [w.p(a0, s * h, EH - .2), w.p(a1, s * h, EH - .2), w.p(a1, s * h, EH + .13), w.p(a0, s * h, EH + .13)], w.p((a0 + a1) / 2, 0, EH), None, [(a0 / 1.44, 0), (a1 / 1.44, 0), (a1 / 1.44, .92), (a0 / 1.44, .92)])
        q = h - 1.75; b0, b1 = E(s * q); M.quad('rafter', w.p(a0, s * h, EH - .2), w.p(a1, s * h, EH - .2), w.p(b1, s * q, EH + .32), w.p(b0, s * q, EH + .32), [(a0 / 1.44, 0), (a1 / 1.44, 0), (b1 / 1.44, 1), (b0 / 1.44, 1)])
    r0, r1 = t0, t1; w.box('paint', r0 - (.0 if m0 else .1), r1 + (.0 if m1 else .1), -.2, .2, RH - .3, RH + .28, TL); w.box('paint', r0, r1, -.27, .27, RH + .28, RH + .36, '#5c6166')
    for e, (t, m, on) in enumerate(((t0, m0, ends[0]), (t1, m1, ends[1]))):
        d = -1 if e == 0 else 1
        if m:                                                    # 모서리 추녀마루(바깥으로 꺾인 쪽)
            for s in (-1, 1):
                for (qa, qb) in ((h, h * .52), (h * .52, 0)):
                    yy = lambda q: EH if q == h else (EH + .92 if q else RH - .12)
                    if d * m * s > 0: M.bar('paint', w.p(t + m * s * qa, s * qa, yy(qa) + .14), w.p(t + m * s * qb, s * qb, yy(qb) + .14), .3, .34, TL)
            continue
        if not on: continue
        for s in (-1, 1):                                        # 맞배 끝: 박공널 + 내림마루
            for (qa, qb) in ((h, h * .52), (h * .52, 0)):
                yy = lambda q: EH if q == h else (EH + .92 if q else RH - .12)
                M.bar('paint', w.p(t + d * .04, s * qa, yy(qa) - .2), w.p(t + d * .04, s * qb, yy(qb) - .2), .1, .4, WD); M.bar('paint', w.p(t - d * .15, s * qa, yy(qa) + .13), w.p(t - d * .15, s * qb, yy(qb) + .13), .32, .3, TL)
        for s in (-1, 1): M.out('paint', [w.p(t - d * .3, 0, RH - .4), w.p(t - d * .3, s * (h - 1.4), EH + .35), w.p(t - d * .3, s * (h - 1.4), EH + .1), w.p(t - d * .3, 0, EH + .1)], w.p(t - d * 5, 0, EH + 1), '#a0584e')
        w.box('paint', t - .16, t + .16, -.2, .2, RH + .3, RH + .75, TL)
def body(w, t0, t1, m0, m1, outer='lat', inner='open', gaps=(), door=(), found=-2.2, bay=3.9, under=()):
    """gaps = 벽 없이 뚫린 구간, door = 판문 구간(바깥벽), under = 기단 밑이 뚫린 구간(물길)"""
    M, h = w.M, w.h; o, inn, mid = -(h - 1.4), h - 1.4, 0.
    a = lambda u: t0 + m0 * u; b = lambda u: t1 + m1 * u
    n = max(1, round((t1 - t0) / bay)); T = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    ig = lambda t, G: any(g0 - .05 < t < g1 + .05 for g0, g1 in G)
    # 기단(가장자리 장대석 + 바닥)
    e = h - .75; seg = []; t = min(a(-e), a(e)); end = max(b(-e), b(e)); cuts = sorted(under)
    for u0, u1 in cuts: seg.append((t, u0, found)); seg.append((u0, u1, FL - .75)); t = u1
    seg.append((t, end, found))
    for s0, s1, y in seg:
        for s in (-1, 1):
            q0 = max(s0, a(s * e)) if s0 == seg[0][0] else s0; q1 = min(s1, b(s * e)) if s1 == end else s1; L = q1 - q0
            w.face('ashlar', q0, q1, s * e, y, FL, s)
        if y > found: M.out('gran', [w.p(s0, -e, y), w.p(s1, -e, y), w.p(s1, e, y), w.p(s0, e, y)], w.p((s0 + s1) / 2, 0, 9))
    for u0, u1 in cuts:
        for tt, d in ((u0, -1), (u1, 1)): M.out('ashlar', [w.p(tt, -e, found - 1), w.p(tt, e, found - 1), w.p(tt, e, FL - .7), w.p(tt, -e, FL - .7)], w.p(tt + d, 0, 0))
        k = u0 + .25
        while k < u1:
            for s in (-1, 1): w.box('dark', k - .04, k + .04, s * (e - .3) - .04, s * (e - .3) + .04, found - .6, FL - .7, faces='nsew')
            k += .3
        w.box('gran', (u0 + u1) / 2 - .25, (u0 + u1) / 2 + .25, -e, e, found - 1, FL - .7, faces='nsew')
    ts = MT['bfloor']['t']; q = [(a(-e), -e), (b(-e), -e), (b(e), e), (a(e), e)]
    M.out('bfloor', [w.p(t, u, FL) for t, u in q], w.p((t0 + t1) / 2, 0, -9), None, [(t / ts[0], u / ts[1]) for t, u in q])
    if m0 == 0: M.out('ashlar', [w.p(t0, -e, found), w.p(t0, e, found), w.p(t0, e, FL), w.p(t0, -e, FL)], w.p(t0 + 1, 0, 0))
    if m1 == 0: M.out('ashlar', [w.p(t1, -e, found), w.p(t1, e, found), w.p(t1, e, FL), w.p(t1, -e, FL)], w.p(t1 - 1, 0, 0))
    wh = EH + .3
    def pillar(t, u, r=.17): p = w.p(t, u, 0); c = (p[0], p[2]); M.cyl('paint', c, FL + .16 + w.y, wh + w.y, r, n=7, col=RD); M.obox('gran', c, (1, 0), .56, .56, FL + w.y, FL + .18 + w.y, taper=.8)
    def wallbay(k, t0, t1, u, n):                                 # 무늬 한 칸을 칸 길이에 맞춘다
        w.face(k, t0, t1, u, FL, wh, n, [(0, 0), (1, 0), (1, 1), (0, 1)])
    def sidewall(u, k_out, k_in, holes, doors):
        for t, tt in zip(T, T[1:]):
            c = (t + tt) / 2; x0, x1 = t, tt
            if t == T[0] and m0: x0 = a(u)
            if tt == T[-1] and m1: x1 = b(u)
            if x1 - x0 < .3 or ig(c, holes): 
                if ig(c, holes): w.box('paint', x0, x1, u - .1, u + .1, wh - .5, wh, GR)
                continue
            if ig(c, doors):
                for s in (-1, 1): w.face('door', x0 + .2, x1 - .2, u + s * .06, FL, wh - .5, s)
                w.box('paint', x0, x1, u - .12, u + .12, wh - .5, wh, GR); continue
            s = 1 if u > 0 else -1; wallbay(k_out, x0, x1, u + s * .14, s); wallbay(k_in, x0, x1, u - s * .1, -s)
    sidewall(o, outer, 'inn', gaps, door)
    if inner != 'open': sidewall(inn, inner, 'inn', gaps, door)
    for t in T:
        if a(o) - .1 <= t <= b(o) + .1 and ig(t, gaps) or ig(t, door): pillar(t, o, .16)
        elif a(o) <= t <= b(o): w.box('paint', t - .16, t + .16, o - .22, o + .16, FL, wh, RD, 'nsew')
        if inner == 'open':
            if a(mid) + .3 <= t <= b(mid) - .3 or not m0 or not m1: pillar(t, mid, .15)
            if a(inn) - .05 <= t <= b(inn) + .05: pillar(t, inn)
        elif a(inn) <= t <= b(inn): w.box('paint', t - .16, t + .16, inn - .16, inn + .22, FL, wh, RD, 'nsew')
    if inner == 'open':
        w.box('paint', a(inn), b(inn), inn - .11, inn + .11, wh - .42, wh, GR, 'nsewtb'); w.box('paint', t0, t1, -.1, .1, wh - .4, wh, GR, 'nsewtb')
    # 끝벽(문 옆 등 곧게 끊긴 끝)
    for m, t, d in ((m0, t0, -1), (m1, t1, 1)):
        if m == 0 and inner != 'open':
            for s in (-1, 1): M.out('inn', [w.p(t - d * .1, o, FL), w.p(t - d * .1, inn, FL), w.p(t - d * .1, inn, wh), w.p(t - d * .1, o, wh)], w.p(t - d * .1 - s, 0, 1), None, [(0, 0), (1, 0), (1, 1), (0, 1)])
def hall(M, axis, c, sgn, half, t0, t1, m0=0, m1=0, lift=0, ends=(1, 1), **k):
    w = Wing(M, axis, c, sgn, half, lift); body(w, t0, t1, m0, m1, **k); roof(w, t0, t1, m0, m1, ends)

m_ = lambda v: v / S
def rank():
    """근정전 품계석 24개(행각은 사용자가 만든 GLB를 그대로 쓴다)"""
    M = Mesh(MT); ox, oz = 1.2, 100.; X = lambda x: (x - ox) / S; Z = lambda z: (z - oz) / S
    # 품계석: 어도 양옆 12개씩
    for i in range(12):
        z = Z(66 + i * 5.3)
        for s in (-1, 1):
            x = X(1.2 + s * 10.6); M.box('gran', x - .31, x + .31, 0, .34, z - .26, z + .26); M.box('gran', x - .17, x + .17, .34, 1.02, z - .09, z + .09)
            f = -s; u = i / 12; q = [(x - .17, .36, z + .095), (x + .17, .36, z + .095), (x + .17, 1.0, z + .095), (x - .17, 1.0, z + .095)]; uv = [(u + .008, .03), (u + .075, .03), (u + .075, .97), (u + .008, .97)]
            M.quad('rank', *q, uv); M.quad('rank', *[(2 * x - a, b, 2 * z - c) for a, b, c in q], uv)
    M.save(OUT + 'place_경복궁_품계석.glb')

# ════ 돌난간·다리·담·나무 ════
def beast(M, c, y, r=.2):       # 엄지기둥 위 돌짐승(덩어리)
    M.cyl('gran', c, y, y + r * 1.5, r, r * .75, n=6, cap=True); M.cyl('gran', (c[0] + r * .25, c[1]), y + r * 1.4, y + r * 2.5, r * .62, r * .4, n=6, cap=True)
def post(M, c, y, f=(1, 0), h=1.05, an=True):
    M.obox('gran', c, f, .34, .34, y, y + h); M.obox('gran', c, f, .42, .42, y + h, y + h + .1)
    if an: beast(M, c, y + h + .1)
def rail(M, a, b, y, y2=None, ends=(1, 1), arch=0):        # 연잎 동자기둥 난간
    y2 = y if y2 is None else y2; L = math.dist(a, b); f = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); P = lambda s: (a[0] + f[0] * s, a[1] + f[1] * s); H = lambda s: y + (y2 - y) * s / L + arch * 4 * (s / L) * (1 - s / L)
    for on, s in zip(ends, (0, L)):
        if on: post(M, P(s), H(s), f)
    n = max(1, round(L / 1.15))
    for i in range(n):
        s = (i + .5) * L / n; c = P(s); h = H(s)
        M.obox('gran', c, f, .62, .3, h, h + .2, taper=.55, faces=''); M.obox('gran', c, f, .3, .2, h + .2, h + .38, faces=''); M.obox('gran', c, f, .3, .2, h + .38, h + .62, taper=2.1, faces='')
    k = max(1, round(L / 3)) if arch else 1
    for i in range(k): s0, s1 = L * i / k, L * (i + 1) / k; M.bar('gran', (*[P(s0)[0], H(s0) + .74], P(s0)[1]), (*[P(s1)[0], H(s1) + .74], P(s1)[1]), .26, .24)
    M.obox('gran', P(L / 2), f, L, .42, min(y, y2) - .12, min(y, y2) + .02) if not arch else None
def ico():
    p = (1 + 5 ** .5) / 2; V = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]; k = (1 + p * p) ** .5
    return [tuple(c / k for c in v) for v in V], [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
IV, IF = ico()
def blob(M, c, y, rx, ry, col):
    from mesh import lin
    g = M._s('leaf'); o = len(g['p']); a = rnd.random() * 6; ca, sa = math.cos(a), math.sin(a); L = [min(1, v * 1.7) for v in lin(col)]
    for X, Yy, Z in IV:
        k = rnd.uniform(.84, 1.14); x, z = X * ca - Z * sa, X * sa + Z * ca; g['p'].append((c[0] + x * rx * k, y + Yy * ry * k, c[1] + z * rx * k)); n = math.hypot(x / rx, Yy / ry, z / rx); g['n'].append((x / rx / n, Yy / ry / n, z / rx / n)); g['u'].append((x * rx * .45 + z * rx * .2, (Yy * ry + z * rx) * .45)); s = .62 + .38 * (Yy * .5 + .5); g['c'].append([v * s for v in L])
    for f in IF: g['i'] += [o + i for i in f]
def pine(M, c, y, h):
    a = rnd.random() * 6.28; t = (c[0] + math.cos(a) * h * .12, c[1] + math.sin(a) * h * .12); M.bar('paint', (c[0], y - .5, c[1]), (t[0], y + h * .85, t[1]), h * .045, h * .045, '#7a5440')
    for i in range(5): f = .5 + .12 * i; b = rnd.random() * 6.28; d = h * .2 * (1.2 - f) * (i < 4); blob(M, (c[0] + math.cos(a) * h * .12 * f + math.cos(b) * d, c[1] + math.sin(a) * h * .12 * f + math.sin(b) * d), y + h * f, h * .24 * (1.35 - f), h * .075, rnd.choice(['#3f6636', '#48703a', '#375a31']))
def plum(M, c, y, h):           # 물가 작은 활엽수
    M.bar('paint', (c[0], y - .3, c[1]), (c[0] + .2, y + h * .6, c[1]), h * .05, h * .05, '#5d4c40'); r = h * .34; cs = ['#7c8a3e', '#8d8a40', '#6f8240', '#9a7a3c']
    for i in range(4): a = i * 1.6 + rnd.random(); blob(M, (c[0] + math.cos(a) * r * .55 * (i > 0), c[1] + math.sin(a) * r * .55 * (i > 0)), y + h * (.78 if i == 0 else rnd.uniform(.55, .7)), r * (.8 if i else 1), h * .2, rnd.choice(cs))
def willow(M, c, y, h):
    M.cyl('paint', c, y - .5, y + h * .55, h * .045, h * .03, n=6, col='#5d5142')
    for i in range(7): a = i / 7 * 6.28 + rnd.random() * .5; d = h * .24; blob(M, (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d), y + h * rnd.uniform(.5, .6), h * .15, h * .34, rnd.choice(['#7f9a48', '#8aa552', '#728f42']))
    blob(M, c, y + h * .84, h * .26, h * .17, '#84a04c')
def rope(M, pts, yf):            # 낮은 줄 울타리
    q = None
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, round(L / 3.2))
        for i in range(n):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); y = yf(p); M.obox('paint', p, (1, 0), .09, .09, y - .3, y + .75, '#3d342c')
            if q: M.bar('paint', (q[0], q[2] + .62, q[1]), (p[0], y + .62, p[1]), .035, .035, '#8d8577')
            q = (*p, y)
def damjang(M, a, b, y0, y1=None, H=2.7, side=1):   # 궁 안 담: 사괴석 + 붉은 벽돌 + 기와
    y1 = y0 if y1 is None else y1; L = math.dist(a, b); f = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); r = (-f[1], f[0]); n = max(1, round(L / 9))
    for i in range(n):
        s0, s1 = L * i / n, L * (i + 1) / n; y = y0 + (y1 - y0) * (i + .5) / n; P = lambda s, u: (a[0] + f[0] * s + r[0] * u, a[1] + f[1] * s + r[1] * u); mid = P((s0 + s1) / 2, 0); C = (mid[0], y + 1, mid[1])
        for u in (-.3, .3):
            A, B = P(s0, u), P(s1, u)
            for k, ya, yb in (('wstone', y - 1.2, y + H * .66), ('brick', y + H * .66, y + H)):
                t = MT[k]['t']; M.out(k, [(A[0], ya, A[1]), (B[0], ya, B[1]), (B[0], yb, B[1]), (A[0], yb, A[1])], C, None, [(s0 / t[0], 0), (s1 / t[0], 0), (s1 / t[0], (yb - ya) / t[1]), (s0 / t[0], (yb - ya) / t[1])])
        for s in (s0, s1): A, B = P(s, -.3), P(s, .3); M.out('wstone', [(A[0], y - 1, A[1]), (B[0], y - 1, B[1]), (B[0], y + H, B[1]), (A[0], y + H, A[1])], C)
        e0, e1 = s0 - .05, s1 + .05; T = MT['roof']['t']
        for u in (-1, 1):
            q = [P(e0, u * .62), P(e1, u * .62), P(e1, 0), P(e0, 0)]; yy = [y + H, y + H, y + H + .42, y + H + .42]; M.out('roof', [(p[0], h, p[1]) for p, h in zip(q, yy)], (mid[0], y, mid[1]), None, [(e0, 0), (e1, 0), (e1, .3), (e0, .3)])
            M.out('mak', [(q[0][0], y + H - .14, q[0][1]), (q[1][0], y + H - .14, q[1][1]), (q[1][0], y + H + .06, q[1][1]), (q[0][0], y + H + .06, q[0][1])], C, None, [(e0 / 1.44, 0), (e1 / 1.44, 0), (e1 / 1.44, .9), (e0 / 1.44, .9)])
            for j in range(int((e1 - e0) / .4) + 1): p, p2 = P(e0 + .1 + j * .4, u * .62), P(e0 + .1 + j * .4, u * .08); M.bar('rib', (p[0], y + H + .05, p[1]), (p2[0], y + H + .43, p2[1]), .15, .1)
        q = [P(e0, -.62), P(e1, -.62), P(e1, .62), P(e0, .62)]; M.out('paint', [(p[0], y + H - .02, p[1]) for p in q], (mid[0], y + 9, mid[1]), WD)
        A, B = P(e0, 0), P(e1, 0); M.bar('paint', (A[0], y + H + .5, A[1]), (B[0], y + H + .5, B[1]), .24, .26, TL)
def gate1(M, c, f, y, w=2.5, H=3.1):       # 담에 난 작은 기와문. f = 담 방향
    r = (-f[1], f[0]); P = lambda s, u: (c[0] + f[0] * s + r[0] * u, c[1] + f[1] * s + r[1] * u)
    for s in (-1, 1):
        M.obox('gran', P(s * w / 2, 0), f, .5, .9, y - .8, y + .16); M.obox('paint', P(s * w / 2, 0), f, .26, .3, y + .1, y + H, RD)
        A = P(s * (w / 2 - .16), .55); M.obox('door', P(s * (w / 2 - .18), .62), r, 1.05, .07, y + .15, y + H - .45)   # 열린 문짝
    M.obox('paint', c, f, w + .3, .3, y + H - .36, y + H, GR); M.obox('gran', c, f, w, .9, y - .8, y + .08)
    L = w + 1.5; Q = lambda s, u, h: (lambda p: (p[0], h, p[1]))(P(s, u)); C = (c[0], y + H, c[1])
    for u in (-1, 1):
        M.out('roof', [Q(-L / 2, u * 1.15, y + H + .1), Q(L / 2, u * 1.15, y + H + .1), Q(L / 2, 0, y + H + .95), Q(-L / 2, 0, y + H + .95)], C, None, [(0, 0), (L, 0), (L, .55), (0, .55)]); M.out('mak', [Q(-L / 2, u * 1.15, y + H - .08), Q(L / 2, u * 1.15, y + H - .08), Q(L / 2, u * 1.15, y + H + .16), Q(-L / 2, u * 1.15, y + H + .16)], C, None, [(0, 0), (L / 1.44, 0), (L / 1.44, .9), (0, .9)])
        for j in range(int(L / .36)): s = -L / 2 + .2 + j * .36; M.bar('rib', Q(s, u * 1.15, y + H + .16), Q(s, u * .1, y + H + .97), .16, .12)
        for e in (-1, 1): M.bar('paint', Q(e * L / 2, u * 1.15, y + H + .25), Q(e * L / 2, 0, y + H + 1.05), .22, .26, TL); M.out('paint', [Q(e * (L / 2 - .1), u * 1., y + H), Q(e * (L / 2 - .1), 0, y + H), Q(e * (L / 2 - .1), 0, y + H + .85), Q(e * (L / 2 - .1), u * 1., y + H + .1)], C, WD)
    M.out('rafter', [Q(-L / 2, -1.15, y + H - .06), Q(L / 2, -1.15, y + H - .06), Q(L / 2, 1.15, y + H - .06), Q(-L / 2, 1.15, y + H - .06)], (c[0], y + 99, c[1])); M.bar('paint', Q(-L / 2, 0, y + H + 1.12), Q(L / 2, 0, y + H + 1.12), .3, .36, TL)
def bank(M, ring, y_top, y_bot, k='ashlar', rim=.55, cope=True):   # 연못 둘레 돌벽(안쪽을 본다) + 갓돌
    n = len(ring); cx = sum(p[0] for p in ring) / n; cz = sum(p[1] for p in ring) / n; u = 0
    ar = sum(ring[i][0] * ring[(i + 1) % n][1] - ring[(i + 1) % n][0] * ring[i][1] for i in range(n)); sg = 1 if ar > 0 else -1
    nor = []
    for i in range(n): a, b = ring[i], ring[(i + 1) % n]; L = math.dist(a, b) or 1; nor.append(((b[1] - a[1]) / L * sg, -(b[0] - a[0]) / L * sg))   # 바깥쪽
    off = lambda d: [(lambda p, m, q: (p[0] + (m[0] + q[0]) * d / max(.5, 1 + m[0] * q[0] + m[1] * q[1]), p[1] + (m[1] + q[1]) * d / max(.5, 1 + m[0] * q[0] + m[1] * q[1])))(ring[i], nor[i - 1], nor[i]) for i in range(n)]
    O2 = off(rim); T = MT[k]['t']
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]; L = math.dist(a, b); nx, nz = nor[i]; mid = ((a[0] + b[0]) / 2 + nx, (y_top + y_bot) / 2, (a[1] + b[1]) / 2 + nz)
        M.out(k, [(a[0], y_bot, a[1]), (b[0], y_bot, b[1]), (b[0], y_top, b[1]), (a[0], y_top, a[1])], mid, None, [(u / T[0], (y_bot - y_top) / T[1]), ((u + L) / T[0], (y_bot - y_top) / T[1]), ((u + L) / T[0], 0), (u / T[0], 0)]); u += L
        if cope:
            c, d = O2[(i + 1) % n], O2[i]; M.out('gran', [(a[0], y_top, a[1]), (b[0], y_top, b[1]), (c[0], y_top, c[1]), (d[0], y_top, d[1])], (mid[0], -99, mid[2])); M.out('gran', [(d[0], y_top - .5, d[1]), (c[0], y_top - .5, c[1]), (c[0], y_top, c[1]), (d[0], y_top, d[1])], (a[0] - nx, y_top, a[1] - nz))
    return off
def isle(M, ring, y_top, y_bot, k='ashlar', top='grass'):
    n = len(ring); cx = sum(p[0] for p in ring) / n; cz = sum(p[1] for p in ring) / n; u = 0; T = MT[k]['t']
    for i in range(n): a, b = ring[i], ring[(i + 1) % n]; L = math.dist(a, b); M.out(k, [(a[0], y_bot, a[1]), (b[0], y_bot, b[1]), (b[0], y_top, b[1]), (a[0], y_top, a[1])], (cx, 0, cz), None, [(u / T[0], (y_bot - y_top) / T[1]), ((u + L) / T[0], (y_bot - y_top) / T[1]), ((u + L) / T[0], 0), (u / T[0], 0)]); u += L
    if top: M.poly(top, ring, y_top)

def pond():
    """경회지: 둘레 돌벽·물·동쪽 다리 셋·담과 문·하향정·나무(섬과 난간은 사용자가 만든 경회루바닥면 GLB)"""
    M = Mesh(MT); ox, oz = Y.L2R(*Y.GF_C); H0 = Y.H_ISLE; c, s = math.cos(math.radians(Y.AX)), math.sin(math.radians(Y.AX))
    def L(p): x, z = p[0] - ox, p[1] - oz; return ((c * x + s * z) / S, (-s * x + c * z) / S)   # raw → 모델(축에 맞춤)
    yy = lambda h: (h - H0) / S; yb, yw, yd = yy(Y.H_POND) + .06, yy(Y.H_WATER), yy(Y.H_BED)
    P = [L(p) for p in Y.POND]; off = bank(M, P, yb, yd - .3); M.poly('water', off(.05), yw)
    x1 = 22.7 * Y.GF_S / S; q = lambda a, b, d, e: [(a, d), (b, d), (b, e), (a, e)]
    # 다리
    xe = lambda z: P[1][0] + (P[2][0] - P[1][0]) * (z - P[1][1]) / (P[2][1] - P[1][1]); BZ = []
    for py, w in Y.BRIDGE_PY: z = L(Y.V2R(2380, py))[1]; BZ.append((z, w))
    e = .32
    for z, w in BZ:
        a, b = x1 - .1, xe(z) + .75; M.box('slab', a, b, -.42, .1, z - w / 2, z + w / 2, faces='nswtb'); M.quad('slab', (b, .1, z + w / 2), (b + 1.3, yb - .03, z + w / 2), (b + 1.3, yb - .03, z - w / 2), (b, .1, z - w / 2), [(0, 0), (.6, 0), (.6, 1), (0, 1)])   # 물가 쪽 끝은 완만한 경사(턱이 있으면 못 올라선다)
        M.poly('gran', q(a, b, z - .22, z + .22), .115)
        for t in (.3, .68):
            for u in (-w / 2 + .5, w / 2 - .5): M.obox('gran', (a + (b - a) * t, z + u), (1, 0), .55, .6, yd - .3, -.4)
            M.box('gran', a + (b - a) * t - .3, a + (b - a) * t + .3, -.75, -.4, z - w / 2 + .1, z + w / 2 - .1, faces='nsewb')
        for u in (-w / 2 + .2, w / 2 - .2): rail(M, (x1 + .3, z + u), (xe(z) + .4, z + u), .1)
    for r in (-1, 1):                                          # 서쪽 작은 섬 둘(사용자 GLB) 위 소나무
        for i in range(5): pine(M, ((-73.4 + rnd.uniform(-2, 2)) * Y.GF_S / S, (r * 19.9 + (i - 2) * 4) * Y.GF_S / S), (Y.GF_Y + 1.7 * Y.GF_S - H0) / S, rnd.uniform(7, 9.5))
    # 동쪽 담과 문(다리 앞마다), 북쪽 담
    dx = 2.4; W = lambda z: (xe(z) + dx, z); ztop = P[1][1] - 5.0; za = ztop
    for z, w in BZ: damjang(M, W(za), W(z - 1.6), yb); gate1(M, W(z), (0, 1), yb + .06); za = z + 1.6
    damjang(M, W(za), W(P[2][1] + 1), yb); damjang(M, (P[0][0] - 1, P[0][1] - 5.0), W(ztop), yb)
    # 하향정(북쪽 물가 육모정자)
    hc = L(Y.V2R(1643, 3383)); M.cyl('gran', hc, yd, yb + .1, 1.9, n=6, cap=True); M.cyl('paint', hc, yb + .55, yb + .7, 1.75, n=6, col='#7a4a34', cap=True)
    for i in range(6): a = i / 6 * 6.2832; M.cyl('paint', (hc[0] + math.cos(a) * 1.6, hc[1] + math.sin(a) * 1.6), yb, yb + 2.9, .09, n=6, col=RD)
    M.cyl('roof', hc, yb + 2.8, yb + 4.4, 2.75, .12, n=6); M.cyl('mak', hc, yb + 2.62, yb + 2.84, 2.75, n=6); M.cyl('paint', hc, yb + 2.6, yb + 2.62, 2.7, n=6, col=WD, cap=True); M.cyl('paint', hc, yb + 4.3, yb + 5, .2, .1, n=6, col=TL)
    # 버드나무, 줄 울타리
    for t in (.12, .36, .62, .88): willow(M, (P[0][0] - 2.4 + (P[3][0] - P[0][0]) * t, P[0][1] + (P[3][1] - P[0][1]) * t), yb - .1, rnd.uniform(7.5, 10))
    for t in (.1, .3, .55, .8): willow(M, (P[3][0] + (P[2][0] - P[3][0]) * t, P[3][1] + (P[2][1] - P[3][1]) * t + 2.4), yb - .1, rnd.uniform(6.5, 9))
    o = off(4.4); rope(M, [(o[0][0], P[0][1]), o[3], (P[2][0], o[2][1])], lambda p: yb - .06)
    M.save(OUT + 'place_경복궁_경회지.glb')

def yeongje():
    """금천(돌 물길). 영제교는 사용자가 만든 GLB를 쓴다"""
    M = Mesh(MT); ox, oz = 1.0, (Y.GEUM[2] + Y.GEUM[3]) / 2; X = lambda x: (x - ox) / S; Z = lambda z: (z - oz) / S; bed = (Y.H_GEUM - Y.H_GJM) / S + .12
    x0, x1, z0, z1 = X(Y.GEUM[0]), X(Y.GEUM[1]), Z(Y.GEUM[2]), Z(Y.GEUM[3]); W0, W1, E0, E1 = X(-73.9), X(-10.2), X(12.2), X(78.8); T = MT['slab']['t']
    q = lambda a, b, d, e: [(a, d), (b, d), (b, e), (a, e)]
    M.poly('slab', q(x0, x1, z0, z1), bed); M.poly('wshal', q(x0, x1, z0, z1), bed + .16)
    for z, d in ((z0, -1), (z1, 1)): M.out('ashlar', [(x0, bed - .4, z), (x1, bed - .4, z), (x1, .06, z), (x0, .06, z)], (0, 0, z + d), None, [(x0 / 4.4, 0), (x1 / 4.4, 0), (x1 / 4.4, (.46 - bed) / 2.2), (x0 / 4.4, (.46 - bed) / 2.2)])
    for x, d in ((x0, -1), (x1, 1)): M.out('ashlar', [(x, bed - .4, z0), (x, bed - .4, z1), (x, .06, z1), (x, .06, z0)], (x + d, 0, 0))
    for a, b in ((x0, W0 - 9.2), (W0, W1 + .3), (E0 - .3, E1), (E1 + 9.6, x1)):
        for z, d in ((z0, -1), (z1, 1)): M.box('gran', a, b, -.4, .08, min(z, z + d * .5), max(z, z + d * .5))
    # 잔디 띠와 나무(물길 양옆), 바깥 테두리돌
    for a, b in ((W0 + .2, W1 - .6), (E0 + .6, E1 - .2)):
        for z, d in ((z0, -1), (z1, 1)):
            e = z + d * 3.7; M.poly('grass', q(a, b, min(z + d * .5, e), max(z + d * .5, e)), .07); rope(M, [(a + .5, e), (b - .5, e)], lambda p: 0)
            n = 6
            for i in range(n): plum(M, (a + (b - a) * (i + .5) / n + rnd.uniform(-1.5, 1.5), z + d * rnd.uniform(1.6, 2.8)), .05, rnd.uniform(3.2, 4.8))
    for x, z, r in ((W1 - 3.4, z0 - .1, 0), (W1 - 3.4, z1 + .1, 1), (E0 + 3.4, z0 - .1, 0), (E0 + 3.4, z1 + .1, 1)):   # 물가를 내려다보는 천록 넷
        M.obox('gran', (x, z), (1, 0), 1.3, .62, .06, .22); M.obox('gran', (x, z), (1, 0), 1.0, .5, .22, .62, taper=.8); M.obox('gran', (x + (.42 if x < 0 else -.42), z), (1, 0), .46, .44, .5, .98, taper=.72)
    for x, d in ((X(-74.6), 1), (X(79.4), -1)):                # 행각 기단에 난 물길 구멍(어두운 홍예 두 개와 돌 테)
        for z in (-1.75, 1.75):
            for w, h, o, k, c in ((1.5, 1.75, .06, 'gran', None), (1.2, 1.5, .1, 'paint', '#191b1c')):
                p = [(z - w, bed), (z + w, bed)] + [(z + math.cos(t / 8 * math.pi) * w, bed + h - .75 + math.sin(t / 8 * math.pi) * .75) for t in range(9)]
                for t in range(1, len(p) - 1): M.out(k, [(x + d * o, p[0][1], p[0][0]), (x + d * o, p[t][1], p[t][0]), (x + d * o, p[t + 1][1], p[t + 1][0])] + [(x + d * o, p[t + 1][1], p[t + 1][0])], (x - d, 0, z), c)
    M.save(OUT + 'place_경복궁_금천.glb')

def hyang():
    """향원지: 둘레 자연석·물·둥근 섬(향원정·취향교는 따로 올리는 GLB)"""
    M = Mesh(MT); cx, cz, R = Y.HISLE; L = lambda p: ((p[0] - cx) / S, (p[1] - cz) / S); yy = lambda h: (h - Y.HY_ISLE) / S; yb, yw, yd = yy(Y.HY_BANK) + .05, yy(Y.HY_WATER), yy(Y.HY_BED)
    P = [L(p) for p in Y.HPOND]; off = bank(M, P, yb, yd - .3, 'rubble', rim=.7, cope=False); o = off(2.6); n = len(P); i0 = off(.0)
    M.poly('water', off(.05), yw)
    for i in range(n):
        a, b, c, d = i0[i], i0[(i + 1) % n], o[(i + 1) % n], o[i]; M.out('grass', [(a[0], yb, a[1]), (b[0], yb, b[1]), (c[0], yb - .02, c[1]), (d[0], yb - .02, d[1])], (a[0], -99, a[1]), None, [(p[0] / 3, p[1] / 3) for p in (a, b, c, d)])
        M.out('grass', [(d[0], yb - .6, d[1]), (c[0], yb - .6, c[1]), (c[0], yb - .02, c[1]), (d[0], yb - .02, d[1])], (a[0], 0, a[1]))
    r = R / S; ring = [(math.cos(i / 28 * 6.2832) * r, math.sin(i / 28 * 6.2832) * r) for i in range(28)]; isle(M, ring, .04, yd - .3, 'rubble')
    in_ = [(p[0] * .52, p[1] * .52) for p in ring]; M.poly('slab', in_, .055)
    kx, kz, u, kt, _ = Y.chwi(); e = L((kx - u[0] * 12.5 * S, kz - u[1] * 12.5 * S)); h = yy(kt)      # 취향교에서 섬으로 내려서는 디딤돌
    for i in (2, 1): M.obox('gran', (e[0] - u[0] * (.2 + .45 * (3 - i)), e[1] - u[1] * (.2 + .45 * (3 - i))), u, .5, 2.6, -.2, .04 + (h - .04) * i / 3)
    M.obox('gran', (e[0] + u[0] * .5, e[1] + u[1] * .5), u, 1.9, 2.5, -.2, h - .16)                                # 다리 끝을 받치는 돌
    k = 0
    for i in range(n):
        a, b = off(1.7)[i], off(1.7)[(i + 1) % n]; d = math.dist(a, b); m = int(d / 9)
        for j in range(m):
            t = (j + .5) / m; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if math.dist(p, L((kx + u[0] * 21, kz + u[1] * 21))) < 5: continue
            (willow if k % 4 == 1 else plum if k % 4 else pine)(M, p, yb - .1, rnd.uniform(5, 8)); k += 1
    M.save(OUT + 'place_경복궁_향원지.glb')

def stream():
    """북쪽 물길: 땅을 따라 내려가는 좁은 돌 도랑. 높이는 ground.stream_h와 같다"""
    from ground import stream_line
    M = Mesh(MT); Q = stream_line(); ox, oz, H0 = Y.STREAM_O; w = Y.STREAM_W / 2 / S; pts = [((x - ox) / S, (h - H0) / S, (z - oz) / S) for x, z, h in Q]; n = len(pts); N = []
    for i in range(n): a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[2] - a[2]); N.append((-(b[2] - a[2]) / l, (b[0] - a[0]) / l))
    at = lambda i, u, y: (pts[i][0] + N[i][0] * u, pts[i][1] + y, pts[i][2] + N[i][1] * u); s = 0; D = Y.STREAM_D / S
    for i in range(n - 1):
        l = math.dist(pts[i][::2], pts[i + 1][::2]); s1 = s + l
        def band(k, u0, y0, u1, y1, cen, t):
            L = math.hypot(u1 - u0, y1 - y0); M.out(k, [at(i, u0, y0), at(i + 1, u0, y0), at(i + 1, u1, y1), at(i, u1, y1)], at(i, *cen), None, [(s / t[0], 0), (s1 / t[0], 0), (s1 / t[0], L / t[1]), (s / t[0], L / t[1])])
        band('water', -w, -D + .55, w, -D + .55, (0, -99), (9, 9))
        for g in (-1, 1): band('rubble', g * w, -D, g * w, .07, (g * 9, 0), MT['rubble']['t']); band('gran', g * w, .07, g * (w + .45), .07, (0, -99), (1.5, 1.5)); band('gran', g * (w + .45), -.4, g * (w + .45), .07, (0, 0), (1.5, 1.5)); band('grass', g * (w + .45), .03, g * (w + 1.5), -.02, (0, -99), (3, 3))
        s = s1
    for (x, z) in Y.STREAM_BR:                                 # 작은 돌다리
        i = min(range(n - 1), key=lambda i: math.dist((Q[i][0], Q[i][1]), (x, z))); a, b = pts[i], pts[i + 1]; f = (-N[i][0], -N[i][1]); M.obox('slab', (a[0], a[2]), f, w * 2 + 1.6, 3.6, a[1] - .2, a[1] + .14)
    M.save(OUT + 'place_경복궁_북쪽물길.glb')

if __name__ == '__main__':
    A = sys.argv[1:]
    for f in (rank, pond, yeongje, hyang, stream):
        if not A or f.__name__ in A: rnd.seed(5); f()
