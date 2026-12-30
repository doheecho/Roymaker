# 센트라스 동쪽 땅 높이 자료(centras_east_ground_data.js)와 도로·장소·행인 길을 게임에 넣는다. 다시 돌리면 예전 줄([센트라스 동쪽])을 지우고 새로 넣는다. 땅 자료 만드는 부분은 텐즈힐 1단지 apply_map.py를 같이 쓴다
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
_c = cut('apply_map.py', 'def cm(A)', "if __name__ == '__main__':"); exec(re.sub(r'\bFL\b', 'FA', _c))
CIV = {'삼성교회': D(654, 794), '도선고등학교': D(945, 250), '꽃재교회': D(1240, 248)}      # civic.py와 같은 자리
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FA - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 센트라스 동쪽 땅 높이 (tools/make_centras_east/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 남쪽 길 둘레(raw 2) O=길 높이, W=비중. edge/rings: 남쪽 길로 나뉜 두 블록의 둘레\nexport const CENTRAS_EAST_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'centras_east_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [센트라스 동쪽]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    exec('if 1:\n' + cut('apply_map.py', '    def edit(', '    key = lambda'))
    drop = ['a: [221.1, -1897.9], b: [457.6, -1884.2]', 'a: [457.6, -1884.2], b: [547.4, -1869.4]', 'a: [547.4, -1869.4], b: [599.7, -1872]', 'a: [599.7, -1872], b: [683.2, -1902.1]', 'a: [683.2, -1902.1], b: [743.5, -1905.8]', 'a: [743.5, -1905.8], b: [806.1, -1897.3]']; rd = []; sig = {XE, XM}
    for r in ROADS:
        for a, b_, k in r.segs:
            f = ''.join('' if tuple(map(float, p)) in sig else f', crosswalk{e}: false, signal{e}: false' for e, p in zip('AB', (a, b_))); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, curve: {pr(k)}, sidewalk: {r.sw:g}, lanes: {r.lanes}{f} }}, {tag} {r.name}')
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(k in l for k in drop) else l, rd)
    pl = lambda i, name, g, x, z, y, ty='아파트', ex='': f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - ground_at(round(x, 1), round(z, 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    ID0 = 3100; add = [pl(ID0 + i, f'센트라스 {k}동', 'place_센트라스' + k, *PL[k], BASE0[k] + .02) for i, k in enumerate(sorted(PL))]; nx = ID0 + len(PL)
    add += [pl(nx, '센트라스 동쪽 상가', 'place_센트라스동쪽상가', OX, OZ, 0, '기타', 'noLabel: true, '), pl(nx + 1, '센트라스 동쪽 단지', 'place_센트라스동쪽단지', OX, OZ, 0, ex='noLabel: true, '), pl(nx + 2, '센트라스 동쪽 상가 간판', 'place_센트라스동쪽간판', OX, OZ, 0, '기타', 'noLabel: true, ')]
    add += [pl(nx + 3 + i, k, 'place_' + k, *c, 0, '학교' if '학교' in k else '교회') for i, (k, c) in enumerate(CIV.items())]
    add += [pl(i, n, 'place_' + k, *PS[k], BASES[k], t) for i, n, k, t in ((514, '센트라스 129·130동', '센트라스129', '아파트'), (1261, '센트라스153', '센트라스153타워', '아파트'), (1262, '베스티안서울병원', '베스티안병원', '병원'))]
    ids = {re.search(r'id: (\d+)', l)[1] for l in add} - {'514', '1261', '1262'}
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and q[1] in ids and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', lambda l: None if tag in l or re.match(r'\s*\{ id: (514|1261|1262),', l) else l, add)
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "센트라스 동쪽", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + f'] }}, {tag}' for g in geoms(SITE)])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    # 행인 길(glb_walks.js): 단지 산책로·상가 앞·학교 앞마당·남쪽 상가 보도. 모델 원점이 땅 GLB와 같다(높이 = 걷는 바닥)
    WK_ = [(L, w) for (L, f), w in PATHS] + [(L_((594, 40), (594, 210), (594, 400), (594, 585), (594, 760)), 5), (L_((573, 60), (573, 400), (573, 760)), 4), (L_((594, 218.7), (642, 218.7), (690, 212)), 5), (L_((594, 399.4), (640, 399.4)), 4), (L_((800, 366), (960, 366), (1100, 366), (1112, 300), (1112, 180)), 6), (L_((905, 440), (1090, 440), (1090, 500), (905, 500)), 8), (L_((1150, 150), (1280, 172)), 6), (L_((1487, 180), (1487, 216), (1478, 244)), 6), (EL(1667, 476, 62, n=28).exterior, 4), (L_((590, 880), (780, 884), (884, 890), (1120, 902), (1250, 906), (1380, 948)), 3), (L_((1118, 910), (1106, 1012)), 4), (L_((1408, 950), (1450, 1000), (1440, 1060), (1430, 1110)), 6), (L_((1486, 940), (1560, 905), (1680, 870), (1800, 862), (1950, 862)), 3)]
    G_W = []
    for i, (L, w) in enumerate(WK_):
        n = max(2, ceil(L.length / 4) + 1); p = [L.interpolate(t, normalized=True) for t in np.linspace(0, 1, n)]; h = gha([q.x for q in p], [q.y for q in p]); G_W.append(f'    {{ name: "센트라스 동쪽 보행길 {i + 1}", kind: "plaza", w: {round(w / S * .6, 1):g}, pts: [' + ','.join(f'[{X(q.x):.2f},{Y(v) + .02:.2f},{Z(q.y):.2f}]' for q, v in zip(p, h)) + '] },')
    t = open(ROOT + 'glb_walks.js', encoding='utf8').read(); t = re.sub(r'  "place_센트라스동쪽단지\.glb": \[\n.*?\n  \],\n', '', t, flags=re.S); k = t.index('\n};') + 1; t = t[:k] + '  "place_센트라스동쪽단지.glb": [\n' + '\n'.join(G_W) + '\n  ],\n' + t[k:]; open(ROOT + 'glb_walks.js', 'w', encoding='utf8').write(t); print('행인 길', len(G_W))
    for i in (415, 416, 440, 447, 1293, 1294, 1599, 1681): q = re.search(r'\{ id: %d,.*?x: ([-\d.]+), z: ([-\d.]+)' % i, s); p = (float(q[1]), float(q[2])); print('정류장', i, IV(p).round(), '블록 안' if SITE.contains(Point(p)) else '', round(min(foot(k).distance(Point(p)) for k in PS), 1))
