# 서울숲푸르지오 동 GLB 31개 만들기 — python3 tower.py 출력폴더 [동…]. 좌표는 동 한가운데가 0, 1층 바닥이 y = 0(m), 게임 배율 SB
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
import kit
from kit import *
import btex
FH = 2.9; BASE = 4.5                                     # 층 높이(m), 땅속으로 내리는 기초
UVT = (2, 4)                                            # 무늬 한 장 = 2칸 × 4층
def norm(v): v = np.array(v, float); return v / np.hypot(*v)
class Blk:
    def __init__(s, poly, n, c):
        P = [((x - c[0]) / SB, (z - c[1]) / SB) for x, z in list(poly.exterior.coords)[:-1]]; m = np.mean(P, 0); s.n = n; s.H = n * FH
        a, b = np.array(P[0]), np.array(P[1]); d = b - a; nn = np.array((-d[1], d[0])); P = P if nn @ ((a + b) / 2 - m) > 0 else P[::-1]; s.P = [np.array(p) for p in P]; s.poly = Polygon(P); s.m = m
    def edges(s):
        for i in range(4): a, b = s.P[i], s.P[(i + 1) % 4]; u = norm(b - a); yield a, b, u, np.array((-u[1], u[0])), float(np.hypot(*(b - a)))
def V(p, y): return (float(p[0]), float(y), float(p[1]))
def wallq(m, a, b, y0, y1, u0=0, u1=1, v0=0, v1=1, col=None): quad(m, V(a, y0), V(b, y0), V(b, y1), V(a, y1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)), col)
def boxw(m, a, b, n, o0, o1, y0, y1, col=None, top=True, bot=False, ends=True):      # 벽 a→b 앞 o0~o1로 튀어나온 상자
    A, B, A0, B0 = a + n * o1, b + n * o1, a + n * o0, b + n * o0; w = float(np.hypot(*(b - a))); t = (w / 4, (y1 - y0) / 4)
    wallq(m, A, B, y0, y1, 0, t[0], 0, t[1], col)
    if ends: wallq(m, A0, A, y0, y1, 0, .2, 0, t[1], col); wallq(m, B, B0, y0, y1, 0, .2, 0, t[1], col)
    if top: quad(m, V(A, y1), V(B, y1), V(B0, y1), V(A0, y1), ((0, 0), (t[0], 0), (t[0], .1), (0, .1)), col)
    if bot: quad(m, V(A0, y0), V(B0, y0), V(B, y0), V(A, y0), ((0, 0), (t[0], 0), (t[0], .1), (0, .1)), col)
def build(k, out):
    D_ = DONG[k]; c = D_['c']; kind = D_['k']; G.clear(); TX.clear(); TX.update(btex.tower_tex('d' if kind == 'd' else 'p')); TX['sign'] = (btex.num_tex(k), [1, 1]); R0.seed(k); two = kind == 'd'; SBT = 8 if two else 4; TB = 'sideb' if two else 'terra'; low = D_['F'] == 5; midp = two and k % 2 == 0
    ns = D_.get('F2') or [D_['F']] * len(D_['bp']); B = [Blk(p, n, c) for p, n in zip(D_['bp'], ns)]; nb = 3 if two else min(3, D_['F'] - 1) if D_['F'] > 5 else 1
    if 'corep' in D_: B.append(Blk(D_['corep'], D_['F'] + 1, c)); B[-1].core = 1
    EDGE, TRIM = ('#f0f0ed', '#5d6062') if two else ('#e2ded4', '#8f887c'); logos = []; sides = []; backs = []
    def hide(p, n, o=.35): return max([q.n for q in B if q is not blk and q.poly.contains(Point(p + n * o))] + [0])
    for blk in B:
        core = getattr(blk, 'core', 0)
        for a, b, u, n, L in blk.edges():
            nz, nx = n[1], n[0]
            if D_.get('ew'): face = 'front' if nx > .5 else 'back' if nx < -.5 else 'side'
            elif kind == 'c' and not core: face = 'front' if (nx > .5 or nz > .5) else 'back' if nx < -.5 else 'side'
            else: face = 'front' if nz > .35 else 'back' if nz < -.35 else 'side'
            if core: face = 'back'
            if two and not D_.get('ew') and abs(nz) < .9 and L < .66 * max(e[4] for e in blk.edges()): face = 'side'      # 비스듬한 긴 동의 짧은 옆벽
            cnt = max(1, round(L / (4.3 if face == 'front' else 3.9))); w = L / cnt; runs = []
            for i in range(cnt):
                p, q = a + u * w * i, a + u * w * (i + 1); f0 = hide((p + q) / 2, n)
                if f0 >= blk.n: runs.append(0); continue
                if face == 'front': t = ('liv', 'bed')[i % 2] if cnt % 2 == 0 and cnt < 4 else (['bed', 'liv', 'liv', 'bed'] * 9)[i] if cnt % 4 == 0 else ('bed' if i % 3 == 0 and cnt > 2 else 'liv')
                elif face == 'back': t = 'stair' if (i == cnt // 2 and cnt > 1) or core else 'back'
                else: t = 'side'
                runs.append((p, q, t, f0)); o = .75 if t == 'liv' else 0; u0 = (i + R0.randint(0, 1)) % 2 / 2; nn = blk.n
                for y0, y1, sx in ((0, nb, 'b'), (nb, nn, '')):
                    y0 = max(y0, f0)
                    if y1 <= y0: continue
                    if t == 'side':
                        if sx: wallq('sidebd' if two and y0 == 0 else 'sideb', p, q, y0 * FH, y1 * FH, i * w / SBT, (i + 1) * w / SBT, -y1 * FH / SBT, -y0 * FH / SBT); continue
                        e_ = 1 - (L - i * w) / 11; f_ = e_ + w / 11; pl = not two and (core or L < 5 or e_ < -.3)      # 물결 무늬 틀이 벽 오른쪽 끝에 한 줄로 서게
                        if midp and y1 > nb + 6: wallq('sidem', p, q, y0 * FH, (nb + 5) * FH, i * w / 11, (i + 1) * w / 11, -(nb + 5) / 4, -y0 / 4); y0 = nb + 5
                        wallq('sidep' if pl else 'side', p, q, y0 * FH, y1 * FH, e_, f_, -y1 / 4, -y0 / 4); continue
                    if low and sx and t in ('liv', 'bed'): wallq('pilo', p + n * o, q + n * o, y0 * FH, y1 * FH); o and [wallq('terra', *e, y0 * FH, y1 * FH, 0, .2, 0, .9) for e in ((p, p + n * o), (q + n * o, q))]; continue
                    v = (-y1 / 4, -y0 / 4); wallq(t + sx, p + n * o, q + n * o, y0 * FH, y1 * FH, u0, u0 + .5, *v)
                    if o: [wallq((TB if sx else 'side' if two else 'sidep'), *e, y0 * FH, y1 * FH, 0, .07, *v) for e in ((p, p + n * o), (q + n * o, q))]
                if o:                                    # 발코니 바닥판
                    for j in range(f0, nn + 1): boxw('paint', p, q, n, o - .02, o + .16, j * FH - .13, j * FH + .07, EDGE, True, True)
                if t == 'bed' and nn > 5:                # 실외기 선반
                    for j in range(max(f0, 1), nn, 1):
                        if R0.random() < .5: m_ = (p + q) / 2 + u * w * .36; boxw('paint', m_ - u * .42, m_ + u * .42, n, 0, .42, j * FH + .25, j * FH + .95, '#d5d6d3', True, True)
                wallq('sideb', p, q, -BASE, 0, 0, w / SBT, 0, BASE / SBT)
                if o: [wallq('sideb', *e, -BASE, 0, 0, .1, 0, .5) for e in ((p, p + n * o), (q + n * o, q))]; wallq(TB, p + n * o, q + n * o, -BASE, 0, 0, w / 4.2, 0, BASE / 3.2)
            vis = [r for r in runs if r]
            if not vis: continue
            if face in ('front', 'back') and not core:    # 세로 기둥: 칸 사이와 모서리
                for i in range(cnt + 1):
                    l, r = (runs[i - 1] if i else None), (runs[i] if i < cnt else None)
                    if not (l or r): continue
                    f0 = min(x_[3] for x_ in (l, r) if x_); p = a + u * w * i; h_ = .17; pr = .95 if face == 'front' else .16
                    if face == 'back' and 0 < i < cnt: continue
                    boxw('paint', p - u * h_, p + u * h_, n, -.05, pr, f0 * FH, blk.H + (.9 if two else 0), EDGE if two else ('#cbc5b7'), True)
                    if nb and f0 < nb: boxw(TB, p - u * (h_ + .04), p + u * (h_ + .04), n, -.05, pr + .05, max(f0 * FH, -1), nb * FH, None, True)
            if face in ('front', 'back'):                 # 아래층과 윗층 사이 띠
                for r in vis:
                    if r[3] < nb: o = .75 if r[2] == 'liv' else 0; boxw('paint', r[0], r[1], n, o - .05, o + .24, nb * FH - .22, nb * FH + .14, '#8d6556' if not two else '#b5b6b5', True, True)
            if face == 'side' and len(vis) == cnt and all(r[3] == 0 for r in vis) and not core: sides.append((L * (1.2 if nz > -.2 else 1), a, b, u, n, L, blk))
            if face == 'side' and len(vis) == cnt: boxw('paint', a, a + u * .3, n, -.05, .1, nb * FH, blk.H, EDGE); boxw('paint', b - u * .3, b, n, -.05, .1, nb * FH, blk.H, EDGE); boxw('paint', a, b, n, -.02, .12, nb * FH - .14, nb * FH + .1, '#8d6556' if not two else '#77797b')
            if face == 'back' and not core and L > 7:
                i = min((i for i in range(cnt) if runs[i] and runs[i][3] == 0), key=lambda i: abs(i - cnt // 2), default=None)
                if i is not None: backs.append((L, runs[i], u, n))
        # ── 지붕 ──
        P, H = blk.P, blk.H
        if core:
            T_ = V(blk.m, H + 2.6); q = [V(p + norm(p - blk.m) * .9, H) for p in P]; wallq; [tri('paint', q[i], q[(i + 1) % 4], T_, ((0, 0),) * 3, '#5f8f7c') for i in range(4)]; [tri('paint', q[(i + 1) % 4], q[i], V(blk.m, H - .1), ((0, 0),) * 3, '#48705f') for i in range(4)]; continue
        if two:                                          # 2차: 흰 난간벽 + 어두운 띠, 옥탑
            inn = [p + norm(blk.m - p) * .55 for p in P]; top = H + 1.15
            for a, b, u, n, L in blk.edges():
                boxw('paint', a - u * .16, b + u * .16, n, -.35, .17, H - .05, top, EDGE); boxw('paint', a, b, n, .16, .2, H + .28, H + .52, '#6b6e70', False); wallq('paint', b - n * .35, a - n * .35, H, top, col='#cfd0cd')
            quad('roof', *[V(p, H + .02) for p in P], [(p[0] / 6, p[1] / 6) for p in P]); e = list(blk.edges()); a, b, u, n, L = e[0]; W_ = float(np.hypot(*(P[2] - P[1]))); m = blk.m; f = min(.5, 6.4 / L); g = min(.52, 5 / W_); cx = m - n * W_ * .1
            Q = [cx - u * L * f / 2 + n * W_ * g / 2, cx + u * L * f / 2 + n * W_ * g / 2, cx + u * L * f / 2 - n * W_ * g / 2, cx - u * L * f / 2 - n * W_ * g / 2]
            for i in range(4): wallq('paint', Q[i], Q[(i + 1) % 4], H, H + 3.5, col='#e6e6e2')
            q2 = [p + norm(p - cx) * .5 for p in Q]; [wallq('paint', q2[i], q2[(i + 1) % 4], H + 3.45, H + 3.95, col='#64686a') for i in range(4)]; quad('paint', *[V(p, H + 3.95) for p in q2], None, '#8b8e8f'); quad('paint', *[V(p, H + 3.45) for p in q2[::-1]], None, '#64686a')
            for s in (-.34, .36): p = m + u * L * s + n * W_ * .18; cyl('paint', p[0], p[1], H, H + 1.1, .55, n=8, col='#c9cbc9')
        else:                                            # 1차: 얕은 모임지붕(갈색 기와)
            a, b, u, n, L = list(blk.edges())[0]; W_ = float(np.hypot(*(P[2] - P[1]))); ov = .85; E = [p + (u * (-1 if i in (0, 3) else 1) + n * (1 if i < 2 else -1)) * ov for i, p in enumerate(P)]; h = 2.1; y = H + .35; long = L >= W_; d = min(L, W_) / 2 + ov
            r0, r1 = (blk.m - u * max(0, L / 2 + ov - d), blk.m + u * max(0, L / 2 + ov - d)) if long else (blk.m + n * max(0, W_ / 2 + ov - d), blk.m - n * max(0, W_ / 2 + ov - d))
            def slope(p, q, s, t=None):
                pts = [p, q, s] if t is None else [p, q, s, t]; e = norm(q - p); uv = [((x - p) @ e / 3.2, (np.hypot(*((x - p) - e * ((x - p) @ e)))) / 3.2) for x in pts]; A = [V(x, y if i < 2 else y + h) for i, x in enumerate(pts)]
                quad('rtile', *A, uv) if t is not None else tri('rtile', *A, uv)
            if long: slope(E[0], E[1], r1, r0); slope(E[1], E[2], r1); slope(E[2], E[3], r0, r1); slope(E[3], E[0], r0)
            else: slope(E[0], E[1], r0); slope(E[1], E[2], r1, r0); slope(E[2], E[3], r1); slope(E[3], E[0], r0, r1)
            for i in range(4): wallq('paint', E[i], E[(i + 1) % 4], y - .5, y, col='#8a7a6c')
            quad('paint', *[V(p, y - .5) for p in E[::-1]], None, '#c9c2b4')
            for s in (-.24, .24):
                p = blk.m + (u if long else n) * max(L, W_) * s; g = [p + u * i * .55 + n * j * .55 for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; [wallq('paint', g[i], g[(i + 1) % 4], y + .6, y + h + .9, col='#dedad0') for i in range(4)]; quad('paint', *[V(q, y + h + .9) for q in g], None, '#8f8a80')
    # ── 현관 ── 뒤쪽 가운데: 화강석 틀, 초록 띠 차양, PRUGIO 글자
    for L, (p, q, t, f0), u, n in sorted(backs, key=lambda v: -v[0])[:3 if D_.get('ew') or k == 109 else 2]:
        m = (p + q) / 2; a, b = m - u * 1.9, m + u * 1.9; g = 'gdark'
        for s in (-1, 1): boxw(g, m + u * (s * 1.9 - .3), m + u * (s * 1.9 + .3), n, 0, 2.2, -BASE, 3.1)
        boxw(g, m - u * 2.35, m + u * 2.35, n, 0, 2.5, 3.1, 4.0, None, True, True); boxw('paint', m - u * 2.4, m + u * 2.4, n, 2.48, 2.56, 3.02, 3.2, '#6fa23c'); wallq('door', m - u * 1.6 + n * .06, m + u * 1.6 + n * .06, .05, 2.9); wallq('sign', m - u * 1.5 + n * 2.53, m + u * 1.5 + n * 2.53, 3.3, 3.85, 0, 1, 170 / 256, 254 / 256)
        boxw('sideb', m - u * 1.6, m + u * 1.6, n, 0, 2.4, -BASE, .05, None, True); [boxw('sideb', m - u * 1.6, m + u * 1.6, n, 2.4, 2.4 + .35 * j, -BASE, .05 - .17 * j, None, True) for j in (1, 2)]
    # ── 옆벽 동 번호 ──
    sides.sort(key=lambda v: -v[0]); used = []
    for _, a, b, u, n, L, blk in sides:
        if len(used) > 3: break
        used.append(1); m = (a + b) / 2; w = min(4.4, L * .36); h = w * 168 / 512
        if two: y, c_ = nb * FH - h - .5, m
        elif blk.n > 5: y, c_ = nb * FH + 1.5, m - u * L * .16
        else: y, c_ = blk.H - 5.2 - h, m - u * L * .12
        wallq('sign', c_ - u * w / 2 + n * .13, c_ + u * w / 2 + n * .13, y, y + h, 0, 1, 0, 168 / 256)
        if not two and blk.n > 5 and L > 7:              # 1차 옆벽 아래: 가운데 짙은 돌 띠 안에 물결 벽돌 기둥, 양옆 벽돌, 테두리 적갈색 화강석
            H3 = nb * FH - .16; [boxw('terra', m + u * s0, m + u * s1, n, 0, .1, 0, H3, None, False) for s0, s1 in ((-L / 2, -L / 2 + .9), (L / 2 - .9, L / 2))]; boxw('gdark', m - u * L * .2, m + u * L * .2, n, 0, .07, 0, H3, None, False); wallq('sidep', m - u * L * .11 + n * .09, m + u * L * .11 + n * .09, .4, H3 - .9, 0, .2, 0, .6)
            P2 = [(m + u * (L * .05 * sin(t * 4.4 + .6)) + n * .12, .4 + t * (H3 - 1.3)) for t in np.linspace(0, 1, 11)]
            for (p0, ya), (p1, yb) in zip(P2, P2[1:]): quad('paint', V(p0 - u * L * .032, ya), V(p0 + u * L * .032, ya), V(p1 + u * L * .032, yb), V(p1 - u * L * .032, yb), None, '#a5806a')
        logos.append([float(v) for v in (m[0], m[1], n[0], n[1], min(4.6, L * .44), blk.H, blk.n)])
    # ── 101~103동: 강 쪽 모서리의 둥근 푸른 유리 ──
    if kind == 'c':
        for blk in B[:4]:
            P = blk.P; i = max(range(4), key=lambda i: P[i][0] + P[i][1]); p = P[i]; r = 2.1; c0 = p + norm(blk.m - p) * 1.5
            if any(q is not blk and q.poly.contains(Point(p + norm(p - blk.m) * .8)) for q in B): continue
            an = np.linspace(radians(-35), radians(125), 9); pts = [c0 + np.array((cos(t), sin(t))) * r for t in an][::-1]
            for j in range(8): wallq('cglass', pts[j], pts[j + 1], nb * FH, blk.H + .2, j / 8, (j + 1) / 8, -blk.n / 4, -nb / 4); wallq('sideb', pts[j], pts[j + 1], -BASE, nb * FH, j / 8, (j + 1) / 8, 0, 1)
            for f_ in range(nb, blk.n + 1, 1):
                for j in range(8): a, b = pts[j], pts[j + 1]; n = norm((a + b) / 2 - c0); wallq('paint', a + n * .05, b + n * .05, f_ * FH - .1, f_ * FH + .1, col='#d9dde0')
            [tri('paint', V(pts[j], blk.H + .2), V(pts[j + 1], blk.H + .2), V(c0, blk.H + 1.2), ((0, 0),) * 3, '#9a8f83') for j in range(8)]
    if 'kidp' in D_:                                     # 118동 옆 어린이집(2층)
        blk = Blk(D_['kidp'], 2, c)
        for a, b, u, n, L in blk.edges(): cnt = max(1, round(L / 4)); [wallq('livb', a + u * L * i / cnt, a + u * L * (i + 1) / cnt, 0, 5.8, (i % 2) / 2, (i % 2) / 2 + .5, -.5, 0) for i in range(cnt)]; wallq('sideb', a, b, -BASE, 0, 0, L / 8, 0, .5); boxw('paint', a, b, n, -.3, .12, 5.7, 6.5, '#d9d4c8')
        quad('roof', *[V(p, 5.8) for p in blk.P], [(p[0] / 6, p[1] / 6) for p in blk.P])
    for m_ in [m_ for m_ in TX if m_ not in G]: del TX[m_]
    save(os.path.join(out, f'd{k}.glb'), f'SeoulForestPrugio{k}'); G.clear(); return logos
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); ks = [int(v) for v in sys.argv[2:]] or list(DONG); fp = os.path.join(HERE, 'logos.json'); J = json.load(open(fp)) if os.path.exists(fp) else {}
    for k in ks: J[str(k)] = build(k, out)
    json.dump({k: [[round(a, 3) for a in r] for r in v] for k, v in sorted(J.items())}, open(fp, 'w'))
