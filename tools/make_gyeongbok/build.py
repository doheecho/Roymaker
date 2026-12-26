"""경복궁 행각·연못·물길 GLB → models/place_경복궁_*.glb   (python3 tools/make_gyeongbok/build.py)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as Y, tex
from mesh import Mesh
from ground import base
S = Y.S; OUT = os.environ.get('OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../models/')
MT = tex.mats(); RD = '#8c3a2e'; WD = '#5a2620'; GR = '#4a7a62'; ST = '#c2b9a8'; TL = '#363b41'; TL2 = '#474d54'
rnd = random.Random(5); OPEN = []
DAN = dict(p=RD, g=GR, r='rafter', i='inn', e='#a0584e', w=WD, end='inn', cut=0); NAM = dict(p='#8a6848', g='#92704e', r='rafterw', i='hbi', e='#cfc8bc', w='#7a5940', end='hbg', cut=1.85); STY = dict(DAN)      # 단청 / 백골(단청 없는 나무). cut = 바깥벽 아래쪽이 기둥을 덮는 높이
def style(k): STY.clear(); STY.update(k)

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
PF = [(1, 0), (.83, .07), (.66, .22), (.5, .37), (.33, .53), (.16, .76), (0, 1)]    # 지붕 곡선(국가유산청 모델 행각 단면): 처마에서 용마루까지 (옆 거리 비율, 높이 비율)
def yy_(h):
    f = lambda q: next(EH + (RH - .12 - EH) * (b1 + (a1 - b1) * (q / h - b0) / (a0 - b0)) for (a0, a1), (b0, b1) in zip(PF, PF[1:]) if q / h >= b0 - 1e-9)
    return lambda q: f(min(h, max(0, abs(q))))
def roof(w, t0, t1, m0, m1, ends=(1, 1)):
    M, h = w.M, w.h; yy = yy_(h); U = [f * h for f, _ in PF]; E = lambda u: (t0 + m0 * u, t1 + m1 * u)
    def strip(k, ua, ya, ub, yb, up, col=None, v0=0):           # 두 u 사이 면
        (a0, a1), (b0, b1) = E(ua), E(ub); L = math.hypot(ub - ua, yb - ya); s = MT[k].get('t', (1, 1))
        q = [w.p(a0, ua, ya), w.p(a1, ua, ya), w.p(b1, ub, yb), w.p(b0, ub, yb)]; uv = [(a0 / s[0], v0 / s[1]), (a1 / s[0], v0 / s[1]), (b1 / s[0], (v0 + L) / s[1]), (b0 / s[0], (v0 + L) / s[1])]
        M.out(k, q, w.p((a0 + a1) / 2, (ua + ub) / 2, -1e3 if up else 1e3), col, uv); return v0 + L
    for s in (-1, 1):
        v = 0
        for qa, qb in zip(U, U[1:]): v = strip('roof', s * qa, yy(qa), s * qb, yy(qb), True, None, v)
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
            pts = sorted({q for q in [hi, lo] + U[1:-1:2] if lo - 1e-6 <= q <= hi + 1e-6}, reverse=True); v = 0
            for a, b in zip(pts, pts[1:]):
                L = math.hypot(a - b, yy(a) - yy(b)); A, B = [w.p(t + e, s * a, yy(a) + f) for e, f in ((-.1, 0), (0, .1), (.1, 0))], [w.p(t + e, s * b, yy(b) + f) for e, f in ((-.1, 0), (0, .1), (.1, 0))]
                for j in (0, 1): M.out('rib', [A[j], A[j + 1], B[j + 1], B[j]], w.p(t, s * (a + b) / 2, yy(a) - 3), None, [(j / 2, v / 2.6), (j / 2 + .5, v / 2.6), (j / 2 + .5, (v + L) / 2.6), (j / 2, (v + L) / 2.6)])
                v += L
    for s in (-1, 1):                                            # 막새, 처마 밑 서까래
        a0, a1 = E(s * h); M.out('mak', [w.p(a0, s * h, EH - .2), w.p(a1, s * h, EH - .2), w.p(a1, s * h, EH + .13), w.p(a0, s * h, EH + .13)], w.p((a0 + a1) / 2, 0, EH), None, [(a0 / 1.44, 0), (a1 / 1.44, 0), (a1 / 1.44, .92), (a0 / 1.44, .92)])
        q = h - 1.75; b0, b1 = E(s * q); M.quad(STY['r'], w.p(a0, s * h, EH - .2), w.p(a1, s * h, EH - .2), w.p(b1, s * q, EH + .32), w.p(b0, s * q, EH + .32), [(a0 / 1.44, 0), (a1 / 1.44, 0), (b1 / 1.44, 1), (b0 / 1.44, 1)])
    r0, r1 = t0, t1; w.box('paint', r0 - (.0 if m0 else .1), r1 + (.0 if m1 else .1), -.2, .2, RH - .3, RH + .28, TL); w.box('paint', r0, r1, -.27, .27, RH + .28, RH + .36, TL2)
    seg = [(h, .66 * h), (.66 * h, .33 * h), (.33 * h, 0)]
    for e, (t, m, on) in enumerate(((t0, m0, ends[0]), (t1, m1, ends[1]))):
        d = -1 if e == 0 else 1
        if m:                                                    # 모서리 추녀마루(바깥으로 꺾인 쪽)
            for s in (-1, 1):
                for qa, qb in seg:
                    if d * m * s > 0: M.bar('paint', w.p(t + m * s * qa, s * qa, yy(qa) + .14), w.p(t + m * s * qb, s * qb, yy(qb) + .14), .3, .34, TL)
            continue
        if not on: continue
        for s in (-1, 1):                                        # 맞배 끝: 박공널 + 내림마루
            for qa, qb in seg: M.bar('paint', w.p(t + d * .04, s * qa, yy(qa) - .2), w.p(t + d * .04, s * qb, yy(qb) - .2), .1, .4, STY['w']); M.bar('paint', w.p(t - d * .15, s * qa, yy(qa) + .13), w.p(t - d * .15, s * qb, yy(qb) + .13), .32, .3, TL)
        for s in (-1, 1): M.out('paint', [w.p(t - d * .3, 0, RH - .4), w.p(t - d * .3, s * h * .33, yy(h * .33) - .2), w.p(t - d * .3, s * (h - 1.4), EH + .1), w.p(t - d * .3, 0, EH + .1)], w.p(t - d * 5, 0, EH + 1), STY['e'])
        w.box('paint', t - .16, t + .16, -.2, .2, RH + .3, RH + .75, TL)
def body(w, t0, t1, m0, m1, outer='lat', inner='open', gaps=(), door=(), found=-2.2, bay=3.9, under=()):
    """gaps = 벽 없이 뚫린 구간, door = 판문 구간(바깥벽), under = 기단 밑이 뚫린 구간(물길)"""
    M, h = w.M, w.h; o, inn, mid = -(h - 1.4), h - 1.4, 0.; cut = STY['cut'] or (1.72 if outer == 'dg' else 0)      # 사고석 화방벽이 기둥 아래를 덮는다
    for m, t in ((m0, t0), (m1, t1)):                         # 바깥 모서리 굵은 기둥
        if m and cut and w.ax == 'x': c_ = w.p(t + m * o, o, 0); M.obox('gran', (c_[0], c_[2]), (1, 0), .62, .62, w.y - .3, FL + w.y + .12); M.obox('paint', (c_[0], c_[2]), (1, 0), .4, .4, FL + w.y + .1, EH + .3 + w.y, STY['p'])
    a = lambda u: t0 + m0 * u; b = lambda u: t1 + m1 * u
    n = max(1, round((t1 - t0) / bay)); T = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    if len(T) > 1:                                             # 문 자리를 가장 가까운 기둥 칸에 맞춘다
        near = lambda g: min(zip(T, T[1:]), key=lambda k: abs((k[0] + k[1] - g[0] - g[1]) / 2)); gaps = [near(g) for g in gaps]; door = [near(g) for g in door]
        for g in gaps: OPEN.append((w.ax, w.c, (g[0] + g[1]) / 2))
    ig = lambda t, G: any(g0 - .05 < t < g1 + .05 for g0, g1 in G)
    # 기단(가장자리 장대석 + 바닥)
    e = h - .75; seg = []; t = min(a(-e), a(e)); end = max(b(-e), b(e)); cuts = sorted(under)
    for u0, u1 in cuts: seg.append((t, u0, found)); seg.append((u0, u1, FL - .75)); t = u1
    seg.append((t, end, found))
    for s0, s1, y in seg:
        for s in (-1, 1):
            q0 = max(s0, a(s * e)) if s0 == seg[0][0] else s0; q1 = min(s1, b(s * e)) if s1 == end else s1; L = q1 - q0
            t = q0                                             # 경사 발판이 닿는 자리는 기단 앞면을 튼다
            for g0, g1 in sorted(gaps):
                a_, b_ = max(q0, g0 + .25), min(q1, g1 - .25)
                if b_ <= a_: continue
                if a_ > t: w.face('ashlar', t, a_, s * e, y, FL, s)
                t = b_
            if q1 > t: w.face('ashlar', t, q1, s * e, y, FL, s)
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
    top = FL + w.y; rl = top * 2.6                               # 통로(문 자리) 앞뒤 경사 발판(거리뷰의 경성전 서쪽 통로·유화문 앞). 계단은 게임에서 벽으로 잡히기 쉽다
    for g0, g1 in gaps:
        a_, b_ = g0 + .25, g1 - .25; rk = STY.get('ramp', 'slab'); ts = MT[rk]['t']
        for s in (-1, 1):
            y0, u0, u1 = -w.y - .02, s * (e + rl), s * (e - .05); M.out(rk, [w.p(a_, u0, y0), w.p(b_, u0, y0), w.p(b_, u1, FL + .01), w.p(a_, u1, FL + .01)], w.p((a_ + b_) / 2, 0, -99), None, [(0, 0), ((b_ - a_) / ts[0], 0), ((b_ - a_) / ts[0], rl / ts[1]), (0, rl / ts[1])])
            for q, d in ((a_, -1), (b_, 1)): M.out('gran', [w.p(q, u0, y0), w.p(q, u1, y0), w.p(q, u1, FL + .01), w.p(q, u0, y0 + .001)], w.p(q - d, (u0 + u1) / 2, 0))
    wh = EH + .3
    def pillar(t, u, r=.17): p = w.p(t, u, 0); c = (p[0], p[2]); M.cyl('paint', c, FL + .16 + w.y, wh + w.y, r, n=7, col=STY['p']); M.obox('gran', c, (1, 0), .56, .56, FL + w.y, FL + .18 + w.y, taper=.8)
    def wallbay(k, t0, t1, u, n):                                 # 무늬 한 칸을 칸 길이에 맞춘다
        w.face(k, t0, t1, u, FL, wh, n, [(0, 0), (1, 0), (1, 1), (0, 1)])
    def sidewall(u, k_out, k_in, holes, doors):
        for bi, (t, tt) in enumerate(zip(T, T[1:])):
            c = (t + tt) / 2; x0, x1 = t, tt
            if t == T[0] and m0: x0 = a(u)
            if tt == T[-1] and m1: x1 = b(u)
            if x1 - x0 < .3 or ig(c, holes): 
                if ig(c, holes): w.box('paint', x0, x1, u - .1, u + .1, wh - .5, wh, STY['g'])
                continue
            if ig(c, doors):
                for s in (-1, 1): w.face('door', x0 + .2, x1 - .2, u + s * .06, FL, wh - .5, s)
                w.box('paint', x0, x1, u - .12, u + .12, wh - .5, wh, STY['g']); continue
            s = 1 if u > 0 else -1; wallbay(k_out if isinstance(k_out, str) else k_out[bi % len(k_out)], x0, x1, u + s * .14, s); wallbay(k_in, x0, x1, u - s * .1, -s)
    sidewall(o, outer, STY['i'], gaps, door)
    if inner != 'open': sidewall(inn, inner, STY['i'], gaps, door)
    for t in T:
        if a(o) - .1 <= t <= b(o) + .1 and ig(t, gaps) or ig(t, door): pillar(t, o, .16)
        elif a(o) <= t <= b(o): w.box('paint', t - .16, t + .16, o - .22, o + .16, FL + (0 if (abs(t - T[0]) < .1 and not m0) or (abs(t - T[-1]) < .1 and not m1) else cut), wh, STY['p'], 'nsew')
        if inner == 'open':
            if a(mid) + .3 <= t <= b(mid) - .3 or not m0 or not m1: pillar(t, mid, .15)
            if a(inn) - .05 <= t <= b(inn) + .05: pillar(t, inn)
        elif a(inn) <= t <= b(inn): w.box('paint', t - .16, t + .16, inn - .16, inn + .22, FL, wh, STY['p'], 'nsew')
    if inner == 'open':
        w.box('paint', a(inn), b(inn), inn - .11, inn + .11, wh - .42, wh, STY['g'], 'nsewtb'); w.box('paint', t0, t1, -.1, .1, wh - .4, wh, STY['g'], 'nsewtb')
    # 끝벽(문 옆 등 곧게 끊긴 끝)
    for m, t, d in ((m0, t0, -1), (m1, t1, 1)):
        if m == 0 and inner != 'open':
            for s in (-1, 1): M.out(STY['end'], [w.p(t - d * .1, o, FL), w.p(t - d * .1, inn, FL), w.p(t - d * .1, inn, wh), w.p(t - d * .1, o, wh)], w.p(t - d * .1 - s, 0, 1), None, [(0, 0), (1, 0), (1, 1), (0, 1)])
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

def stairs(M, L, spec, yy):      # 연못 물가 돌계단: 땅 비탈(apply_map.py) 위에 얹는다
    for p, n, w, l, h0, h1 in spec:
        a, b = L(p), L((p[0] + n[0], p[1] + n[1])); f = (b[0] - a[0], b[1] - a[1]); d = math.hypot(*f); f = (f[0] / d, f[1] / d); k = 11; st = l / k / S; W = w / S
        for i in range(k):
            y = yy(h0 + (h1 - h0) * i / k) + .02; c = (a[0] + f[0] * st * (i + .5), a[1] + f[1] * st * (i + .5)); M.obox('gran', c, f, st + .04, W, yy(h0 + (h1 - h0) * (i + 1) / k) - .1, y)
        for s_ in (-1, 1):
            q = (a[0] + f[0] * l / S * .42 - f[1] * s_ * (W / 2 + .16), a[1] + f[1] * l / S * .42 + f[0] * s_ * (W / 2 + .16)); M.obox('ashlar', q, f, l / S * .84, .34, yy(h1) - .5, yy(h0) - .55)
def low(eh=3.75, rh=6.35): global EH, RH; EH, RH = eh, rh
def frame(n): ox, oz, _ = Y.NEW[n]; OPEN.clear(); return Mesh(MT), (lambda x: (x - ox) / S), (lambda z: (z - oz) / S)
def ring(M, x0, x1, z0, z1, h, sides='nsew', **g):      # 네모로 도는 행각. g['n'] 등 = (뚫린 문 구간 [(a, b)…])
    k = dict(outer='dg', inner=DD, bay=2.6)
    if 'n' in sides: hall(M, 'x', z0, 1, h, x0, x1, 1, -1, gaps=g.get('n', ()), **k)
    if 's' in sides: hall(M, 'x', z1, -1, h, x0, x1, 1, -1, gaps=g.get('s', ()), **k)
    if 'w' in sides: hall(M, 'z', x0, 1, h, z0, z1, 1, -1, gaps=g.get('w', ()), **k)
    if 'e' in sides: hall(M, 'z', x1, -1, h, z0, z1, 1, -1, gaps=g.get('e', ()), **k)
DD = ['ddi', 'ddi', 'ddi4', 'ddi4', 'ddi']        # 방 행각(흠경각·함원전 거리뷰): 띠살창 두 짝 칸과 네 짝 칸이 섞인다
def chim(M, c, f, y0, y1, k='rbrick', w=.95, d=.62):           # 벽에 붙은 벽돌 굴뚝 + 처마 위 기와 갓. f = 벽 방향
    M.obox('gran', c, f, w + .12, d + .12, y0 - 1.2, y0 + .3); M.obox(k, c, f, w, d, y0 + .3, y1); r = (-f[1], f[0])
    M.obox('gbrick', c, f, w * .72, d * .8, y1, y1 + .75); M.obox('paint', c, f, w * .95, d * 1.15, y1 + .75, y1 + .86, TL); M.obox('paint', c, f, w * .8, d * .9, y1 + .86, y1 + 1.05, TL2, taper=.5)
def donggung():
    """동궁: 자선당·비현각을 두른 행각(육덕문·중광문·덕성문·이모문 자리는 뚫음). 북쪽 벽은 자선당 북서·비현각 북동 거리뷰, 남쪽은 중광문·이모문 앞 거리뷰"""
    M, X, Z = frame('동궁행각'); low(3.3, 5.1); STY['ramp'] = 'plank'; h = 2.65; g = lambda x, w=3.2: [(X(x) - w / 2, X(x) + w / 2)]; b = dict(bay=2.6); o = -(h - 1.4)
    def leaves(ax, c, sgn, k, hw, u0=o + .16, u1=o + 1.1):            # 방금 지은 채의 뚫린 칸에 열어 둔 문짝 두 장씩. hw = 칸 너비
        w = Wing(M, ax, c, sgn, h)
        for a, oc, t in OPEN:
            if a == ax and abs(oc - c) < 1e-6:
                for s in (-1, 1): e = t + s * (hw / 2 - .26); w.box(k, e - .035, e + .035, u0, u1, FL + .03, EH - .22)
    def south(z, x0, x1, m, ends, n, gates, inner, k):                # 남쪽을 보는 채: n칸, gates = 문 칸 번호, 현판은 동쪽 문 칸. 앞에 낮은 장대석 단
        bw = (x1 - x0) / n; at = lambda i: x0 + bw * (i + .5); w = Wing(M, 'x', z, -1, h)
        hall(M, 'x', z, -1, h, x0, x1, *m, ends=ends, outer='dg', inner=inner, bay=bw, gaps=[(at(i) - bw / 2, at(i) + bw / 2) for i in gates]); leaves('x', z, -1, 'gdoor', bw)
        t = at(gates[-1]); w.box('paint', t - .74, t + .74, o - .3, o - .25, 2.84, 3.4, WD, faces='nsewtb'); w.face(k, t - .7, t + .7, o - .31, 2.87, 3.37, -1, [(0, 0), (1, 0), (1, 1), (0, 1)])
        q = sorted((at(i) - bw / 2 + .2, at(i) + bw / 2 - .2) for i in gates); xs = [x0 - m[0] * h, q[0][0], q[-1][1], x1 + (h if m[1] else 0)]
        for a_, b_ in ((xs[0], xs[1]), (xs[2], xs[3])): w.box('gran', a_, b_, -(h + .15), -(h - .75), -.4, .13)
    ring(M, X(102), X(155.8), Z(-109.3), Z(-32), h, 'nwe', n=g(120)); south(Z(-32), X(102), X(155.8), (1, -1), (1, 1), 15, (6, 7), 'dg', 'plq1')              # 중광문: 문 동쪽으로 창 일곱 칸
    hall(M, 'x', Z(-56), 1, h, X(102) + .6, X(155.8) - .6, 0, 0, ends=(0, 0), outer=DD, inner='dg', gaps=g(128.5), **b)
    ring(M, X(168.5), X(215.4), Z(-110.5), Z(-60.3), h, n=g(197.5), s=g(198.5))
    hall(M, 'z', X(215.4), -1, h, Z(-60.3) + .8, Z(-15), 0, 0, ends=(0, 1), outer='dg', inner=['ddi', 'ddi', 'ddi4', 'ddi4', 'ddi', 'dgi', 'dgi', 'ddi4', 'ddi4', 'ddi', 'ddi'], **b)
    south(Z(-41), X(166.5), X(215.4) - .6, (0, 0), (1, 0), 12, (5, 6), DD, 'plq2')                                          # 이모문: 서쪽 다섯 칸, 문 두 칸
    hall(M, 'x', Z(-59.6), 1, h, X(93.5), X(102) - .6, 0, 0, ends=(0, 0), outer='dg', inner='dg', gaps=[(X(97.7) - 1.6, X(97.7) + 1.6)], bay=2.7)                     # 자선당 서쪽 이음채
    # 서남쪽 모퉁이의 지붕 있는 문 둘(거리뷰): 중광문 앞길 어귀(동서로 드나듦)와 남쪽으로 나가는 문. 붉은 문짝이 바깥으로 열려 있다
    low(3.35, 4.95); h = 2.5; o = -(h - 1.4)
    for ax, c, a_, b_ in (('z', X(108.8), Z(-27.0), Z(-20.4)), ('x', Z(-9.5), X(95.0), X(101.5))):
        hall(M, ax, c, 1, h, a_, b_, 0, 0, ends=(1, 1), outer='dg', inner='dg', gaps=[(a_, b_)], bay=9); leaves(ax, c, 1, 'door', b_ - a_, .0, 1.25)
    low(3.3, 5.1); h = 2.65; o = h - 1.4 + .42
    for x, z in ((112.2, -109.3), (148, -109.3), (185, -110.5), (206, -110.5)): chim(M, (X(x), Z(z) - o), (1, 0), 0, EH + .75)
    for z in (-94, -76, -30): chim(M, (X(215.4) + o, Z(z)), (0, 1), 0, EH + .75)
    print('통로', [(a, round((oc if a == 'z' else t) * S + Y.NEW['동궁행각'][0], 1), round((t if a == 'z' else oc) * S + Y.NEW['동궁행각'][1], 1)) for a, oc, t in OPEN]); style(DAN); low(); M.save(OUT + 'place_경복궁_동궁행각.glb')
def sojubang():
    """소주방 남쪽·동쪽 행각 + 내소주방 동쪽에 붙은 채와 우물 마당(일반지도·골목 거리뷰)"""
    M, X, Z = frame('소주방행각'); low(3.4, 5.5); k = dict(outer='dg', inner=DD, bay=2.6); g = lambda x, w=3.4: (X(x) - w / 2, X(x) + w / 2)
    hall(M, 'x', Z(-139.5), -1, 3.2, X(98.5), X(196), 0, 0, gaps=[g(120), g(171)], **k); hall(M, 'z', X(201.3), -1, 3.2, Z(-185.5), Z(-144.5), 0, 0, gaps=[(Z(-150) - 1.6, Z(-150) + 1.6)], **k)
    low(3.2, 5.0); h = 2.55; k = dict(outer='dg', inner=DD, bay=2.5)
    hall(M, 'x', Z(-177.6), 1, h, X(133.6), X(140.9), 0, -1, ends=(0, 0), **k); hall(M, 'z', X(140.9), -1, h, Z(-177.6), Z(-163.6), 1, 0, ends=(0, 1), **k)          # 북쪽 줄과 동쪽 채(골목 쪽이 바깥)
    hall(M, 'z', X(136.3), 1, 2.1, Z(-153.4), Z(-144.6), 0, 0, ends=(1, 0), outer='dg', inner='dg', bay=2.6)                                                       # 남쪽 행각으로 이어지는 짧은 채
    c = (X(139.4), Z(-158.4)); M.cyl('gran', c, -.4, .62, .78, n=14); M.cyl('paint', c, .3, .31, .62, n=14, col='#1c2226', cap=True); M.cyl('gran', c, -.4, .06, 1.9, n=18, cap=True)      # 우물
    for x, z in ((205.6, -176), (205.6, -160)): pass
    print('통로', [(a, round((oc if a == 'z' else t) * S + Y.NEW['소주방행각'][0], 1), round((t if a == 'z' else oc) * S + Y.NEW['소주방행각'][1], 1)) for a, oc, t in OPEN]); low(); M.save(OUT + 'place_경복궁_소주방행각.glb')
def gyotae():
    """흠경각·함원전 서쪽 방 행각 두 채(거리뷰: 북쪽 채 지붕이 높고 맞배로 끝나며, 바로 남쪽 칸이 경회루 가는 통로) + 서행각으로 꺾이는 모서리, 재성문·만통문 자리"""
    M, X, Z = frame('교태전행각'); k = dict(outer=DD, inner=DD); zb = -231.5
    hall(M, 'z', X(-84.6), 1, 3.5, Z(-265.5), Z(zb), 0, 0, lift=1.05, **k)
    hall(M, 'z', X(-84.6), 1, 3.4, Z(zb) - .4, Z(-184.7), 0, -1, lift=.7, ends=(0, 1), gaps=[(Z(zb) - .4, Z(zb) + 3.2)], **k); hall(M, 'x', Z(-184.7), -1, 3.4, X(-84.6), X(-76), 1, 1, lift=.7, ends=(0, 0), **k)
    low(3.0, 5.2); hall(M, 'z', X(-38.5), 1, 4.0, Z(-223), Z(-208), 0, 0, ends=(0, 0), outer=DD, inner=DD, gaps=[(Z(-215.6) - 2., Z(-215.6) + 2.)], bay=4.2)
    low(2.9, 5.0); hall(M, 'z', X(42.5), -1, 4.0, Z(-224), Z(-208.5), 0, 0, ends=(0, 0), outer=DD, inner=DD, gaps=[(Z(-216) - 2., Z(-216) + 2.)], bay=4.2)
    low(); M.save(OUT + 'place_경복궁_교태전행각.glb')
def cap(M, X, Z, H0, axis, c, half, ye, yt, a, b, m0=0, m1=0, ends=(0, 0)):
    """덧지붕: 국가유산청 행각 모델끼리 만나는 모서리(기와가 빠지거나 서까래가 뚫고 나온 자리)를 살짝 위에서 덮는다. ye·yt = 처마·용마루 꼭대기 게임 높이(raw)"""
    global EH, RH; e, r = EH, RH; EH = (ye + Y.DATUM - H0) / S + .1; RH = (yt + Y.DATUM - H0) / S - .28
    P, Q = (Z, X) if axis == 'x' else (X, Z); w = Wing(M, axis, P(c), 1, half / S + .1); roof(w, Q(a), Q(b), m0, m1, ends); EH, RH = e, r
def ieum():
    """행각 모서리 덧지붕 — 근정전 네 모서리 중 셋, 향오문 양옆"""
    M, X, Z = frame('행각이음북'); C = lambda *a, **k: cap(M, X, Z, Y.H_IEUM, *a, **k)
    for x0, s in ((-81.5, 1), (87.0, -1)):                         # 근정전 북쪽 두 모서리(사정문 행각이 높다)
        a, b = sorted((x0, x0 + s * 16)); C('x', -63.0, 6.65, 44.3, 48.85, a, b, *((1, 0) if s > 0 else (0, -1))); C('z', x0, 6.65, 44.3, 48.85, -63.0, -50.0, s, 0, ends=(0, 1))
    for x0, s, (e, t), (e2, t2), half in ((-76.0, 1, (43.45, 47.6), (43.75, 47.5), 5.95), (82.2, -1, (43.95, 48.0), (44.0, 48.2), 5.8)):   # 향오문 행각이 남북 행각과 만나는 곳
        C('z', x0, half, e, t, -136.0, -116.4, 0, 0, ends=(0, 1)); a, b = sorted((x0, x0 + s * 13)); C('x', -121.8, 5.7, e2, t2, a, b)
    g = lambda h: (h + Y.DATUM - Y.H_IEUM) / S                    # 경성전 서쪽 통로(서행각 가운데) 앞뒤 낮은 단 — 거리뷰의 경사 발판 자리
    for x0, s in ((-70.1, 1), (-81.9, -1)):
        for i, h in ((0, .48), (1, .24)): a, b = sorted((X(x0 - s * .6), X(x0 + s * .55 * (i + 1)))); M.box('gran', a, b, g(36.5 + h - .27 if i == 0 else 35.9), g(36.5 + h), Z(-161.6), Z(-157.8))
    M.save(OUT + 'place_경복궁_행각이음북.glb')
def yuhwa():
    """유화문 둘레 이음(거리뷰): 기별청과 유화문 사이 한 칸, 유화문 남쪽 쪽문 칸, 근정문 행각 서남 모서리 덧지붕, 동쪽 덕양문(홍살 얹은 통로)"""
    M, X, Z = frame('유화문이음'); H0 = Y.H_IEUM2; C = lambda *a, **k: cap(M, X, Z, H0, *a, **k); g = (Y.H_GJM - H0) / S
    C('x', 140.4, 6.65, 43.05, 47.55, -81.5, -68.0, -1, 0); C('z', -81.5, 6.65, 43.05, 47.55, 126.0, 140.4, 0, -1)
    def bayfill(z0, z1, xf, xb, fl, top, kf, kb):                  # 기단 + 앞뒤 벽
        M.box('gran', X(-86.1), X(-74.8), g - 1.5, fl, Z(z0), Z(z1), '#e2e9ee'); c = (X(-81), 1, Z((z0 + z1) / 2))
        for x, kk, d in ((xf, kf, 1), (xb, kb, -1)):
            for dd in (d, -d): q = [(X(x) + dd * .06, fl, Z(z0)), (X(x) + dd * .06, fl, Z(z1)), (X(x) + dd * .06, top, Z(z1)), (X(x) + dd * .06, top, Z(z0))]; M.out(kk if dd == d else 'inn', q, (X(x) - dd * 9, 1, c[2]), None, [(0, 0), (1, 0), (1, 1), (0, 1)])
    bayfill(Y.YU[1], Y.YU[2], -78.0, -84.6, g + .95, g + 4.7, 'pan', 'pan'); C('z', -81.0, 6.7, 43.95, 48.3, Y.YU[1] - .6, Y.YU[2] + 2.5)      # 기별청~유화문
    bayfill(Y.YU[3], Y.YU[4], -77.4, -85.6, g + .95, g + 4.9, 'jjok', 'pan'); C('z', -81.4, 7.4, 44.75, 49.3, Y.YU[3] - 2.0, Y.YU[4] + 1.0)    # 유화문~남쪽 행각
    x = X(90.6); z0, z1 = Z(145.6), Z(Y.DY_Z)                      # 덕양문
    for z in (z0 + .22, z1 - .22): M.box('gran', x - .3, x + .3, g - .6, g + .22, z - .3, z + .3); M.box('paint', x - .17, x + .17, g + .2, g + 3.9, z - .17, z + .17, RD)
    M.box('paint', x - .14, x + .14, g + 2.95, g + 3.2, z0, z1, RD); M.box('paint', x - .1, x + .1, g + 3.62, g + 3.76, z0, z1, RD); n = int((z1 - z0) / .22)
    for i in range(1, n): z = z0 + (z1 - z0) * i / n; M.box('paint', x - .035, x + .035, g + 3.1, g + 4.25, z - .035, z + .035, RD)
    M.save(OUT + 'place_경복궁_유화문이음.glb')
def heungbok():
    """흥복전 행각(거리뷰·일반지도): 서·북 긴 채가 ㄱ자를 뒤집은 모양, 동쪽 짧은 채. 단청 없는 나무 + 회벽 + 사고석 + 벽돌 굴뚝.
    서쪽 채는 지붕 높이가 셋(가운데가 높다), 가운데 채 바로 남쪽 칸이 선의문 통로"""
    M = Mesh(MT); OPEN.clear(); style(NAM); u = lambda v: v / S; low(3.35, 5.45); h = 3.2; B = 2.9; W, E, N = u(-39.5), u(40.4), u(-40.7); v0, v1, v2 = u(-24.7), u(4.2), u(41.5); L = lambda x, z: tuple(q / S for q in Y.HBL(x, z))
    def pat(n, base, **at): return [at.get(f'i{i}', base) for i in range(n)]
    nb = lambda a, b: max(1, round((b - a) / B))
    hall(M, 'x', N, 1, h, W, E, 1, -1, outer=pat(nb(W, E), 'hbn', i2='hbd', i14='hbd'), inner='hbi', bay=B)
    hall(M, 'z', W, 1, h, N, v0 + .3, 1, 0, ends=(0, 0), outer=pat(nb(N, v0 + .3), 'hbw', i2='hbd'), inner='hbi', bay=B)
    hall(M, 'z', W, 1, h, v0, v1, 0, 0, lift=.4, ends=(1, 1), outer='hbw', inner='hbi', bay=B)
    hall(M, 'z', W, 1, h, v1 - .3, v2, 0, -1, ends=(0, 0), outer=pat(nb(v1 - .3, v2), 'hbw', i6='hbd'), inner='hbi', bay=B, gaps=[(v1 - .3, v1 + B - .3)])
    hall(M, 'z', E, -1, h, N, u(-6.2), 1, 0, ends=(0, 1), outer='hbe', inner='hbi', bay=B); hall(M, 'x', v2, -1, h, W, u(-25), 1, 0, ends=(0, 1), outer='hbw', inner='hbi', bay=B)
    o = h - 1.4 + .42
    for v, k in ((-22.6, .4), (-9.3, .4), (20, 0), (25, 0)): chim(M, (W - o, u(v)), (0, 1), 0, EH + .7 + k, 'gbrick', 1.0)
    for v in (-10, -21, -32): chim(M, (E + o, u(v)), (0, 1), 0, EH + .7, 'rbrick', 1.0)
    n_ = nb(W, E); P = lambda p: W + (E - W) * p / n_                 # 북쪽 벽(거리뷰): 기둥마다 붉은 벽돌 굴뚝 일곱, 판문 둘, 앞에 물길
    for p in (.6, 4, 5, 9, 10, 11, 12): chim(M, (P(p), N - o), (1, 0), 0, EH + .7, 'rbrick', .95)
    for i in (2, 14): M.obox('gran', (P(i + .5), N - h + .3), (1, 0), 1.9, .7, -.3, .3)
    for k in (5.0, 5.45): M.box('gran', W - 2.6, E + 2.6, -.4, .05, N - k - .2, N - k)
    # 서쪽 채와 흥복전을 잇는 누마루: 높은 주춧돌 위에 창 달린 방
    c = u(-1.9); x0, x1 = W + h - 1.35, u(-21.5); hz = 1.55; y0, yt = 1.55, 3.95; r = Wing(M, 'x', c, 1, 2.2)
    for i in range(3):
        for z in (c - hz, c + hz): x = x0 + .3 + (x1 - x0 - .5) * i / 2; M.obox('gran', (x, z), (1, 0), .46, .46, -.8, y0 - .1, taper=.8)
    M.box('paint', x0, x1, y0 - .22, y0, c - hz - .15, c + hz + .15, STY['p'], 'nsewtb')
    for z, d in ((c + hz, 1), (c - hz, -1)):
        n = max(1, round((x1 - x0) / 2.9))
        for i in range(n):
            a_, b_ = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            for dd in (d, -d): M.out('hbl', [(a_, y0, z + dd * .05), (b_, y0, z + dd * .05), (b_, yt, z + dd * .05), (a_, yt, z + dd * .05)], ((a_ + b_) / 2, 1, z - dd * 9), None, [(0, 0), (1, 0), (1, 1), (0, 1)])
    low(3.75, 5.35); roof(r, x0 - .6, x1 + .8, 0, 0, (0, 0))
    # 선의문 앞 길 양옆 화강석 경계: 문 앞에서 곧게 내려가며 조금 벌어진다(6m 남짓, 땅 위로 15cm)
    from ground import base
    def y(q, v): x, z = Y.HBW(q, v); return (base(*Y.L2R(x, z)) - Y.H_HB) / S * min(1, max(0, (-49 - q) / 14))     # 마당 끝(-49)에서 원래 땅(-63)까지 비탈
    for s_ in (-1, 1):
        P_ = [(q, Y.HBG + s_ * (3.0 + k)) for q, k in ((-50.5, 0), (-55.5, .35), (-60.5, .9))]
        for a_, b_ in zip(P_, P_[1:]): M.bar('gran', (u(a_[0]), y(*a_) - .02, u(a_[1])), (u(b_[0]), y(*b_) - .02, u(b_[1])), .26, .34)
    print('통로', [(a, round(t * S, 1)) for a, _, t in OPEN]); style(DAN); low(); M.save(OUT + 'place_경복궁_흥복전바깥행각.glb')
def dam():
    """궁 안 낮은 담과 쪽문(자리는 sites.DAM): 흥복전 둘레, 소주방 북쪽, 동궁 남쪽, 자경전 둘레 + 십장생굴뚝"""
    import sites as ST; from ground import base
    for n, (org, runs) in ST.DAM.items():
        M = Mesh(MT); ox, oz = org; H0 = ST.dam_h(*org); L = lambda p: ((p[0] - ox) / S, (p[1] - oz) / S); yy = lambda p: (ST.dam_h(*p) - H0) / S
        style(NAM if n == '흥복전담' else DAN)
        for pts, gates in runs:
            for a, b in zip(pts, pts[1:]):
                l = math.dist(a, b); f = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); at = lambda t: (a[0] + f[0] * t, a[1] + f[1] * t); t = 0
                kb = 'gbrick' if n == '동궁담' and pts[0][1] < -30 else 'brick'
                for q, kd in sorted(((q[0] - a[0]) * f[0] + (q[1] - a[1]) * f[1], q[2] if len(q) > 2 else '') for q in gates if abs((q[0] - a[0]) * f[1] - (q[1] - a[1]) * f[0]) < 1):
                    if not 3 < q < l - 3: continue
                    damjang(M, L(at(t)), L(at(q - 2.3)), yy(at(t)), yy(at(q - 2.3)), 2.15, kb=kb); gate1(M, L(at(q)), f, yy(at(q)) - .03, dk='gdoor' if n == '자경전담' or kd == 'shut' else 'door', kind=kd); t = q + 2.3
                damjang(M, L(at(t)), L(b), yy(at(t)), yy(b), 2.15, kb=kb)
        if n == '동궁담':                                       # 뜰 소나무 받침목(세 갈래)
            for i, (x, z, s_, k, prop) in enumerate(ST.PINES):
                if not prop: continue
                c = L((x, z)); g = yy((x, z))
                for j in range(3): t = i * 1.3 + j * 2.094; M.bar('paint', (c[0] + math.cos(t) * 1.15, g - .1, c[1] + math.sin(t) * 1.15), (c[0] + math.cos(t) * .1, g + 2.5 * s_, c[1] + math.sin(t) * .1), .09, .09, '#6b5644')
        if n == '자경전담':                                     # 자경전 계단 옆 돌짐승(서수상)
            c = L((144.6, -296.6)); g = yy((144.6, -296.6)); M.obox('gran', c, (1, 0), .62, .62, g - .3, g + 1.05, taper=.86); M.obox('gran', c, (1, 0), .84, .84, g + 1.05, g + 1.22); M.obox('gran', (c[0] - .06, c[1]), (1, 0), .62, .34, g + 1.22, g + 1.5, taper=.8); M.obox('gran', (c[0] + .16, c[1]), (1, 0), .3, .32, g + 1.42, g + 1.82, taper=.75); M.obox('gran', (c[0] + .33, c[1]), (1, 0), .16, .2, g + 1.5, g + 1.66)
        if n == '자경전담':                                     # 십장생굴뚝: 벽돌담에 붙은 넓은 굴뚝벽, 기와지붕 위 연가
            c = L((138.6, -343.6)); g = yy((138.6, -343.6)); M.obox('gran', c, (1, 0), 6.9, 1.1, g - 1, g + .35); M.obox('rbrick', c, (1, 0), 6.5, .85, g + .35, g + 2.5); q = [(c[0] - 2.7, g + .75, c[1] + .44), (c[0] + 2.7, g + .75, c[1] + .44), (c[0] + 2.7, g + 2.2, c[1] + .44), (c[0] - 2.7, g + 2.2, c[1] + .44)]; M.out('paint', q, (c[0], 1, c[1]), '#d8cdb8')
            for i in range(9):                                  # 무늬(소나무·구름·물결을 단순하게)
                x = c[0] - 2.4 + i * .6; M.obox('paint', (x, c[1] + .455), (1, 0), .32, .02, g + 1.0 + (i * 7 % 5) * .16, g + 1.2 + (i * 7 % 5) * .16, ['#5f7f5c', '#a9654c', '#7e94a0', '#8a5a44'][i % 4])
            r = Wing(M, 'x', c[1], 1, .95, g); low(2.5, 3.2); roof(r, c[0] - 3.4, c[0] + 3.4, 0, 0); low(); [M.obox('gbrick', (c[0] - 2.4 + i * .53, c[1]), (1, 0), .3, .3, g + 3.2, g + 3.85, taper=.8) for i in range(10)]
        style(DAN); M.save(OUT + f'place_경복궁_{n}.glb')
def chwimun():
    """취향교 북쪽 끝 일각문과 붉은 목책(초양문 앞 거리뷰). 살문은 doors.mjs가 두 짝으로 나눈다"""
    M = Mesh(MT); H = 2.75; w = 2.3
    for s in (-1, 1): M.obox('gran', (s * w / 2, 0), (1, 0), .46, .9, -.6, .2); M.obox('paint', (s * w / 2, 0), (1, 0), .26, .3, .1, H, RD); M.obox('paint', (s * (w / 2 - .02), .42), (1, 0), .1, .5, .1, 1.5, RD); M.obox('paint', (s * (w / 2 - .02), -.42), (1, 0), .1, .5, .1, 1.5, RD)
    M.obox('paint', (0, 0), (1, 0), w + .5, .26, H - .34, H, GR); M.obox('gran', (0, 0), (1, 0), w, .7, -.6, .04); r = Wing(M, 'x', 0, 1, 1.15); low(H + .05, H + 1.0); roof(r, -w / 2 - .75, w / 2 + .75, 0, 0); low()
    M.box('glat', -w / 2 + .15, w / 2 - .15, .12, H - .4, -.04, .04, faces='nsewtb')
    def fence(a, b):
        l = math.dist(a, b); f = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = max(1, round(l / 1.7)); at = lambda t: (a[0] + f[0] * t, a[1] + f[1] * t)
        for i in range(n + 1): M.obox('paint', at(l * i / n), f, .13, .13, -.5, 1.62, RD)
        for y in (.28, 1.02, 1.42): M.obox('paint', at(l / 2), f, l, .07, y, y + .1, RD)
        for i in range(int(l / .24)): M.obox('paint', at(.12 + i * .24), f, .05, .05, .2, 1.02, RD)
    e = w / 2 + .15
    for s in (-1, 1): fence((s * e, 0), (s * (e + 3.4), 0)); fence((s * (e + .55), 0), (s * (e + .55), -2.4))
    M.save(OUT + 'place_경복궁_취향교문.glb')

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
def damjang(M, a, b, y0, y1=None, H=2.7, side=1, kb='brick'):   # 궁 안 담: 사괴석 + 붉은 벽돌 + 기와
    y1 = y0 if y1 is None else y1; L = math.dist(a, b); f = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); r = (-f[1], f[0]); n = max(1, round(L / 9))
    for i in range(n):
        s0, s1 = L * i / n, L * (i + 1) / n; y = y0 + (y1 - y0) * (i + .5) / n; P = lambda s, u: (a[0] + f[0] * s + r[0] * u, a[1] + f[1] * s + r[1] * u); mid = P((s0 + s1) / 2, 0); C = (mid[0], y + 1, mid[1])
        for u in (-.3, .3):
            A, B = P(s0, u), P(s1, u)
            for k, ya, yb in (('wstone', y - 1.2, y + H * .66), (kb, y + H * .66, y + H)):
                t = MT[k]['t']; M.out(k, [(A[0], ya, A[1]), (B[0], ya, B[1]), (B[0], yb, B[1]), (A[0], yb, A[1])], C, None, [(s0 / t[0], 0), (s1 / t[0], 0), (s1 / t[0], (yb - ya) / t[1]), (s0 / t[0], (yb - ya) / t[1])])
        for s in (s0, s1): A, B = P(s, -.3), P(s, .3); M.out('wstone', [(A[0], y - 1, A[1]), (B[0], y - 1, B[1]), (B[0], y + H, B[1]), (A[0], y + H, A[1])], C)
        e0, e1 = s0 - .05, s1 + .05; T = MT['roof']['t']
        for u in (-1, 1):
            q = [P(e0, u * .62), P(e1, u * .62), P(e1, 0), P(e0, 0)]; yy = [y + H, y + H, y + H + .42, y + H + .42]; M.out('roof', [(p[0], h, p[1]) for p, h in zip(q, yy)], (mid[0], y, mid[1]), None, [(e0, 0), (e1, 0), (e1, .3), (e0, .3)])
            M.out('mak', [(q[0][0], y + H - .14, q[0][1]), (q[1][0], y + H - .14, q[1][1]), (q[1][0], y + H + .06, q[1][1]), (q[0][0], y + H + .06, q[0][1])], C, None, [(e0 / 1.44, 0), (e1 / 1.44, 0), (e1 / 1.44, .9), (e0 / 1.44, .9)])
            for j in range(int((e1 - e0) / .4) + 1): p, p2 = P(e0 + .1 + j * .4, u * .62), P(e0 + .1 + j * .4, u * .08); M.bar('rib', (p[0], y + H + .05, p[1]), (p2[0], y + H + .43, p2[1]), .15, .1)
        q = [P(e0, -.62), P(e1, -.62), P(e1, .62), P(e0, .62)]; M.out('paint', [(p[0], y + H - .02, p[1]) for p in q], (mid[0], y + 9, mid[1]), WD)
        A, B = P(e0, 0), P(e1, 0); M.bar('paint', (A[0], y + H + .5, A[1]), (B[0], y + H + .5, B[1]), .24, .26, TL)
def sagodam(M, a, b, ya, yb, H=2.9):        # 사고석 담. 땅을 따라 비스듬히 간다. 바깥·안쪽이 같다
    L = math.dist(a, b); f = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); r = (-f[1], f[0]); P = lambda s, u, h: (a[0] + f[0] * s + r[0] * u, ya + (yb - ya) * s / L + h, a[1] + f[1] * s + r[1] * u); C = P(L / 2, 0, 1); t = MT['sago']['t']
    for u in (-.38, .38):
        M.out('sago', [P(0, u, 0), P(L, u, 0), P(L, u, H), P(0, u, H)], C, None, [(0, 0), (L / t[0], 0), (L / t[0], 1), (0, 1)]); M.out('gran', [P(0, u, -2.5), P(L, u, -2.5), P(L, u, 0), P(0, u, 0)], C)
    for s in (0, L): M.out('sago', [P(s, -.38, -1), P(s, .38, -1), P(s, .38, H), P(s, -.38, H)], C, None, [(0, 0), (.14, 0), (.14, 1), (0, 1)])
    for u in (-1, 1):
        M.out('roof', [P(0, u * .78, H), P(L, u * .78, H), P(L, 0, H + .5), P(0, 0, H + .5)], P(L / 2, 0, -9), None, [(0, 0), (L, 0), (L, .35), (0, .35)])
        M.out('mak', [P(0, u * .78, H - .16), P(L, u * .78, H - .16), P(L, u * .78, H + .08), P(0, u * .78, H + .08)], C, None, [(0, 0), (L / 1.44, 0), (L / 1.44, .92), (0, .92)])
        for j in range(int(L / .37) + 1): s = min(L, .05 + j * .37); M.bar('rib', P(s, u * .79, H + .06), P(s, u * .1, H + .52), .16, .12)
    M.out('paint', [P(0, -.78, H - .03), P(L, -.78, H - .03), P(L, .78, H - .03), P(0, .78, H - .03)], P(L / 2, 0, 99), '#8f8a84'); M.bar('paint', P(0, 0, H + .58), P(L, 0, H + .58), .28, .3, TL)
def apdam():
    """광화문~흥례문 사이 마당의 동·서쪽 담(용성문·협생문 양옆)"""
    M, X, Z = frame('흥례문앞담'); h = lambda z: (Y.H_HR + (Y.H_GATE - Y.H_HR) * min(1, max(0, (z - 287) / 161)) - Y.H_APD) / S
    for x, zc, half in ((-87.8, 359.3, 6.2 * S), (93.5, 356.0, 2.9 * S)):
        for z0, z1 in ((285.2, zc - half), (zc + half, 448), (448, 458.5)):
            if z0 < 448 < z1 - 1: pass
            sagodam(M, (X(x), Z(z0)), (X(x), Z(z1)), h(z0), h(z1))
    M.save(OUT + 'place_경복궁_흥례문앞담.glb')
def gate1(M, c, f, y, w=2.5, H=3.1, dk='door', kind=''):       # kind: shut = 닫힌 두 짝 문(doors.mjs가 경첩을 단다), arch = 위가 둥근 문틀 + 디딤돌
          # 담에 난 작은 기와문. f = 담 방향
    r = (-f[1], f[0]); P = lambda s, u: (c[0] + f[0] * s + r[0] * u, c[1] + f[1] * s + r[1] * u)
    for s in (-1, 1):
        M.obox('gran', P(s * w / 2, 0), f, .5, .9, y - .8, y + .16); M.obox('paint', P(s * w / 2, 0), f, .26, .3, y + .1, y + H, STY['p'])
        if not kind: M.obox(dk, P(s * (w / 2 - .18), .62), r, 1.05, .07, y + .15, y + H - .45)   # 열린 문짝
    M.obox('paint', c, f, w + .3, .3, y + H - .36, y + H, STY['g']); M.obox('gran', c, f, w, .9, y - .8, y + .08)
    if kind == 'shut': M.obox(dk, c, f, w - .34, .07, y + .12, y + H - .42)
    if kind == 'arch':
        R_ = w / 2 - .13; top = y + H - .36; e = [(R_ * math.cos(i * math.pi / 10), top - .1 - R_ * .62 * (1 - math.sin(i * math.pi / 10))) for i in range(11)]
        for (s0, h0), (s1, h1) in zip(e, e[1:]):
            for u in (-.07, .07): M.out('paint', [(*P(s0, u)[:1], h0, P(s0, u)[1]), (P(s1, u)[0], h1, P(s1, u)[1]), (P(s1, u)[0], top, P(s1, u)[1]), (P(s0, u)[0], top, P(s0, u)[1])], (P(0, -u * 9)[0], top, P(0, -u * 9)[1]), STY['p'])
            A, B, C_, D_ = P(s0, -.07), P(s0, .07), P(s1, .07), P(s1, -.07); M.out('paint', [(A[0], h0, A[1]), (B[0], h0, B[1]), (C_[0], h1, C_[1]), (D_[0], h1, D_[1])], (c[0], 99, c[1]), WD)
        for i in range(2): M.obox('gran', P(0, .75 + i * .4), f, w + .3 - i * .1, .5, y - .8, y + .02 - i * .05)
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
    P = [L(p) for p in Y.POND]; off = bank(M, P, yb, yd - .3)          # 물은 게임의 연못(PONDS)이 그린다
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
    for z, w in BZ: damjang(M, W(za), W(z - 1.6), yb); gate1(M, W(z), (0, 1), yb - .05); za = z + 1.6
    damjang(M, W(za), W(P[2][1] + 1), yb); damjang(M, (P[0][0] - 1, P[0][1] - 5.0), W(ztop), yb)
    # 하향정(북쪽 물가 육모정자)
    hc = L(Y.V2R(1643, 3383)); M.cyl('gran', hc, yd, yb + .1, 1.9, n=6, cap=True); M.cyl('paint', hc, yb + .55, yb + .7, 1.75, n=6, col='#7a4a34', cap=True)
    for i in range(6): a = i / 6 * 6.2832; M.cyl('paint', (hc[0] + math.cos(a) * 1.6, hc[1] + math.sin(a) * 1.6), yb, yb + 2.9, .09, n=6, col=RD)
    M.cyl('roof', hc, yb + 2.8, yb + 4.4, 2.75, .12, n=6); M.cyl('mak', hc, yb + 2.62, yb + 2.84, 2.75, n=6); M.cyl('paint', hc, yb + 2.6, yb + 2.62, 2.7, n=6, col=WD, cap=True); M.cyl('paint', hc, yb + 4.3, yb + 5, .2, .1, n=6, col=TL)
    # 버드나무, 줄 울타리
    far = lambda p, SS: all(math.dist(p, L(q[0])) > 5.5 for q in SS)
    for t in (.12, .33, .66, .88): willow(M, (P[0][0] - 2.4 + (P[3][0] - P[0][0]) * t, P[0][1] + (P[3][1] - P[0][1]) * t), yb - .1, rnd.uniform(7.5, 10))
    for t in (.1, .28, .5, .85): willow(M, (P[3][0] + (P[2][0] - P[3][0]) * t, P[3][1] + (P[2][1] - P[3][1]) * t + 2.4), yb - .1, rnd.uniform(6.5, 9))
    o = off(4.4); fp = lambda a, b, p, g: (lambda d: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (lambda c: (c - g / d, c + g / d))(((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / d ** 2)])(math.dist(a, b))      # 물가 계단 앞은 줄을 튼다
    A, B_, C_ = (o[0][0], P[0][1]), o[3], (P[2][0], o[2][1]); g0, g1 = fp(A, B_, L(Y.STAIRS_P[0][0]), 3.6); h0, h1 = fp(B_, C_, L(Y.STAIRS_P[1][0]), 3.6)
    rope(M, [A, g0], lambda p: yb - .06); rope(M, [g1, B_, h0], lambda p: yb - .06); rope(M, [h1, C_], lambda p: yb - .06)
    stairs(M, L, Y.STAIRS_P, yy)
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
            if math.dist(p, L((kx + u[0] * 21, kz + u[1] * 21))) < 5 or any(math.dist(p, L(q[0])) < 5 for q in Y.STAIRS_H): continue
            (willow if k % 4 == 1 else plum if k % 4 else pine)(M, p, yb - .1, rnd.uniform(5, 8)); k += 1
    stairs(M, L, Y.STAIRS_H, yy)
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

# ════ 건물 터 · 주차장 ════ (자리는 sites.py)
import sites as ST
def teo():
    """아직 모델이 없는 건물의 기단 윤곽(장대석 한 줄). 건물 GLB가 오면 이 모델을 빼면 된다"""
    for n, (pad, rings) in ST.SITES.items():
        P = pad or [q for r in rings for q in r]; ox = sum(p[0] for p in P) / len(P); oz = sum(p[1] for p in P) / len(P); M = Mesh(MT); L = lambda p: ((p[0] - ox) / S, (p[1] - oz) / S)
        for r in rings:
            q = [L(p) for p in r]
            for a, b in zip(q, q[1:] + q[:1]):
                d = math.dist(a, b); f = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); k = max(1, round(d / 2.4))
                for i in range(k): t = (i + .5) / k; M.obox('gran', (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), f, d / k - .03, .55, -.35, .2 + (i % 3) * .008)
                M.obox('gran', a, f, .62, .62, -.35, .235)
        M.save(OUT + f'place_경복궁_터_{n.replace(chr(183), "")}.glb')
BUS = ['#f2f2ee', '#f2f2ee', '#d8452e', '#2f7fb8', '#f2f2ee', '#e2a21c', '#23262b', '#d8452e', '#f2f2ee', '#4aa0c4']; CAR = ['#f0f0ec', '#1d1f22', '#8d9196', '#f0f0ec', '#2b3440', '#b9bcc0']
def bus(M, c, f, col, l=11.6):
    M.obox('paint', c, f, l, 2.45, .42, 1.55, col); M.obox('paint', c, f, l - .02, 2.4, 2.62, 3.15, col); M.obox('dark', c, f, l - .06, 2.36, 1.5, 2.66)
    r = (-f[1], f[0]); C = (c[0], 2, c[1])
    for s in (-1, 1):
        P = lambda a, y: (c[0] + f[0] * a + r[0] * s * 1.2, y, c[1] + f[1] * a + r[1] * s * 1.2); M.out('buswin', [P(-l / 2 + .15, 1.53), P(l / 2 - .15, 1.53), P(l / 2 - .15, 2.64), P(-l / 2 + .15, 2.64)], C, None, [(0, 0), (1, 0), (1, 1), (0, 1)])
        for a in (-l * .3, l * .3): M.obox('dark', (c[0] + f[0] * a + r[0] * s * 1.08, c[1] + f[1] * a + r[1] * s * 1.08), f, .95, .32, 0, .92)
    M.obox('paint', c, f, 2.6, 1.7, 3.15, 3.4, '#d9dadb')
def car(M, c, f, col):
    M.obox('paint', c, f, 4.5, 1.8, .3, .92, col); M.obox('dark', (c[0] - f[0] * .2, c[1] - f[1] * .2), f, 2.5, 1.62, .9, 1.42, taper=.8); M.obox('paint', (c[0] - f[0] * .2, c[1] - f[1] * .2), f, 1.95, 1.28, 1.4, 1.47, col); r = (-f[1], f[0])
    for a in (-1.4, 1.4):
        for s in (-1, 1): M.obox('dark', (c[0] + f[0] * a + r[0] * s * .82, c[1] + f[1] * a + r[1] * s * .82), f, .62, .2, 0, .62)
def parking():
    """경복궁 주차장(동쪽 버스 주차장): 가운데 빗금 버스 칸, 동쪽 버스 칸, 서쪽 승용차·장애인 칸, 북쪽 전기차 칸"""
    M = Mesh(MT); ox, oz = ST.PARK_O; L = lambda x, z: ((x - ox) / S, (z - oz) / S); WH = '#e9e9e4'; q = [L(*p) for p in ST.PARK]
    M.poly('asph', q, .05); nq = len(q)
    for a, b in zip(q, q[1:] + q[:1]):                        # 보도 경계석
        d = math.dist(a, b); f = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); M.obox('gran', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), f, d, .3, -.6, .1)
    def line(a, b, w=.13, col=WH, y=.062):
        a, b = L(*a), L(*b); d = math.dist(a, b); f = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); r = (-f[1] * w / 2, f[0] * w / 2); M.out('paint', [(a[0] + r[0], y, a[1] + r[1]), (b[0] + r[0], y, b[1] + r[1]), (b[0] - r[0], y, b[1] - r[1]), (a[0] - r[0], y, a[1] - r[1])], (a[0], -9, a[1]), col)
    def fill(p, col, y=.056): p = [L(*v) for v in p]; M.out('paint', [(v[0], y, v[1]) for v in p], (p[0][0], -9, p[0][1]), col)
    u = (.682, -.731); v = (.731, .682); LB, WB = 19.5, 5.2; n = 0                                    # 빗금 칸: u = 버스 방향, v = 옆
    for cx, z0, k in ((256.5, 160, 13), (273.0, 157, 13)):
        for i in range(k + 1):
            c = (cx, z0 + i * 7.35); e = (c[0] - v[0] * WB / 2, c[1] - v[1] * WB / 2); line((e[0] - u[0] * LB / 2, e[1] - u[1] * LB / 2), (e[0] + u[0] * LB / 2, e[1] + u[1] * LB / 2))
            if i < k:
                a = (c[0] + u[0] * LB / 2, c[1] + u[1] * LB / 2); line((a[0] - v[0] * WB / 2, a[1] - v[1] * WB / 2), (a[0] + v[0] * WB / 2, a[1] + v[1] * WB / 2)); n += 1
                if (i * 7 + int(cx)) % 13 < 9: bus(M, L(*c), u, BUS[n % 10], 11.4 if i % 4 else 9.2)
    for i in range(20):                                       # 동쪽 버스 칸
        z = 135.5 + i * 6.0; line((302, z), (321.5, z))
        if i < 19 and i not in (8, 12, 17): bus(M, L(311.8, z + 3), (1, 0), BUS[(i * 3 + 1) % 10], 11.4 if i % 3 else 9)
    line((321.5, 135.5), (321.5, 249.5))
    for i in range(8):                                        # 서쪽 승용차 칸
        z = 135 + i * 4.5; line((224.5, z), (233.5, z))
        if i < 7 and i != 3: car(M, L(229, z + 2.25), (1, 0), CAR[i % 6])
    for i in range(11):                                       # 장애인·전기차(파란 칸)
        z = 178 + i * 4.4
        if i < 10: fill([(224.5, z), (233.5, z), (233.5, z + 4.4), (224.5, z + 4.4)], '#3f86c6')
        line((224.5, z), (233.5, z), y=.066)
        if i in (2, 7): car(M, L(229, z + 2.2), (1, 0), CAR[(i + 1) % 6])
    for i in range(7):                                        # 북쪽 전기차 충전 칸(초록)
        x = 251 + i * 4.6
        if i < 6: fill([(x, 128), (x + 4.6, 128), (x + 4.6, 137), (x, 137)], '#3f9c7c'); c = L(x + 2.3, 127.4); M.box('paint', c[0] - .25, c[0] + .25, 0, 1.6, c[1] - .16, c[1] + .16, '#e9eef0')
        line((x, 128), (x, 137), y=.066)
        if i in (1, 4): car(M, L(x + 2.3, 132.5), (0, 1), CAR[i])
    for x, z, d in ((242, 200, -1), (293, 200, 1), (242, 250, -1), (263, 290, 1)):       # 방향 화살표
        line((x, z - 4 * d), (x, z + 2 * d), .22); a = L(x, z + 5 * d); b = L(x - 1.3, z + 1.6 * d); c = L(x + 1.3, z + 1.6 * d); M.out('paint', [(a[0], .062, a[1]), (b[0], .062, b[1]), (c[0], .062, c[1]), (c[0], .062, c[1])], (a[0], -9, a[1]), WH)
    M.save(OUT + 'place_경복궁_주차장.glb')

if __name__ == '__main__':
    A = sys.argv[1:]
    for f in (rank, apdam, yuhwa, ieum, donggung, sojubang, gyotae, heungbok, dam, chwimun, teo, parking, pond, yeongje, hyang, stream):
        if not A or f.__name__ in A: rnd.seed(5); f()
