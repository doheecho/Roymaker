# 행당1동 블록 모델 — python3 build.py 출력폴더 → danji·kt·lib·hall·narae·kami·shops·signs .glb
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import kit, btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = os.path.abspath(sys.argv[1]); os.makedirs(OUTD, exist_ok=True)
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ts = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read(); _sb = open(os.path.join(HERE, '../make_sambu/shops.py'), encoding='utf8').read()
_sign0 = sign; SQ = []; PART = ['']
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1]), PART[0]])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('base',); f = f or base_h").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "'conc' if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else 'conc'").replace('cells(g, 5)', 'cells(g, 9)')
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_ts[_ts.index('class Wall:'):_ts.index('def recess(')]); exec(_sb[_sb.index('def walls('):_sb.index('# B0')])
def lab(w, k, c, y0, h, o=.06): v = btex.b.SIGNS[k]; b = h * v[0] / v[1]; p, q = w.P(c - b / 2, o, 0), w.P(c + b / 2, o, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), y0, y0 + h, 0)
def tx_(w, k, c, y0, h, o=.12): v = btex.b.SIGNS[k]; b = h * v[0] / v[1]; w.sg(k, c - b / 2, c + b / 2, o, y0, y0 + h, False)
# ── 덩어리 그리기 ──
def ring(g):                                            # 다각형 → 바깥을 보는 벽들(점 순서는 바깥에서 보아 왼→오른)
    P = list(g.exterior.coords)[:-1] if hasattr(g, 'exterior') else [tuple(p) for p in g]; g = Polygon(P); w = Wall(P[0], P[1]); m = ((P[0][0] + P[1][0]) / 2 + w.n[0] * .05, (P[0][1] + P[1][1]) / 2 + w.n[1] * .05)
    if g.contains(Point(m)): P = P[::-1]
    return [Wall(a, b_) for a, b_ in zip(P, P[1:] + P[:1]) if dist(a, b_) > .05], P
def flat_(m, g, y, col=None, hf=None):                  # 평평한(또는 hf 높이) 면
    t = TX[m][1] if m in TX else (1, 1)
    for q in geoms(g, .01):
        V, T_ = earcut(q)
        for a, b_, c in T_:
            if (V[b_][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b_][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b_, c = c, b_
            Q = [(X(V[i][0]), y if hf is None else hf(*V[i]), Z(V[i][1])) for i in (a, b_, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q], col)
def mass(g, m, y0, y1, roof='groofc', par=.9, cap='#c9c6bf', th=.28):      # 벽 + 지붕 + 난간벽
    W_, P = ring(g); g = Polygon(P)
    for w in W_:
        w.face(m, 0, w.L, 0, y0, y1 + par)
        if par: w.back(m, th * .5, w.L - th * .5, -th, y1, y1 + par); w.top('paint', 0, w.L, -th, .03, y1 + par, cap)
    flat_(roof, g, y1); return W_
def band(w, m, s0, s1, y0, y1, o=.05, rep=None):        # 가로 띠창: 세로는 무늬 한 장, 가로는 실제 길이로 되풀이
    t = TX[m][1][0]; n = rep or (s1 - s0) / t; quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), ((0, 1), (n, 1), (n, 0), (0, 0)))
def hipr(m, g, y, h, over=.5, col=None):                # 우진각 비슷한 지붕: 가운데 쪽으로 모인다
    q = Polygon(ring(g)[1]).buffer(over * S, join_style=2); P = ring(q)[1]; r = q.minimum_rotated_rectangle; C = list(r.exterior.coords); a, b_ = sorted(((np.array(C[1]) - C[0]), (np.array(C[2]) - C[1])), key=lambda v: -np.hypot(*v)); c = np.array((r.centroid.x, r.centroid.y)); L, W2 = np.hypot(*a), np.hypot(*b_); u = a / L; k = max(0, (L - W2) / 2); R_ = lambda p: c + u * float(np.clip((np.array(p) - c) @ u, -k, k)); t = TX[m][1]
    for a_, e in zip(P, P[1:] + P[:1]):
        ra, re_ = R_(a_), R_(e); A, B, D_, E_ = V3(a_, y), V3(e, y), V3(re_, y + h), V3(ra, y + h); d = np.subtract(B, A); l = np.linalg.norm(d); d = d / l; uv = lambda p, v: (float(np.dot(np.subtract(p, A), d)) / t[0], v)
        s_ = dist(a_, ra) / S / t[1]; quad(m, A, B, D_, E_, (uv(A, s_), uv(B, s_), uv(D_, 0), uv(E_, 0)), col) if dist(ra, re_) > .05 else tri(m, A, B, D_, (uv(A, s_), uv(B, s_), uv(D_, 0)), col)
    flat_('paint', q, y - .02, '#8d8478')
    for a_, e in zip(P, P[1:] + P[:1]): w = Wall(a_, e); w.face('paint', 0, w.L, 0, y - .02, y + .1, None, '#6f665c')
def gable(m, P, y, h, wm='conc', over=.4):              # P: 네 점. 0-1, 2-3이 처마, 1-2와 3-0이 박공
    P = [np.array(p, float) for p in P]; a, b_, c, d = P; r0, r1 = (a + d) / 2, (b_ + c) / 2; ax = (r1 - r0) / np.hypot(*(r1 - r0)) * over * S; t = TX[m][1]
    for p, q in ((a, b_), (c, d)):
        rp, rq = (r0, r1) if p is a else (r1, r0); o = p - rp; o = o / np.hypot(*o) * over * S; e = ax if p is a else -ax; sl = h / (dist(p, rp) / S); dy = over * sl; A, B, C_, D_ = V3(p + o - e, y - dy), V3(q + o + e, y - dy), V3(rq + e, y + h), V3(rp - e, y + h); l = dist(A, B) / t[0]; v = dist(B, C_) / t[1]; quad(m, A, B, C_, D_, ((0, v), (l, v), (l, 0), (0, 0))); quad('paint', D_, C_, B, A, None, '#77726a')
    for p, q, r in ((b_, c, r1), (d, a, r0)): t2 = TX[wm][1]; k = dist(p, q) / S / t2[0]; tri(wm, V3(p, y), V3(q, y), V3(r, y + h), ((0, 0), (k, 0), (k / 2, -h / t2[1])))
CY = [None]; _YG0 = kit.YG; kit.YG = lambda x, y: CY[0] if CY[0] is not None else _YG0(x, y)
def rcar(px, py, ang, y): CY[0] = y; car(*E(px, py), ang); CY[0] = None
def acs(poly_or_pts, y, step=(1.5, 1.2), col='#e6e7e6', h=.9):      # 실외기 줄
    for (px, py) in poly_or_pts: f = Fr(*E(px, py), radians(4)); box3('paint', f, -.55, .55, -.45, .45, y + .1, y + h, col); box3('paint', f, -.3, .3, -.3, .3, y + h, y + h + .03, '#3a3d40', 't')
def tower_cool(px, py, y, r=1.7, h=2.2): x, z = X(E(px, py)[0]), Z(E(px, py)[1]); cyl('paint', x, z, y, y + h, r, r * .92, 16, '#e9eaea'); cyl('paint', x, z, y + h, y + h + .25, r * .7, r * .7, 12, '#3a3d40')
def pipe(w, s, o, y0, y1, r, col): p = w.P(s, o, 0); cyl('paint', p[0], p[2], y0, y1, r, n=7, col=col)
def stripes(w, y, col='#d5d5da', th=.22, o=.035): w.box('paint', 0, w.L, 0, o, y, y + th, col, 'ft')
def fin_(part): global R0; PART[0] = part
def ap(poly, m, y, off=.05): flat_(m, poly, 0, None, lambda x, z: YG(x, z) + off)
def flag(px, py, y, h=7, col='#f3f4f4'): x, z = X(E(px, py)[0]), Z(E(px, py)[1]); cyl('paint', x, z, y, y + h, .05, n=5, col='#d9dbdc'); quad('paint', (x, y + h - 1.3, z), (x + 1.7, y + h - 1.5, z + .3), (x + 1.7, y + h - .4, z + .3), (x, y + h - .2, z), None, col); quad('paint', (x, y + h - .2, z), (x + 1.7, y + h - .4, z + .3), (x + 1.7, y + h - 1.5, z + .3), (x, y + h - 1.3, z), None, col)
CEN = {}
def out(name, root, c=None):                            # c = 장소 좌표(raw): 건물마다 제자리를 원점으로 옮겨 저장한다(이름표·거리 계산용). 간판 편집기 배경은 옮기지 않은 것을 쓴다
    if c is not None:
        os.makedirs(OUTD + '/ctx', exist_ok=True); save(os.path.join(OUTD, 'ctx', name + '.glb'), root); c = R1(c); dx, dz = X(c[0]), Z(c[1]); CEN[name] = c
        for m in G: G[m][0][:] = [(p[0] - dx, p[1], p[2] - dz) for p in G[m][0]]
    save(os.path.join(OUTD, name + '.glb'), root); G.clear()
exec(open(os.path.join(HERE, 'landmarks.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'stores.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'park.py'), encoding='utf8').read())
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
out('signs', 'HaengdangSigns'); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
