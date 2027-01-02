# 아파트 동 GLB — python3 tower.py 출력폴더 [동…]. 원점 = 동 가운데, y = 0이 1층 바닥, 1 단위 = 1 m, -z가 북쪽
# 벽 로고·동 번호는 간판 GLB에 따로 들어간다(자리는 logos.json)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
import kit
from kit import *
import btex
BASE = 5.0
TSZ = {}
def norm(v): v = np.array(v, float); return v / np.hypot(*v)
def V(p, y): return (float(p[0]), float(y), float(p[1]))
def wallq(m, a, b, y0, y1, u0=0, u1=1, v0=0, v1=1, col=None): quad(m, V(a, y0), V(b, y0), V(b, y1), V(a, y1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)), col)
def wallt(m, a, b, y0, y1, s=0, col=None):              # 무늬 실제 크기대로
    t = TX[m][1] if m in TX else (1, 1); w = float(np.hypot(*(np.array(b) - a))); wallq(m, a, b, y0, y1, s / t[0], (s + w) / t[0], -y1 / t[1], -y0 / t[1], col)
def boxw(m, a, b, n, o0, o1, y0, y1, col=None, top=True, bot=False, ends=True):      # 벽 a→b 앞 o0~o1로 튀어나온 상자
    A, B, A0, B0 = a + n * o1, b + n * o1, a + n * o0, b + n * o0; w = float(np.hypot(*(b - a))); t = TX[m][1] if m in TX else (4, 4); q = (w / t[0], (y1 - y0) / t[1]); e = abs(o1 - o0) / t[0]
    wallq(m, A, B, y0, y1, 0, q[0], 0, q[1], col)
    if ends: wallq(m, A0, A, y0, y1, 0, e, 0, q[1], col); wallq(m, B, B0, y0, y1, 0, e, 0, q[1], col)
    if top: quad(m, V(A, y1), V(B, y1), V(B0, y1), V(A0, y1), ((0, 0), (q[0], 0), (q[0], e), (0, e)), col)
    if bot: quad(m, V(A0, y0), V(B0, y0), V(B, y0), V(A, y0), ((0, 0), (q[0], 0), (q[0], e), (0, e)), col)
def cap(m, poly, y, col=None, k=6, up=True):             # 지붕 면
    Q, T_ = earcut(poly)
    for a, b, c in T_:
        if ((Q[b][0] - Q[a][0]) * (Q[c][1] - Q[a][1]) - (Q[b][1] - Q[a][1]) * (Q[c][0] - Q[a][0]) > 0) == up: b, c = c, b
        tri(m, *[V(Q[i], y) for i in (a, b, c)], [(Q[i][0] / k, Q[i][1] / k) for i in (a, b, c)], col)
def edges(P):                                            # (a, b, 방향, 바깥, 길이)
    P = [np.array(p, float) for p in P]; A = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    if A > 0: P = P[::-1]                                # 바깥에서 보아 a가 왼쪽
    for i in range(len(P)): a, b = P[i], P[(i + 1) % len(P)]; u = norm(b - a); yield a, b, u, np.array((-u[1], u[0])), float(np.hypot(*(b - a)))
class Bld:
    def __init__(s, g, c): s.P = [((x - c[0]) / S, (z - c[1]) / S) for x, z in list(g.exterior.coords)[:-1]]; s.poly = Polygon(s.P); s.E = list(edges(s.P)); s.m = np.array(s.poly.centroid.coords[0])
def rot_ok():                                            # quad의 앞면 방향 확인용
    pass
def parapet(B, H, h, col, m='paint', t=.3, inn='#cfcfca'):
    q = B.poly.buffer(-t, join_style=2); [boxw(m, a - u * .05, b + u * .05, n, -.02, .1, H - .25, H + h, col, False) for a, b, u, n, L in B.E]
    for a, b, u, n, L in edges(list(q.exterior.coords)[:-1]): wallq('paint', b, a, H, H + h, col=inn)
    ring = B.poly.buffer(.1, join_style=2).difference(q); cap('paint', ring, H + h, col)
def tank(x, z, H, r=.9, h=1.6): cyl('paint', x, z, H, H + h, r, n=10, col='#c9cbc9')
def penth(B, c, u, n, a, b, H, h, col, rc='#8b8e8f', lip=.35):      # 옥탑
    Q = [c - u * a + n * b, c + u * a + n * b, c + u * a - n * b, c - u * a - n * b]
    for p, q, d, k, L in edges(Q): wallq('paint', p, q, H, H + h, col=col)
    g = Polygon(Q).buffer(lip, join_style=2); [wallq('paint', p, q, H + h, H + h + .3, col=rc) for p, q, d, k, L in edges(list(g.exterior.coords)[:-1])]; cap('paint', g, H + h + .3, rc); cap('paint', g, H + h, rc, up=False)
def door(m, u, n, name='', glass='#55686b', w=1.7, canopy='#8d9092', wall='paint', col='#b9bab6', dep=2.0):      # 공동 현관
    for s in (-1, 1): boxw(wall, m + u * (s * w - .22), m + u * (s * w + .22), n, 0, dep, -BASE, 2.8, None if wall != 'paint' else col)
    boxw('paint', m - u * (w + .45), m + u * (w + .45), n, -.05, dep + .35, 2.8, 3.2, canopy, True, True); boxw('paint', m - u * (w - .2), m + u * (w - .2), n, .02, .07, .02, 2.6, glass); [boxw('paint', m + u * (t - .04), m + u * (t + .04), n, .05, .12, .02, 2.6, '#d5d8d8') for t in (-w + .25, 0, w - .25)]
    boxw('paint', m - u * (w - .2), m + u * (w - .2), n, 0, dep, -BASE, .03, '#a9a7a0')
    for j in (1, 2, 3): boxw('paint', m - u * (w - .1), m + u * (w - .1), n, dep + .3 * (j - 1), dep + .3 * j, -BASE, .03 - .16 * j, '#b3b1aa', True, False)
LG = {}
def flank(k, a, b, u, n, L, H, w, top=.8, off=0): m = (a + b) / 2 + u * off; LG.setdefault(k, []).append([float(round(v, 3)) for v in (m[0], m[1], n[0], n[1], min(w, L * .8), H - top)])
def bays(a, b, u, L, cw): c = max(1, round(L / cw)); return [(a + u * L * i / c, a + u * L * (i + 1) / c) for i in range(c)]
def col_(m, p, q, F0, F1, FH, i, n=None, o=0, cols=2):   # 한 칸 세로 줄: 층마다 다른 그림(4층 한 장)
    wallq(m, p + (n * o if o else 0), q + (n * o if o else 0), F0 * FH, F1 * FH, (i % cols) / cols, (i % cols + 1) / cols, -F1 / 4, -F0 / 4)
# ════ 옥수현대 ════
def hyundai(k, d):
    TX.update(btex.hyundai()); FH = 2.7; F = d['F']; H = F * FH; W_, TE = '#edece6', '#3fa396'; no = int(k[1:]); core = np.array((0, -1.)) if d['core'] == 'N' else np.array((1., 0)); c = d['c']
    BL = [Bld(g, c) for g in d['pp']]; best = []
    for B in BL:
        for a, b, u, n, L in B.E:
            wallt('hbase', a, b, -BASE, 0)
            if L < 16: wallt('hside', a, b, 0, H); best.append((L, a, b, u, n)); continue
            fr = n @ core < 0; N_ = bays(a, b, u, L, 3.9)
            if fr:                                       # 남쪽(서쪽): 난간 달린 발코니와 방 창이 번갈아, 칸 사이 흰 기둥
                pat = ['hliv', 'hliv', 'hbed'] if not d.get('corr') else ['hliv']
                for i, (p, q) in enumerate(N_):
                    t = pat[i % len(pat)]; o = .55 if t == 'hliv' else 0; col_(t, p, q, 0, F, FH, i, n, o)
                    if o: [wallq('paint', *e, 0, H, col='#dcdbd5') for e in ((p, p + n * o), (q + n * o, q))]; [boxw('paint', p, q, n, o - .05, o + .1, j * FH - .1, j * FH + .06, W_, True, True) for j in range(F + 1)]
                for i in range(len(N_) + 1):
                    if d.get('corr') and i % 2: continue
                    p = a + u * L * i / len(N_); boxw('paint', p - u * .22, p + u * .22, n, -.05, .85, -1, H + .5, W_)
            elif d.get('corr'):                          # 복도식 북쪽
                for i, (p, q) in enumerate(N_): col_('hcor', p, q, 0, F, FH, i, n, .35)
                [wallq('paint', *e, 0, H, col='#dcdbd5') for e in ((a, a + n * .35), (b + n * .35, b))]; [boxw('paint', a, b, n, .3, .5, j * FH, j * FH + 1.12, W_, True, True) for j in range(1, F)]; boxw('paint', a, b, n, .3, .5, H - .3, H + .1, W_, False)
                for i in range(0, len(N_) + 1, 3): p = a + u * L * i / len(N_); boxw('paint', p - u * .35, p + u * .35, n, 0, .75, -1, H + .5, W_)
                m = a + u * L * .2; door(m, u, n, canopy='#7c7f82')
            else:                                        # 계단식 뒤쪽: 세대마다 계단실 한 줄
                nu = d['nu']; w = L / nu
                for j in range(nu):
                    a0 = a + u * w * j; sw = 3.0; x0 = (w - sw) / 2
                    for i, (p, q) in enumerate(bays(a0, a0 + u * x0, u, x0, 3.9)): col_('hback', p, q, 0, F, FH, i)
                    p, q = a0 + u * x0, a0 + u * (x0 + sw); col_('hstair', p, q, 0, F, FH, j); [boxw('paint', e - u * .18, e + u * .18, n, 0, .4, 0, H + 2.2, W_) for e in (p, q)]; boxw('paint', p, q, n, -.1, .35, H, H + 2.2, W_); door((p + q) / 2, u, n, canopy='#7c7f82')
                    for i, (p, q) in enumerate(bays(a0 + u * (x0 + sw), a0 + u * w, u, x0, 3.9)): col_('hback', p, q, 0, F, FH, i + 1)
                    if j: boxw('paint', a0 - u * .2, a0 + u * .2, n, -.05, .3, 0, H + .5, W_)
        cap('roof', B.poly, H + .02, '#45b0a2') if 0 else cap('paint', B.poly, H + .03, TE); parapet(B, H, 1.15, '#f1f0eb', t=.45, inn='#dfe0da'); e = max(B.E, key=lambda v: v[4]); u, n, L = e[2], e[3], e[4]; W2 = 5.2
        for j in range(d.get('nu', max(1, round(L / 24)))): s = ((j + .5) / d.get('nu', max(1, round(L / 24))) - .5) * L; p = B.m + u * s; penth(B, p, u, n, 2.6, 2.3, H, 3.1, '#e6e5df', '#4f9f8a' if j % 2 == 0 else '#dfe0da'); tank(*(p + u * 5), H, .7, 1.3)
        for s in (-.42, -.2, .22, .41): p = B.m + u * L * s + n * 2.6; cyl('paint', p[0], p[1], H, H + .8, .28, n=6, col='#dfe2df')
    for g in d['twp']:                                   # 복도식 승강기탑·이음 동
        B = Bld(g, c)
        for a, b, u, n, L in B.E: wallt('hside', a, b, -BASE, H + 2.6); [boxw('paint', (a + b) / 2 - u * .5, (a + b) / 2 + u * .5, n, 0, .05, j * FH + 1.0, j * FH + 2.0, '#6f8f8c') for j in range(F)] if L > 3 else None
        cap('paint', B.poly, H + 2.63, '#6fb58f'); parapet(B, H + 2.6, .5, '#f1f0eb', t=.25)
    west = sorted(best, key=lambda v: v[4] @ np.array((.95, .3)))      # 서쪽 끝 벽이 먼저
    for q in (west[0], west[-1]): flank(k, q[1], q[2], q[3], q[4], q[0], H, 6.4, .9)
# ════ 어울림 ════
def eoullim(k, d):
    TX.update(btex.eoullim()); FH = 2.9; F = d['F']; H = F * FH; nb = 5; B = Bld(d['pp'][0], d['c']); no = int(k[1:]); fl = []; backs = []
    for a, b, u, n, L in B.E:
        blank = L > 8.6 and abs(n[0]) > .55 and n[1] < .6
        for m, y0, y1 in (('usideb', -BASE, nb * FH), ('uside', nb * FH, H)):
            if blank or L < 3.1: wallt(m if L > 2 else m, a, b, y0, y1)
        if blank:
            fl.append((n @ np.array((-.9, -.4)), a, b, u, n, L)); [boxw('paint', e, f_, n, -.03, .14, nb * FH, H + .6, '#eceeee') for e, f_ in ((a, a + u * .35), (b - u * .35, b))]; continue
        if L < 3.1: continue
        face = 'front' if n[1] > .2 else 'back'; N_ = bays(a, b, u, L, 3.8); wallt('usideb', a, b, -BASE, 0)
        for i, (p, q) in enumerate(N_):
            t = ('uliv' if (i + len(N_)) % 3 != 2 else 'ubed') if face == 'front' else 'uback'; o = .4 if t == 'uliv' else 0
            col_(t + 'b', p, q, 0, nb, FH, i, n, o); col_(t, p, q, nb, F, FH, i, n, o)
            if o: [wallq('paint', *e, 0, nb * FH, col='#77797b') or wallq('paint', *e, nb * FH, H, col='#cfd2d3') for e in ((p, p + n * o), (q + n * o, q))]; [boxw('paint', p, q, n, o - .05, o + .09, j * FH - .09, j * FH + .05, '#eceeee' if j > nb else '#8d9092', True, True) for j in range(F + 1)]
            if t == 'ubed': boxw('paint', p + u * .25, p + u * .55, n, 0, .5, nb * FH, H + .6, '#9a9ea0')
        for i in range(len(N_) + 1): p = a + u * L * i / len(N_); boxw('paint', p - u * .13, p + u * .13, n, -.04, .5 if face == 'front' else .14, nb * FH, H + .6, '#eceeee')
        boxw('paint', a, b, n, -.05, .55 if face == 'front' else .2, nb * FH - .15, nb * FH + .2, '#55585a', True, True)
        if face == 'back': backs.append((L, a, b, u, n))
    cap('paint', B.poly, H + .03, '#d5d7d6'); parapet(B, H, 1.1, '#e6e8e8', t=.35)
    for a, b, u, n, L in B.E:                            # 지붕 끝의 짙은 회색 틀
        if L > 5: o = .55; boxw('paint', a - u * .3, b + u * .3, n, .1, o + .45, H + 2.6, H + 3.05, '#4a4d50', True, True); [boxw('paint', p - u * .12, p + u * .12, n, .1, .4, H + .9, H + 2.6, '#5a5d60') for p in [a + u * (L * i / max(1, round(L / 3.9))) for i in range(max(1, round(L / 3.9)) + 1)]]
    hull = B.poly.buffer(-3.2, join_style=2)
    for g in geoms(hull, 6)[:3]: c0 = np.array(g.representative_point().coords[0]); e = B.E[0]; penth(B, c0, e[2], e[3], 2.9, 2.5, H, 3.6, '#e9ebea', '#6a6d70')
    for L, a, b, u, n in sorted(backs, key=lambda v: -v[0])[:1]: door((a + b) / 2, u, n, canopy='#4a4d50', wall='usideb')
    fl.sort(key=lambda v: -v[0]); [flank(k, *v[1:], H, 5.0, .7, 1.2) for v in fl[:2]]
# ════ 풍림아이원 ════
PF = dict(P101='S', P102='E', P103='S', P104='S', P105='E')
def pungnim(k, d):
    TX.update(btex.pungnim()); FH = 2.85; F = d['F']; H = F * FH; nb = 4; B = Bld(d['pp'][0], d['c']); fd = dict(S=np.array((0, 1.)), E=np.array((1., 0)))[PF[k]]; r = B.poly.minimum_rotated_rectangle; re = max(edges(list(r.exterior.coords)[:-1]), key=lambda v: v[4]); ax = re[2]; fl = []; W_ = '#eef0ee'; GN = '#4f9f84'
    for a, b, u, n, L in B.E:
        end = abs(n @ ax) > .8
        if L < 3 or (end and L > 6.5) or end:
            wallt('psideb', a, b, -BASE, nb * FH); wallt('pside', a, b, nb * FH, H)
            if L > 6.5: fl.append((-(n[0] * .8 + (-n[1]) * .2), a, b, u, n, L)); boxw('paint', a, b, n, -.02, .14, nb * FH - .12, nb * FH + .14, '#55504c')
            if L < 7 and L > 3.4 and end: col_('pbackb', (a + b) / 2 - u * 1.9, (a + b) / 2 + u * 1.9, 0, nb, FH, 1, n, .03); col_('pback', (a + b) / 2 - u * 1.9, (a + b) / 2 + u * 1.9, nb, F, FH, 1, n, .03)
            continue
        fr = n @ fd > .2; wallt('psideb', a, b, -BASE, 0); N_ = bays(a, b, u, L, 3.8); st = len(N_) // 2 if len(N_) > 2 else -1
        for i, (p, q) in enumerate(N_):
            if fr: t = 'pliv' if i % 3 != 2 else 'pbed'
            else: t = 'pstair' if i == st or (len(N_) > 7 and i in (2, len(N_) - 3)) else 'pback'
            if not fr and len(N_) > 7 and i == st: t = 'pback'
            o = .7 if t == 'pliv' else .25 if t == 'pstair' else 0; col_(t + 'b', p, q, 0, nb, FH, i, n, o); col_(t, p, q, nb, F, FH, i, n, o)
            if o: [wallq('paint', *e, 0, nb * FH, col='#6c6560') or wallq('paint', *e, nb * FH, H, col='#d5d6d3') for e in ((p, p + n * o), (q + n * o, q))]
            if t == 'pliv': [boxw('paint', p, q, n, o - .05, o + .14, j * FH - .12, j * FH + .06, W_ if j > nb else '#8f8782', True, True) for j in range(F + 1)]
            if t == 'pstair': door((p + q) / 2, u, n, canopy='#5a5450', wall='psideb', dep=1.9); boxw('paint', p, q, n, 0, .5, H, H + 2.4, '#e3e4e1')
        for i in range(len(N_) + 1): p = a + u * L * i / len(N_); boxw('paint', p - u * .16, p + u * .16, n, -.04, .85 if fr else .12, nb * FH, H + .5, W_) if fr or i in (0, len(N_)) else None
        boxw('paint', a, b, n, -.05, .95 if fr else .22, nb * FH - .14, nb * FH + .16, '#55504c', True, True); boxw('paint', a, b, n, -.05, .5 if fr else .2, (F - 2) * FH - .1, (F - 2) * FH + .12, '#8b8d8c', True, True)
        A, B_, A1, B1 = a + n * .75, b + n * .75, a - n * 1.1, b - n * 1.1      # 지붕 끝 초록 경사판
        quad('paint', V(A, H + .3), V(B_, H + .3), V(B1, H + 1.7), V(A1, H + 1.7), None, GN); quad('paint', V(A, H - .05), V(B_, H - .05), V(B_, H + .3), V(A, H + .3), None, '#dfe2df'); quad('paint', V(A1, H + 1.7), V(B1, H + 1.7), V(B1, H + .1), V(A1, H + .1), None, '#b9bcb8') if 0 else quad('paint', V(B1, H + .05), V(A1, H + .05), V(A1, H + 1.7), V(B1, H + 1.7), None, '#b9bcb8'); [tri('paint', *q_, ((0, 0),) * 3, '#dfe2df') for q_ in ((V(A1, H + .05), V(A, H + .05), V(A1, H + 1.7)), (V(B_, H + .05), V(B1, H + .05), V(B1, H + 1.7)))]
    cap('roof', B.poly, H + .05); [boxw('paint', a, b, n, -.25, .05, H - .1, H + .8, '#e3e1dc') for a, b, u, n, L in B.E if abs(n @ ax) > .8]
    for s in (-.28, .22): p = B.m + ax * re[4] * s; (B.poly.buffer(-2.5).contains(Point(p))) and penth(B, p, ax, np.array((-ax[1], ax[0])), 2.4, 2.1, H, 3.4, '#e6e7e4', '#5f9f88')
    fl.sort(key=lambda v: -v[0]); [flank(k, v[1], v[2], v[3], v[4], v[5], H, 3.9, .5, -v[5] * .14) for v in fl[:2]]
# ════ 동인샤인빌 ════
def dongin(k, d):
    TX.update({n: v for n, v in btex.etc_tex().items() if n[0] == 's'}); FH = 2.8; F = d['F']; H = F * FH; B = Bld(d['pp'][0], d['c']); W_ = '#eff1f3'
    for a, b, u, n, L in B.E:
        wallt('sside', a, b, -BASE, 0)
        if L < 20: wallt('sside', a, b, 0, H); L > 8 and flank(k, a, b, u, n, L, H, 6.5, 1.5); continue
        if n[1] > 0:                                     # 남쪽: 배가 부른 둥근 발코니, 사이에 민 벽과 계단실 유리
            nu = 4; w = L / nu
            for j in range(nu):
                a0 = a + u * w * j; seg = [(0, .04, 'w'), (.04, .36, 'c'), (.36, .44, 'w'), (.44, .56, 's'), (.56, .64, 'w'), (.64, .96, 'c'), (.96, 1, 'w')]
                for s0, s1, t in seg:
                    p, q = a0 + u * w * s0, a0 + u * w * s1
                    if t == 'w': wallt('sside', p, q, 0, H); boxw('paint', p, q, n, 0, .3, 0, H + .7, W_)
                    elif t == 's': col_('sstair', p, q, 0, F, FH, j); door((p + q) / 2, u, n, canopy='#dfe3e6', col='#dfe3e6', dep=2.4)
                    else:
                        K_ = 7; ww = float(np.hypot(*(q - p))); pt = [p + u * ww * t_ + n * 1.15 * sin(pi * t_) ** .8 for t_ in np.linspace(0, 1, K_ + 1)]
                        for i in range(K_):
                            wallq('sliv', pt[i], pt[i + 1], 0, H, i / K_, (i + 1) / K_, -F / 4, 0)
                            for f_ in range(F + 1): y = f_ * FH; e = norm(pt[i + 1] - pt[i]); e = np.array((-e[1], e[0])); wallq('paint', pt[i] + e * .08, pt[i + 1] + e * .08, y - .12, y + .1, col=W_)
                        for y in (0, H): cap('paint', Polygon([p, *pt, q]), y + .1, '#dfe3e6', up=True)
        else:
            N_ = bays(a, b, u, L, 3.9); [col_('sback', p, q, 0, F, FH, i) for i, (p, q) in enumerate(N_)]; [boxw('paint', p - u * .15, p + u * .15, n, 0, .25, 0, H + .6, W_) for p in [a + u * L * i / 8 for i in range(9)]]
    cap('paint', B.poly, H + .04, '#4f9a78'); parapet(B, H, 1.0, W_, t=.3, inn='#dfe3e6'); e = max(B.E, key=lambda v: v[4]); [penth(B, B.m + e[2] * e[4] * s, e[2], e[3], 2.6, 2.4, H, 3.0, '#e9ecef', '#4f9a78') for s in (-.375, -.125, .125, .375)]
# ════ 옥수이테크빌 ════
def etech(k, d):
    TX.update({n: v for n, v in btex.etc_tex().items() if n[0] == 'e'}); FH = 2.8; F = d['F']; H = F * FH + 1; B = Bld(d['pp'][0], d['c'])
    for a, b, u, n, L in B.E:
        if L < 16:
            wallt('ewhite' if n[1] > 0 else 'ecor', a, b, 2.9, H + 1.6); wallt('ewhite', a, b, -BASE, 0)
            if n[1] > 0: flank(k, a, b, u, n, L, H + 1.6, 7.0, 2.2); boxw('eglass', a + u * .2, a + u * 1.9, n, 0, .35, 3, H + .8)
        else:
            N_ = bays(a, b, u, L, 3.8); wallt('ecor', a, b, -BASE, 0)
            for i, (p, q) in enumerate(N_): o = .8 if i % 3 != 1 else .2; col_('eliv', p, q, 1, F, FH, i, n, o); [wallq('paint', *e, FH, F * FH, col='#8fa6ba') for e in ((p, p + n * o), (q + n * o, q))]; [boxw('paint', p, q, n, o - .05, o + .1, j * FH - .1, j * FH + .06, '#dfe3e6', True, True) for j in range(1, F + 1)]
            wallt('ecor', a, b, F * FH, H + .8); [boxw('paint', p - u * .25, p + u * .25, n, -.4, .9, -BASE, FH, '#9fb0c0') for p in [a + u * L * i / len(N_) for i in range(len(N_) + 1)]]
    inn = B.poly.buffer(-1.4, join_style=2); [wallq('paint', a, b, -BASE, FH, col='#6a7278') for a, b, u, n, L in edges(list(inn.exterior.coords)[:-1])]; cap('paint', B.poly.buffer(.8, join_style=2).intersection(B.poly.buffer(.8)), FH - .02, '#cfc9bb', up=False); cap('paint', B.poly, FH, '#8a9298')
    cap('paint', B.poly, H + .5, '#8a5a48'); parapet(B, H + .4, .8, '#8fa6ba', t=.3); e = max(B.E, key=lambda v: v[4]); penth(B, B.m, e[2], e[3], 2.8, 2.2, H + .5, 3.0, '#a9b8c4', '#6a7f92')
FN = dict(H=hyundai, U=eoullim, P=pungnim, S=dongin, E=etech)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); ks = sys.argv[2:] or list(DONG); fp = os.path.join(HERE, 'logos.json'); J = json.load(open(fp)) if os.path.exists(fp) else {}
    for k in ks:
        G.clear(); TX.clear(); LG.clear(); im = btex.Image.new('RGB', (256, 256), btex.hx('#b9b8b2')); TX['roof'] = btex.enc({'roof': (btex.noise(btex.noise(im, 6, 8), 5, 9, 5), [6, 6])})['roof']; R0.seed(k); FN[k[0]](k, DONG[k]); [TX.pop(m) for m in list(TX) if m not in G]; save(os.path.join(out, f'{k}.glb'), f'Oksu{k}'); J[k] = LG.get(k, [])
    json.dump(dict(sorted(J.items())), open(fp, 'w'))
