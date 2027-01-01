# 한남더힐 101~132동과 더줌아트센터: 동마다 GLB 하나. 원점 = 동 가운데, y 0 = 1층 바닥, 1 단위 = 1 m, -z가 북쪽
# python3 tower.py 출력폴더 [동 번호…]
import sys, random
from layout import *; from bld import *
O = sys.argv[1]; ONLY = [int(a) for a in sys.argv[2:]]; os.makedirs(O, exist_ok=True); LOGO = {}      # 로고 자리: 동 → (raw 점, 방향, 높이, 폭)
COP, WHT = '#ffffff', '#edebe5'
def vents(M, Q, y, n, r):                                # 지붕 위 둥근 환기통
    a, b = (Q[0] + Q[3]) / 2, (Q[1] + Q[2]) / 2
    for i in range(n): c = a + (b - a) * (i + .5) / n + unit(Q[3] - Q[0]) * r.uniform(-2, 2); M.bar('metal', (c[0], y, c[1]), (c[0], y + .7, c[1]), .22, '#d9dcdd', 7)
def punched(F, H, F0, m, r, big_=False, skip=(), rail='bar', fh=3.0, top=.0):      # 돌벽 + 층마다 창. big_: 거실 쪽 넓은 창
    L = F.L; holes = []; W = []; pat = ([('fs', 3.3, 2.2, 1), ('w1', .75, 1.5, 0), ('w2', 1.9, 1.65, 1), ('fs', 2.9, 2.2, 1)] if big_ else [('w2', 1.75, 1.6, 0), ('w1', .7, 1.4, 0), ('w1', .7, 1.4, 0), ('w2', 1.6, 1.6, 0)]); gap = 1.05 if big_ else 1.3; B = []; u = 0; i = 0
    while u + pat[i % 4][1] < L - 2.0: B.append([pat[i % 4], u]); u += pat[i % 4][1] + gap; i += 1
    if not B: return F.wall(m, 0, L, F0, H)
    tot = B[-1][1] + B[-1][0][1]; off = (L - tot) / 2
    for (k, w, h, full), u0 in B:
        u0 += off
        if any(a < u0 + w and b > u0 for a, b in skip): continue
        for f in range(int(round((H - top) / fh))):
            y0 = f * fh + (.28 if full and h > 2 else .85); y1 = y0 + h
            if y0 < F0 or y1 > H - .25: continue
            holes.append((u0, u0 + w, y0, y1)); W.append((k, u0, u0 + w, y0, y1, rail if full else None))
    F.wall(m, 0, L, F0, H, holes)
    for k, a, b, c, d, rl in W: F.win(k, a, b, c, d, r=r, rail=rl, rc='#bfb6a6' if m == 'stc' else '#c9c6be')
    return holes
def stairglass(F, u0, u1, H, r, d=.5, m='st'):          # 계단실: 돌 옆벽 + 세로 유리 띠 + 아래 현관
    F.box(m, u0, u1, -1.2, H + 1.6, 0, d, f='lrt'); w = (u1 - u0) * .2; F.wall(m, u0, u1, -1.2, H + 1.6, [(u0 + w, u1 - w, 0, H + .6)], d); n = max(1, round((H - 2.6) / 6))
    F.win('door', u0 + w, u1 - w, 0, 2.5, .35, d, i=0)
    for i in range(n): F.win('strip', u0 + w, u1 - w, 2.6 + (H - 2) * i / n, 2.6 + (H - 2) * (i + 1) / n, .18, d, r=r)
    F.box('paint', u0 - .2, u1 + .2, 2.5, 2.68, d, d + 1.3, '#dcdad4')
def tower(M, d, n, r):                                   # 탑상동 120~129
    a, b, c, e = [np.array((X(p[0]), Z(p[1]))) - ORG for p in d['w'][0]]; Q = cw([a, b, c, e]); H = d['F'] * 3.0 + .6; m = 'stc' if n % 2 else 'st'
    # 네 귀를 조금 물리고 변마다 가운데를 내민다 → 스카이뷰의 톱니 윤곽
    for i in range(4):
        p, q = Q[i], Q[(i + 1) % 4]; u = unit(q - p); nn = np.array((-u[1], u[0])); L = np.hypot(*(q - p)); south = nn[1] > .2; big_ = nn[1] > 0; k0, k1 = (3.6, 3.6) if i % 2 == 0 else (4.4, 3.0); dp = 1.1
        A, B = p + u * dp - nn * dp, q - u * dp - nn * dp; F1 = Fr(M, A, A + u * (k0 - dp)); F3 = Fr(M, B - u * (k1 - dp), B); F2 = Fr(M, p + u * k0, q - u * k1)
        for G, hi in ((F1, 0), (F3, 0)):                # 귀퉁이 칸: 유리 난간 달린 모서리 창
            hs = [(.35, G.L - .35, f * 3 + .3, f * 3 + 2.55) for f in range(d['F'])]; G.wall(m, 0, G.L, -2, H, hs); [G.win('w2', *h, .25, r=r, rail='glass' if big_ else None) for h in hs]
        F2.box(m, 0, F2.L, -2, H, -dp, 0, f='lr')
        if not big_ and i == NORTH(Q): w = 4.0; c0 = F2.L * .5; punched(F2, H, -2, m, r, False, [(c0 - w / 2 - .3, c0 + w / 2 + .3)]); stairglass(F2, c0 - w / 2, c0 + w / 2, H, r, .9, m)
        else: punched(F2, H, -2, m, r, big_, rail='glass')
        for f in range(3, d['F'], 3): F2.box('paint', -.02, F2.L + .02, f * 3 - .02, f * 3 + .1, 0, .06, '#cfc9bd')
    R = [v for i in range(4) for v in (lambda p, q, u, nn, k0, k1: [p + u * 1.1 - nn * 1.1, p + u * k0 - nn * 1.1, p + u * k0, q - u * k1, q - u * k1 - nn * 1.1])(Q[i], Q[(i + 1) % 4], unit(Q[(i + 1) % 4] - Q[i]), (lambda u: np.array((-u[1], u[0])))(unit(Q[(i + 1) % 4] - Q[i])), *((3.6, 3.6) if i % 2 == 0 else (4.4, 3.0)))]
    flat(M, 'conc', R, H, True); I0 = inset(Q, .5); [Fr(M, x, y).q(m, 0, np.hypot(*(np.array(y) - x)), H, H + .9, 0) for x, y in zip(R, R[1:] + R[:1])]; [Fr(M, y, x).q('paint', 0, np.hypot(*(np.array(y) - x)), H, H + .9, 0, '#dedbd3') for x, y in zip(R, R[1:] + R[:1])]
    # 옥상: 물러난 층(흰 벽 + 넓은 창) 위에 청록 지붕
    P1 = inset(Q, 4.2); h1 = H + 3.0
    for x, y in zip(P1, P1[1:] + P1[:1]): G = Fr(M, x, y); k = int((G.L - 1) // 4.2); hs = [(1 + i * 4.2, 1 + i * 4.2 + 3.1, H + .35, H + 2.6) for i in range(k)]; G.wall('st', 0, G.L, H, h1, hs); [G.win('fs', *h, .2, r=r) for h in hs]
    slab(M, inset(P1, -.9), h1, h1 + .3, 'paint', 'paint', WHT); cen = sum(Q) / 4; u = unit(Q[1] - Q[0]); v = unit(Q[3] - Q[0]); L1, L2 = np.hypot(*(P1[1] - P1[0])), np.hypot(*(P1[3] - P1[0]))
    if d.get('low'): ibox(M, cen + v * L2 * .24, u, L1 * .34, L2 * .24, h1 + .3, h1 + 2.1, 'copper'); ibox(M, cen - v * L2 * .34 - u * L1 * .22, u, L1 * .24, L2 * .15, h1 + .3, h1 + 1.9, 'copper'); ibox(M, cen - u * L1 * .5 - v * L2 * .05, u, 3, 2.6, h1 + .3, h1 + 3.4, 'st', None, 'paint')
    else:
        K = inset(P1, 1.6); slab(M, K, h1 + .3, h1 + 1.0, 'paint', 'copper', WHT, False); ibox(M, cen - v * L2 * .3, u, 2.6, 2.1, h1 + 1, h1 + 3.2, 'st', None, 'paint'); ibox(M, cen - v * L2 * .05, u, 1.4, 1, h1 + 1, h1 + 1.6, 'paint', WHT)
        for s in (-.9, .9): M.bar('metal', (*((cen + v * L2 * .22 + u * s)[:1]), h1 + 1, (cen + v * L2 * .22 + u * s)[1]), (*((cen + v * L2 * .22 + u * s)[:1]), h1 + 1.6, (cen + v * L2 * .22 + u * s)[1]), .6, '#e4e6e6', 9)
    G = Fr(M, Q[NORTH(Q)], Q[(NORTH(Q) + 1) % 4]); num(G, n, 2.35, H - 3.4, 1.15, -1.06)
def NORTH(Q): return min(range(4), key=lambda i: (lambda u: u[0])(unit(Q[(i + 1) % 4] - Q[i])))      # 바깥 방향이 북쪽에 가장 가까운 변(왼 → 오른쪽이 서쪽)
def hidden(d, k, p, q):                                  # 이웃 날개에 붙은 끝벽인가
    u = unit(q - p); nn = np.array((-u[1], u[0])); m = (p + q) / 2 + nn * .9 + ORG; pt = Point(m[0] * S + OX, m[1] * S + OZ); return any(Polygon(w).buffer(.8).contains(pt) for j, w in enumerate(d['w']) if j != k)
def slabs(M, d, n, r):                                   # 판상동 102·114~119: 남쪽 유리 발코니 띠, 북쪽 흰 돌벽
    nF = d['F']
    for k, w in enumerate(d['w']):
        a, b, c, e = [np.array((X(p[0]), Z(p[1]))) - ORG for p in w]; H = nF * 3.1 + .5; m = 'st'      # a→b 북쪽, c→e 남쪽
        N_, E_, S_, W_ = Fr(M, b, a), Fr(M, c, b), Fr(M, e, c), Fr(M, a, e)
        # 북쪽: 창 난 벽과 계단실
        cs = [N_.L * .5] if N_.L > 16 else []; hs = punched(N_, H, -2, m, r, False, [(q - 2.4, q + 2.4) for q in cs], fh=3.1); [stairglass(N_, q - 1.9, q + 1.9, H, r, 1.5) for q in cs]
        for u0 in ((.0, .0) if N_.L < 16 else (N_.L * .2, N_.L * .74)):
            if u0: N_.box(m, u0, u0 + 3.6, -2, H + .5, 0, .8, f='lrt'); g = [(u0 + .9, u0 + 2.7, f * 3.1 + .8, f * 3.1 + 2.45) for f in range(nF)]; N_.wall(m, u0, u0 + 3.6, -2, H + .5, g, .8); [N_.win('w2', *h, .22, .8, r=r) for h in g]
        # 남쪽: 층마다 흰 바닥판 띠 + 유리 난간 발코니와 내민 유리 칸을 엇갈려
        L = S_.L; nb = max(2, round(L / 6.4)); bw = L / nb; de = 1.7
        S_.q('stg', 0, L, -2, .0, 0)
        for f in range(nF):
            y = f * 3.1 + .15
            for i in range(nb):
                u0, u1 = i * bw, (i + 1) * bw; bay = (f // 2 + i) % 2 == 0
                S_.wall('st', u0, u1, y - .15, y + 2.95, [(u0 + .25, u1 - .25, y + .05, y + 2.5)], -de + .25); S_.win('fs', u0 + .25, u1 - .25, y + .05, y + 2.5, .12, -de + .25, r=r)
                if bay: S_.box('paint', u0 + .5, u1 - .5, y + .05, y + 2.62, -de + .25, .1, '#3d4246', 'lrt'); hw = (u1 - u0 - 1) / 2; [S_.glass('w3', u0 + .5 + hw * j, u0 + .5 + hw * (j + 1), y + .05, y + 2.55, .1, 0 if j else 4) for j in (0, 1)]
            S_.box('paint', 0, L, y - .3, y + .05, -de + .25, .25, WHT, 'flrtb'); S_.rail(.05, L - .05, y + .05, 1.05, .2, 'glass')
        S_.box('paint', 0, L, H - .35, H + .1, -de + .2, .45, WHT, 'flrtb')
        for i in range(1, nb):
            if i % 2 == 0: S_.box('st', i * bw - .14, i * bw + .14, 0, H, -de + .2, .28, None, 'flr')
        # 끝벽: 흰 돌판 벽(번호·단지 이름)
        for G, p, q in ((E_, c, b), (W_, a, e)):
            if hidden(d, k, p, q): G.q('st', 0, G.L, -2, H + .6); continue
            hs = [(G.L * .5 - .5, G.L * .5 + .5, f * 3.1 + .9, f * 3.1 + 2.3) for f in range(nF)] if G is W_ and n in (102, 119) else []; G.wall('st', 0, G.L, -2, H + .6, hs); [G.win('w1', *h, r=r) for h in hs]
            if G is E_: num(G, n, G.L * (.72 if n == 118 else .5), H - 4.6, 1.5); LOGO.setdefault(n, []).append((*R2(G.p(G.L * .5, 0, .06)), G, G.L * .5, H - 2.6, 4.4))
            elif n not in (117, 118): num(G, n, G.L * .5, H - 4.2, 1.4)
        Q = cw([a, b, c, e]); flat(M, 'copper', Q, H + .35); parapet(M, inset(Q, -.25), H, .62, .5, 'paint', WHT); vents(M, [a, b, c, e], H + .35, 3, r)
        if cs: cen = (a + b) / 2 * .72 + (c + e) / 2 * .28; ibox(M, cen, b - a, 1.9, np.hypot(*(e - a)) * .2, H, H + 2.5, 'st', None, 'paint')
def R2(p): return (p[0] + ORG[0], p[2] + ORG[1])
def courts(M, d, n, r):                                  # 130~132동: 크림색 돌벽, 세로살 난간 창
    for k, w in enumerate(d['w']):
        a, b, c, e = [np.array((X(p[0]), Z(p[1]))) - ORG for p in w]; H = d['F'] * 3.0 + .5; Q = cw([a, b, c, e]); F4 = {'n': Fr(M, b, a), 'e': Fr(M, c, b), 's': Fr(M, e, c), 'w': Fr(M, a, e)}
        for s_, G in F4.items():
            if s_ in 'ew':
                if hidden(d, k, G.a, G.b): G.q('stc', 0, G.L, -3, H + .7); continue
                punched(G, H + .7, -3, 'stc', r, True, top=.7); num(G, n, G.L * .5, H - .55, .9) if k == 0 and s_ == 'w' else None
            elif s_ == 'n' : q = G.L * .5; punched(G, H + .7, -3, 'stc', r, False, [(q - 2.1, q + 2.1)], top=.7); stairglass(G, q - 1.7, q + 1.7, H, r, 1.6, 'stc')
            else:                                        # 거실 쪽: 칸을 엇갈려 내민다
                nb = max(1, round(G.L / 8)); bw = G.L / nb
                for i in range(nb):
                    dd = .9 if i % 2 == 0 else 0.; u0, u1 = i * bw, (i + 1) * bw; G.box('stc', u0, u1, -3, H + .7, 0, dd, None, 'lrt') if dd else None
                    hs = [h for f in range(d['F']) for h in ((u0 + .9, u0 + bw * .56, f * 3 + .4, f * 3 + 2.5), (u0 + bw * .66, u1 - .9, f * 3 + .4, f * 3 + 2.5))]; G.wall('stc', u0, u1, -3, H + .7, hs, dd); [G.win('w3' if j % 2 == 0 else 'w2', *h, .25, dd, r=r, rail='bar', rc='#c2b49e') for j, h in enumerate(hs)]
        flat(M, 'copper', Q, H + .2); parapet(M, Q, H + .2, .5, .4, 'paint', WHT); vents(M, [a, b, c, e], H + .2, 2, r)
        cen = (a + b) / 2 * .6 + (c + e) / 2 * .4; ibox(M, cen, b - a, 2, 2.4, H, H + 2.6, 'stc', None, 'paint')
def dens(L, st):                                         # 꺾은선을 매끈하게 잘게
    l = smooth(LineString(L), 2); k = max(3, round(l.length / st)); return [np.array(l.interpolate(i / k, normalized=True).coords[0]) for i in range(k + 1)]
def villa(M, d, n, r):                                   # 둥근 빌라 103·104·106·107·110·111: 3층, 처마 넓은 청록 지붕
    out = [(X(p[0]), Z(p[1])) for p in d['out']]; inn = [(X(p[0]), Z(p[1])) for p in d['in_']]; A, B = np.array(out) - ORG, np.array(inn) - ORG; H = 3 * 3.5 + .5; fh = 3.5; lo = LineString(A).length; nb = max(5, round(lo / 7.2)); O_, I_ = dens(A, lo / nb), dens(B, LineString(B).length / nb); nb = len(O_) - 1; I_ = [np.array(LineString(I_).interpolate(i / nb, normalized=True).coords[0]) for i in range(nb + 1)]
    sgn = 1 if np.array((-(O_[1] - O_[0])[1], (O_[1] - O_[0])[0])) @ (O_[0] - I_[0]) > 0 else -1; Os = O_ if sgn > 0 else O_[::-1]; Is = I_ if sgn > 0 else I_[::-1]
    for i, (a, b) in enumerate(zip(Os, Os[1:])):        # 남쪽(바깥) 호: 2층 높이 큰 창 · 발코니 · 맨 위 물러난 층
        G = Fr(M, a, b); L = G.L; t = i % 3; G.q('stg', 0, L, -1.5, 0, 0)
        if t == 1: hs = [(.9, L - .9, .15, 6.3)]; G.box('st', 0, L, 0, 7, 0, 1.2, None, 'lrt'); G.wall('st', 0, L, 0, 7, hs, 1.2); G.win('tall', *hs[0], .5, 1.2, r=r)
        else:
            for f in (0, 1):
                y = f * fh; G.wall('st', 0, L, y, y + fh, [(.5, L - .5, y + .15, y + 2.9)], -1.2); G.win('fs', .5, L - .5, y + .15, y + 2.9, .15, -1.2, r=r); G.box('paint', 0, L, y + fh - .35, y + fh, -1.2, .35, WHT, 'flrtb'); G.rail(.1, L - .1, y, 1.0, .2, 'glass')
                if t == 2 and f == 0 and i % 2: G.M.quad('paint', G.p(.3, y + 3.0, -.2), G.p(L - .3, y + 3.0, -.2), G.p(L - .3, y + 2.35, 1.7), G.p(.3, y + 2.35, 1.7), col='#f0eee8')      # 접는 차양
        G.wall('st', 0, L, 7, H, [(.4, L - .4, 7.15, 9.9)], -2.2); G.win('fs', .4, L - .4, 7.15, 9.9, .15, -2.2, r=r); G.M.quad('pave', G.p(0, 7.02, .2), G.p(L, 7.02, .2), G.p(L, 7.02, -2.2), G.p(0, 7.02, -2.2)); G.rail(.05, L - .05, 7.0, 1.0, .15, 'glass')
        G.box('st', -.16, .16, -1.5, H, -2.3, 1.9 if i % 2 == 0 else .5, None, 'flrt')      # 방사형 벽
        if i % 2 == 0: [G.box('hedge', .5, L - .5, 7.05, 7.7, -.35, -.02, None, 'flrt')]
    G.box('st', L - .16, L + .16, -1.5, H, -2.3, 1.9, None, 'flrt')
    for i, (b, a) in enumerate(zip(Is, Is[1:])):        # 안쪽 호: 돌벽 + 창, 가운데 승강기 탑
        G = Fr(M, a, b); punched(G, H, -1.5, 'st', r, False, fh=3.5)
    ends = [(Is[0], Os[0]), (Os[-1], Is[-1])]
    for j, (a, b) in enumerate(ends): G = Fr(M, a, b); hs = [(G.L * .5 - .6, G.L * .5 + .6, f * 3.5 + .9, f * 3.5 + 2.5) for f in (0, 1, 2)] if G.L > 6 else []; G.wall('st', 0, G.L, -1.5, H, hs); [G.win('w1', *h, r=r) for h in hs]; num(G, n, G.L * .25, 6.9, 1.1) if j == 0 else None
    OO = [o + unit(o - q) * 1.5 for o, q in zip(Os, Is)]; II = [q - unit(o - q) * .5 for o, q in zip(Os, Is)]; RR = [o * .35 + q * .65 for o, q in zip(Os, Is)]; V = lambda p, y: (p[0], y, p[1]); k = 2.4; s = 0      # 지붕: 바깥으로 살짝 낮아지는 거멀접기
    for i in range(nb):
        w0, w1 = np.hypot(*(OO[i + 1] - OO[i])), np.hypot(*(OO[i] - RR[i])); M.quad('copper', V(OO[i], H + .25), V(OO[i + 1], H + .25), V(RR[i + 1], H + 1.25), V(RR[i], H + 1.25), uv=((s / k, 0), ((s + w0) / k, 0), ((s + w0) / k, w1 / k), (s / k, w1 / k))); M.quad('copper', V(RR[i], H + 1.25), V(RR[i + 1], H + 1.25), V(II[i + 1], H + .55), V(II[i], H + .55), uv=((s / k, 0), ((s + w0) / k, 0), ((s + w0) / k, 2), (s / k, 2))); s += w0
        Fr(M, OO[i], OO[i + 1]).q('paint', 0, w0, H - .1, H + .27, 0, '#c9dcdb'); Fr(M, II[i + 1], II[i]).q('paint', 0, np.hypot(*(II[i + 1] - II[i])), H - .1, H + .57, 0, WHT); M.quad('paint', V(OO[i + 1], H - .1), V(OO[i], H - .1), V(II[i], H - .1), V(II[i + 1], H - .1), col='#dedbd4')
    for a, b in ((II[0], OO[0]), (OO[-1], II[-1])): G = Fr(M, a, b); G.q('paint', 0, G.L, H - .1, H + .5, 0, WHT); M.tri('paint', [V(a, H + .4), V(b, H + .2), V((RR[0] if a is II[0] else RR[-1]), H + 1.25)], col=WHT)
    for t in (.28, .74):                                 # 흰 승강기·계단 탑(안뜰 쪽)과 어두운 중정
        i = int(t * nb); a, b = Is[i], Is[i + 1]; c = (a + b) / 2; v = unit(c - (Os[i] + Os[i + 1]) / 2); ibox(M, c + v * 2.2, v, 3.4, 3.1, -1.5, H + 2.4, 'st', None, 'paint'); ibox(M, c + v * 8.0, v, 2.6, 2.9, -1.5, 3.2, 'st', None, 'groof'); ibox(M, c - v * 3.1, v, 2.0, 2.6, H + .6, H + 1.35, 'dstone', None, 'glsd'); G = Fr(M, *cw([c + v * 10.6 - np.array((-v[1], v[0])) * 2, c + v * 10.6 + np.array((-v[1], v[0])) * 2, c])[0:2]); q = np.array((-v[1], v[0])); G = Fr(M, c + v * 10.62 + q * 1.4, c + v * 10.62 - q * 1.4); G = G if G.n @ v > 0 else Fr(M, G.b, G.a); G.glass('door', 0, 2.8, 0, 2.6, .01, 0)
def terrace(M, d, n, r):                                # 계단식 테라스동 101·105·108·109·112·113: 남쪽으로 층마다 물러나며 화분·난간
    a, b, c, e = [np.array((X(p[0]), Z(p[1]))) - ORG for p in d['w'][0]]; nF = d['F']; fh = 3.3; SM = 'stc' if n == 101 else 'stb'; dep = np.hypot(*(e - a)); v0, v1 = (e - a), (c - b); bk = .58 if n != 101 else .62; st = (1 - bk) / (nF - 1)
    for f in range(nF):
        k = 1 - st * f if f else 1.; y = f * fh; A, B, C_, D = a, b, b + v1 * k, a + v0 * k; G = Fr(M, D, C_); L = G.L; nb = max(2, round(L / 6)); bw = L / nb; hs = [(i * bw + .55, (i + 1) * bw - .55, y + .15, y + 2.65) for i in range(nb)]; G.wall(SM, 0, L, y - (1.5 if f == 0 else 0), y + fh, hs); [G.win('fs', *h, .35, r=r, rc='#a99c86') for h in hs]
        for s_, p, q in (('e', C_, B), ('w', A, D)): F = Fr(M, p, q); ho = [(F.L * t, F.L * t + 1.9, y + 1.5, y + 2.3) for t in ((.2, .6) if F.L > 9 else (.3,))]; F.wall(SM, 0, F.L, y - (1.5 if f == 0 else 0), y + fh, ho); [F.win('band', *h, .2, r=r) for h in ho]
        if f: k0 = 1 - st * (f - 1) if f > 1 else 1.; P0, P1 = a + v0 * k0, b + v1 * k0; T = Fr(M, P0, P1); w = dep * (k0 - k); M.quad('pave', T.p(0, y + .02), T.p(T.L, y + .02), T.p(T.L, y + .02, -w), T.p(0, y + .02, -w)); T.rail(.1, T.L - .1, y, 1.05, -.1, 'glass'); [T.box('hedge', i * bw + .3, i * bw + bw * .45, y, y + .75, -.75, -.2, None, 'flrtk') for i in range(nb) if r.random() < .8]
        for i in range(nb + 1): u = min(max(i * bw, .12), L - .12); G.box(SM, u - .12, u + .12, y, y + fh, 0, .9, None, 'flrt') if i % 2 == 0 else None
    H = nF * fh; N_ = Fr(M, b, a); punched(N_, H + .6, -1.5, SM, r, False, [(N_.L * .5 - 2, N_.L * .5 + 2)], fh=3.3, top=.6); stairglass(N_, N_.L * .5 - 1.7, N_.L * .5 + 1.7, H, r, .9, SM)
    k = 1 - st * (nF - 1); Q = cw([a, b, b + v1 * k, a + v0 * k]); flat(M, 'groof' if n != 101 else 'zincl', Q, H + .3); parapet(M, Q, H, .6, .35, 'paint', WHT); I = [np.array(q) for q in inset(Q, .1)]; u = unit(b - a); v = unit(e - a); w = np.hypot(*(v0 * k)); L = np.hypot(*(b - a)); cen = (a + b) / 2 + v * w / 2
    for s, g in ((-1, .25), (1, .24)):                  # 남색 테두리 지붕(ㄷ자)과 가운데 흰 계단탑
        c1 = cen + u * s * L * g; hx, hz = L * .17, w * .4; t = .95
        for o_, hu, hv in ((-v * (hz - t), hx, t), (v * (hz - t), hx, t), (u * s * (hx - t), t, hz)): ibox(M, c1 + o_, u, hu, hv, H + .3, H + 1.05, 'navy')
        ibox(M, c1, u, hx - 2 * t, hz - 2 * t, H + .3, H + .42, 'deck' if s > 0 else 'groof')
    ibox(M, cen - v * w * .18, u, 2.8, 2.6, H + .3, H + 3.0, 'st', None, 'paint'); num(Fr(M, a, a + v0 * k), n, w * .55, H - 1.5, .95)
def artc(M):                                             # 더줌아트센터: 접은 종이처럼 꺾인 흰 타공판 덩어리 + 붉은 나무 지붕, 1층 유리 로비, 주차장 입구
    Q = [np.array((X(p[0]), Z(p[1]))) - ORG for p in ART]; cen = sum(Q) / len(Q); Q = cw(Q); n = len(Q); r = random.Random(3); V = lambda p, y: (p[0], y, p[1]); m0 = [cen + (q - cen) * .86 for q in Q]; mid = [cen + (q - cen) * 1.05 for q in Q]; top = [cen + (q - cen) * .8 for q in Q]; yb = [4.4, 5.2, 3.6, 4.0, 4.8, 3.8]; ym = [10.5, 9.0, 11.5, 9.5, 12.0, 10.0]; yt = [18.5, 17.0, 19.5, 18.0, 16.5, 19.0]
    for i in range(n):
        j = (i + 1) % n; a, b = m0[i], m0[j]; G = Fr(M, a, b); k = max(1, round(G.L / 4)); [G.glass('shop', G.L * q / k, G.L * (q + 1) / k, .3, 5.4, 0) for q in range(k)]; G.q('dstone', 0, G.L, -1.6, .3, .03); M.quad('paint', V(mid[j], yb[j]), V(mid[i], yb[i]), V(cen, 4.2), V(cen, 4.2), col='#d6d9dd')
        e = (mid[i] + mid[j]) / 2 * 1.04 - cen * .04; ye = (ym[i] + ym[j]) / 2 + r.uniform(-1.5, 1.5)
        for T_, sh in (([(mid[i], yb[i]), (mid[j], yb[j]), (e, ye)], '#ffffff'), ([(mid[j], yb[j]), (top[j], yt[j]), (e, ye)], '#dfe3ea'), ([(top[j], yt[j]), (top[i], yt[i]), (e, ye)], '#f4f6f9'), ([(top[i], yt[i]), (mid[i], yb[i]), (e, ye)], '#d2d8e2')): M.tri('perf', [V(*q) for q in T_], col=sh)
        for p, y0, q, y1 in ((mid[i], yb[i], top[i], yt[i]), (e, ye, mid[i], yb[i]), (e, ye, mid[j], yb[j]), (e, ye, top[i], yt[i]), (e, ye, top[j], yt[j]), (mid[i], yb[i], mid[j], yb[j])): M.bar('metal', V(p, y0), V(q, y1), .09, '#eef0f3', 4)
        M.quad('deck', V(top[i], yt[i]), V(top[j], yt[j]), V(cen, 15.2), V(cen, 15.2)); M.bar('paint', V(top[i], yt[i]), V(top[j], yt[j]), .28, '#f2f3f5', 4); M.bar('paint', V(top[i], yt[i]), V(cen, 15.3), .2, '#f2f3f5', 4)
    ibox(M, cen + np.array((-6, 3)), (1, .6), 2.2, 1.8, 15, 17.6, 'paint', '#d8d4ca')
def main():
    global ORG
    meta = {}
    for n, d in DONG.items():
        ORG = np.array((X(d['c'][0]), Z(d['c'][1]))); r = random.Random(n * 7)
        if ONLY and n not in ONLY: continue
        M = Mesh(); {'T': tower, 'S': slabs, 'C': courts, 'V': villa, 'R': terrace}[d['k']](M, d, n, r); M.write(f'{O}/t{n}.glb')
    c = ARTP.centroid; ORG = np.array((X(c.x), Z(c.y)))
    if not ONLY: M = Mesh(); artc(M); M.write(f'{O}/art.glb')
    if not ONLY: json.dump({n: [[float(G.a[0] + d_[0]), float(G.a[1] + d_[1]), float(G.b[0] + d_[0]), float(G.b[1] + d_[1]), u, y, w] for (_, _, G, u, y, w) in L for d_ in [(X(DONG[n]['c'][0]), Z(DONG[n]['c'][1]))]] for n, L in LOGO.items()}, open(O + '/logo.json', 'w'))
if __name__ == '__main__': main()
