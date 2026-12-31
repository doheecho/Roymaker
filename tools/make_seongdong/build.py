# 성동고등학교 일대 모델 — python3 build.py 출력폴더 → land·school·sindang·north·west·south·east·signs .glb (공통 함수는 make_haengdang·make_prugio·make_byeoksan build.py를 쓴다)
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); rd_ = lambda p: open(os.path.join(HERE0, p), encoding='utf8').read(); sys.path.append(os.path.join(HERE0, '../make_xi'))
_hd, _pr = rd_('../make_haengdang/build.py'), rd_('../make_prugio/build.py')
_hd = _hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")].replace("exec(_g); exec(", "_g = _g.replace(\"'conc' if ea[i] - ha[i] > 1.2\", \"wmat(p) if ea[i] - ha[i] > 1.2\").replace(\"else 'conc', lo[0]\", \"else wmat(p), lo[0]\"); exec(_g); exec(", 1); exec(_hd); import ground as GR, layout as LY
P_FS = GR.P_FS; TI, TM, TF, TN, TS, TB = GR.TI, GR.TM, GR.TF, GR.TN, GR.TS, GR.TB
def wmat(p): return 'obrick' if B_SCH.buffer(1).contains(Point(p)) and P_FS(*p)[1] < 200 else 'bbrick' if B_SCH.buffer(1).contains(Point(p)) else 'expc'
MISS = set(); _qd = quad
def quad(m, *a, **k): m in TX or m == 'paint' or MISS.add(m); return _qd(m, *a, **k)
_q = random.Random(7); VR = lambda x, y, h: (X(D(x, y)[0]), h, Z(D(x, y)[1])); G0 = lambda x, y: Y(hp(gha, x, y)); SR = lambda u, v: D(*FS(u, v)); SG = lambda u, v: Y(float(gha(*SR(u, v))[0]))
NOT = unary_union([h['p'].buffer(1) for h in HS] + [r[1] for r in REG if r[0] in ('stair', 'path', 'drive', 'plaza', 'lot', 'court', 'bld', 'play')])
exec(_pr[_pr.index('def scatter('):_pr.index('# ══ 단지와 땅')]); exec(_pr[_pr.index('def curb('):_pr.index('_sg = ')])
def fw(p, q, to):                                       # raw 두 점 벽, 앞면이 to(raw)를 본다
    w = Wall(p, q); c = w.P(w.L / 2, 0, 0); return w if (np.array((X(to[0]) - c[0], Z(to[1]) - c[2])) @ w.n) > 0 else Wall(q, p)
def sw(a, b_, to): return fw(SR(*a), SR(*b_), SR(*to))
def lines(P, w, y, col='#f1f3f1', close=False):         # 바닥 선(raw 점들, 폭 m)
    P = list(P) + ([P[0]] if close else [])
    for a, b_ in zip(P, P[1:]): f = Fr((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2, -atan2(b_[1] - a[1], b_[0] - a[0])); l = dist(a, b_) / S / 2 + w / 2; quad('paint', f(-l, w / 2, y), f(l, w / 2, y), f(l, -w / 2, y), f(-l, -w / 2, y), None, col)
# ══ 땅·담·나무 ══
PART[0] = '땅'; ground()
exec(rd_('yard.py')); out('land', 'SeongdongLand')
exec(rd_('schools.py'))
exec(rd_('houses.py'))
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
print('무늬 없는 재질', sorted(MISS)); out('signs', 'SeongdongSigns'); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
