# 센트라스 땅 높이 자료(centras_ground_data.js)와 도로·장소·행인 길을 게임에 넣는다. 다시 돌리면 예전 줄([센트라스])을 지우고 새로 넣는다. 땅 자료 만드는 부분은 텐즈힐 1단지 apply_map.py를 같이 쓴다
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
_c = cut('apply_map.py', 'def cm(A)', "if __name__ == '__main__':"); exec(re.sub(r'\bFL\b', 'FA', _c))
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FA - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 센트라스 서쪽 땅 높이 (tools/make_centras/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 난계로·연결도로 둘레(raw 2) O=길 높이, W=비중. edge/rings: 연결도로로 나뉜 두 블록의 둘레\nexport const CENTRAS_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'centras_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [센트라스]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    exec('if 1:\n' + cut('apply_map.py', '    def edit(', '    key = lambda'))
    drop = ['a: [-82.7, -1846.1], b: [-86.4, -1955.5]', 'a: [-92.4, -2134.2], b: [-98.4, -2318]', 'a: [-86.4, -1955.5], b: [32.1, -1950.8]', 'a: [-86.4, -1955.5], b: [-92.4, -2134.2]', 'a: [32.1, -1950.8], b: [221.1, -1897.9]']; rd = []; sig = {JN, JS, J['NX'], XE}
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''.join('' if tuple(map(float, p)) in sig else f', signal{e}: false' if tuple(map(float, p)) == X2 else f', crosswalk{e}: false, signal{e}: false' for e, p in zip('AB', (a, b_)))
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, curve: {pr(k)}, sidewalk: {r.sw:g}, lanes: {6 if r.w == 25 else 2}{f} }}, {tag} {r.name}')
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(k in l for k in drop) else l.replace('b: [-92.4, -2134.2], width: 13', f'b: {pr(N15)}, width: 13'), rd)
    pl = lambda i, name, g, x, z, y, sc=S, ty='아파트', ex='', rot=0: f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - ground_at(round(x, 1), round(z, 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {rot:g}, scaleRatio: {round(sc, 4):g}, terrain: "baked" }}, {tag}'
    ID0 = 3000; add = [pl(ID0 + i, f'센트라스 {k}동', 'place_센트라스' + k, *PL[k], BASE0[k] + .02) for i, k in enumerate(sorted(BB))]; c = D(*CH['c'])
    add += [pl(ID0 + 13, '센트라스 상가', 'place_센트라스상가', OX, OZ, 0, ty='기타', ex='noLabel: true, '), pl(ID0 + 14, '센트라스 서쪽 단지', 'place_센트라스단지', OX, OZ, 0, ex='noLabel: true, '), pl(ID0 + 15, '센트라스 상가 간판', 'place_센트라스간판', OX, OZ, 0, ty='기타', ex='noLabel: true, '), pl(517, '왕십리교회', 'place_왕십리교회', *c, HCHR, S * CH['s'], '교회', rot=CH['r'])]
    ids = {re.search(r'id: (\d+)', l)[1] for l in add} - {'517'}
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and q[1] in ids and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    MV = {'449': D(94, 958), '1323': D(236, 1222)}         # 난계로 버스정류장: 옮긴 길의 보도로
    def pf(l):
        if tag in l: return None
        q = re.match(r'\s*\{ id: (\d+),', l)
        if q and q[1] in ('515', '516', '517'): return None
        if q and q[1] in MV: x, z = MV[q[1]]; l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {r1(x)}, z: {r1(z)}', l, count=1)
        return l
    edit('PLACES', pf, add)
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "센트라스 서쪽", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + f'] }}, {tag}' for g in geoms(SITE)])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    # 행인 길(glb_walks.js): 단지 산책로·은하수가로공원 보도·상가 앞. 모델 원점이 땅 GLB와 같다(높이 = 걷는 바닥)
    WK_ = [(L, w) for (L, f), w in PATHS] + [(L_((1303, 690), (1303, 1000), (1303, 1280), (1303, 1580), (1303, 1870)), 6), (L_((1355, 660), (1303, 690)), 6), (L_((1262, 1005), (1303, 1005)), 6), (L_((1262, 1279), (1303, 1280)), 6), (L_((1236, 1005), (1262, 1005)), 5), (L_((1236, 1279), (1262, 1279)), 5), (L_((252, 560), (250, 800), (256, 1010), (268, 1080), (276, 1130), (276, 1440)), 5), (L_((913, 1895), (913, 1975), (913, 2088)), 8), (L_((330, 2052), (480, 2072), (640, 2097), (900, 2099), (1170, 2099)), 3), (L_((230, 1760), (440, 1760), (600, 1790), (690, 1835), (800, 1868), (905, 1890), (1040, 1928), (1180, 1965)), 4), (L_((640, 1745), (860, 1745), (860, 1600)), 5), (L_((260, 1500), (300, 1620), (400, 1700), (560, 1720)), 5)]
    G_W = []
    for i, (L, w) in enumerate(WK_):
        n = max(2, ceil(L.length / 4) + 1); p = [L.interpolate(t, normalized=True) for t in np.linspace(0, 1, n)]; h = gha([q.x for q in p], [q.y for q in p]); G_W.append(f'    {{ name: "센트라스 보행길 {i + 1}", kind: "plaza", w: {round(w / S * .6, 1):g}, pts: [' + ','.join(f'[{X(q.x):.2f},{Y(v) + .02:.2f},{Z(q.y):.2f}]' for q, v in zip(p, h)) + '] },')
    t = open(ROOT + 'glb_walks.js', encoding='utf8').read(); t = re.sub(r'  "place_센트라스단지\.glb": \[\n.*?\n  \],\n', '', t, flags=re.S); k = t.index('\n};') + 1; t = t[:k] + '  "place_센트라스단지.glb": [\n' + '\n'.join(G_W) + '\n  ],\n' + t[k:]; open(ROOT + 'glb_walks.js', 'w', encoding='utf8').write(t); print('행인 길', len(G_W))
