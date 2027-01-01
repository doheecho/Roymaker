# ━━ 마무리: 간판 한 장 · 자리표 · 걷는 길 ━━
SLOT = {}; cx, cz = CP['signs'][0] / S, CP['signs'][1] / S; PG = signs.PG
for k, L in SQ.items():
    n, x, y, w, h = CELL[k]; u0, v0, u1, v1 = x / PG, y / PG, (x + w) / PG, (y + h) / PG; L = [(a - cx, b, c - cz, *q) for a, b, c, *q in L]
    for a, b, c, bw, bh, nx, nz in L: tx, tz = nz * bw / 2, -nx * bw / 2; quad(f'shopsign{n}', (a - tx, b, c - tz), (a + tx, b, c + tz), (a + tx, b + bh, c + tz), (a - tx, b + bh, c - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    q = L[0]; SLOT[k] = dict(name=' '.join(btex.SG[k][0].split()), shop=btex.SG[k][5], cell=list(CELL[k]), w=btex.SG[k][3], h=btex.SG[k][4], at=[[round(float(v), 2) for v in (a, b + bh / 2, c, nx, nz)] for a, b, c, bw, bh, nx, nz in L])
save(f'{OUT_}/signs.glb', 'SewoonSigns', G, {f'shopsign{i}': (p, 2) for i, p in enumerate(PAGES)}); CEN['signs'] = CP['signs']
json.dump(CEN, open(f'{OUT_}/centers.json', 'w'))
if ONLY is None: json.dump(CEN, open(f'{HERE}/centers.json', 'w')); json.dump(SLOT, open(f'{HERE}/shop_slots.json', 'w'), ensure_ascii=False)
print('간판', len(SLOT), '안 쓴 간판', sorted(set(btex.SG) - set(SQ)))
W = {k: [dict(name=n, kind=kd, w=w, pts=[[round(float(v), 2) for v in (P(u, z)[0] / S - CP[k][0] / S, DK(z) if y is None else y, P(u, z)[1] / S - CP[k][1] / S)] for u, z, y in p]) for n, kd, w, p in L] for k, L in WALK.items()}
if ONLY is None: json.dump(W, open(f'{HERE}/walks.json', 'w'), ensure_ascii=False)
