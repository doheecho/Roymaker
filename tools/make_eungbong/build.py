# 응봉동 대림1차·광희중·응봉초 일대 모델 — python3 build.py 출력폴더 → land·dN(동별)·aion·jumin·nosun·paris·gwanghui·eungbong·south·east·signs .glb
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); rd_ = lambda p: open(os.path.join(HERE0, p), encoding='utf8').read(); sys.path.append(os.path.join(HERE0, '../make_xi'))
_hd, _pr = rd_('../make_haengdang/build.py'), rd_('../make_prugio/build.py')
_hd = _hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")].replace("exec(_g); exec(", "_g = _g.replace(\"'conc' if ea[i] - ha[i] > 1.2\", \"wmat(p) if ea[i] - ha[i] > 1.2\").replace(\"else 'conc', lo[0]\", \"else wmat(p), lo[0]\"); exec(_g); exec(", 1); exec(_hd); import ground as GR, layout as LY
_pt, _u, _cut = GR._pt, GR._u, LY._cut; FS = lambda u, v: (u, v); _w62 = R_62.line.buffer(13)
def wmat(p): q = Point(p); return 'cwl' if RA.buffer(1).contains(q) and (_w62.contains(q) or R_W.line.buffer(12).contains(q)) else 'swst' if EBS.buffer(1).contains(q) or GHS.buffer(1).contains(q) else 'expc'
MISS = set(); _qd = quad
def quad(m, *a, **k): m in TX or m == 'paint' or MISS.add(m); return _qd(m, *a, **k)
_q = random.Random(7); G0 = lambda x, y: Y(hp(gha, x, y)); NOT = unary_union([h['p'].buffer(1) for h in HS] + [FOOT.buffer(1.6)] + [r_[1] for r_ in REG if r_[0] in ('stair', 'deck', 'drive', 'plaza', 'lot', 'court', 'play', 'sand')])
exec(_pr[_pr.index('def scatter('):_pr.index('# ══ 단지와 땅')]); exec(_pr[_pr.index('def curb('):_pr.index('_sg = ')])
def fw(p, q, to):                                       # raw 두 점 벽, 앞면이 to(raw)를 본다
    w = Wall(p, q); c = w.P(w.L / 2, 0, 0); return w if (np.array((X(to[0]) - c[0], Z(to[1]) - c[2])) @ w.n) > 0 else Wall(q, p)
def lines(P, w, y, col='#f1f3f1', close=False):         # 바닥 선(raw 점들, 폭 m)
    P = list(P) + ([P[0]] if close else [])
    for a, b_ in zip(P, P[1:]): f = Fr((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2, -atan2(b_[1] - a[1], b_[0] - a[0])); l = dist(a, b_) / S / 2 + w / 2; quad('paint', f(-l, w / 2, y), f(l, w / 2, y), f(l, -w / 2, y), f(-l, -w / 2, y), None, col)
def bands(w, m, y, hs, h, s0=.5, s1=None, o=.05): [band(w, m, s0, (s1 or w.L - .5), y + a, y + a + h, o) for a in hs]
def vault(m, P, y, h, over=.3, n=10, wm='white'):       # 둥근 지붕: P 네 점(raw), 0-1이 긴 처마
    P = [np.array(p, float) for p in P]; a, b_, c, d = P; u = (b_ - a) / np.hypot(*(b_ - a)) * over * S; t = TX[m][1]; W2 = dist(a, d) / S; L = dist(a, b_) / S + 2 * over; f = lambda p, q, k: (p + (q - p) * k, y + h * (1 - (2 * k - 1) ** 2) ** .75)
    for i in range(n):
        k0, k1 = i / n, (i + 1) / n; (p0, h0), (p1, h1_) = f(a - u, d - u, k0), f(a - u, d - u, k1); (q0, _), (q1, _) = f(b_ + u, c + u, k0), f(b_ + u, c + u, k1); l = hypot(W2 / n, h1_ - h0) / t[1]; A_ = [V3(p0, h0), V3(q0, h0), V3(q1, h1_), V3(p1, h1_)]; uv = ((0, i * l), (L / t[0], i * l), (L / t[0], (i + 1) * l), (0, (i + 1) * l)); _up(m, A_, uv)
        for p, q, s in ((a, d, 1), (b_, c, -1)): (g0, e0), (g1, e1) = f(p, q, k0), f(p, q, k1); T = [V3(g0, y), V3(g1, y), V3(g1, e1), V3(g0, e0)]; quad(wm, *T, None); quad(wm, *T[::-1], None)
def _up(m, A_, uv=None, col=None):                       # 위를 보게 그린다
    n = np.cross(np.subtract(A_[1], A_[0]), np.subtract(A_[2], A_[0])); quad(m, *A_, uv, col) if n[1] > 0 else quad(m, *A_[::-1], uv[::-1] if uv else None, col)
def box_(f, a0, a1, b0, b1, y0, y1, m='paint', col=None, fc='nsewt'): box3(m, f, a0, a1, b0, b1, y0, y1, col, fc)
# ══ 땅·담·나무 ══
PART[0] = '땅'; ground(); exec(rd_('yard.py')); out('land', 'EungbongLand')
exec(rd_('daelim.py')); exec(rd_('shops.py')); exec(rd_('schools.py')); exec(rd_('houses.py'))
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
print('무늬 없는 재질', sorted(MISS)); out('signs', 'EungbongSigns'); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
