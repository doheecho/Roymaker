# 텐즈힐 2단지 땅 높이 자료(tenshill2_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄([텐즈힐2])을 지우고 새로 넣는다. 땅 자료 만드는 부분은 1단지 apply_map.py를 같이 쓴다
import gzip, base64
from ground import *
from gate import GATE
from scipy.ndimage import minimum_filter
g0 = gha
def gha(x, z):                                          # 상가 1층(가게 자리)은 걷지 못하는 곳: 지붕(마당) 높이로 둔다
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = np.array(g0(x, z), float)
    for k, g in SHOPIN.items(): m = shapely.intersects_xy(g, x, z); o[m] = FL[k] + 5 * S if k in ('E1', 'E2') else YS if k == 'E' else YN
    return o
_c = cut('apply_map.py', 'def cm(A)', "if __name__ == '__main__':"); exec(re.sub(r'\bFL\b', 'FA', _c))
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FA - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 텐즈힐 2단지 땅 높이 (tools/make_tenshill2/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 단지 길 둘레(raw 2) O=길 높이, W=비중. edge/rings: 정문길로 나뉜 두 블록의 둘레\nexport const TENSHILL2_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'tenshill2_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [텐즈힐2]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    exec('if 1:\n' + cut('apply_map.py', '    def edit(', '    for (a, b_), j, ex in SPLIT'))
    for (a, b_), j, e1, e2 in SPLIT: rd += [f'  {{ a: {pr(a)}, b: {pr(J[j])}, {e1} }}, {tag} 큰길을 단지 길 앞에서 나눔', f'  {{ a: {pr(J[j])}, b: {pr(b_)}, {e2 or e1} }}, {tag} 큰길을 단지 길 앞에서 나눔']
    exec('if 1:\n' + cut('apply_map.py', '    for r in ROADS:', '    LB = '))
    pl = lambda i, name, g, x, z, y, sc=S, ty='아파트', ex='', rot=0: f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - ground_at(round(x, 1), round(z, 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {rot:g}, scaleRatio: {round(sc, 4):g}, terrain: "baked" }}, {tag}'
    add = [pl(1050 + i, f'텐즈힐 {k}동', f'place_텐즈힐{k}', *PL[k], BASE0[k] + .02, S * SC[k], rot=ROT[k]) for i, k in enumerate(sorted(BB))]; A = json.load(open(os.path.join(HERE, 'bldg_at.json')))
    for i, (k, n, ty, ex) in enumerate((('이암요양원', '이암요양원', '기타', ''), ('왕십리중앙교회', '왕십리중앙교회', '교회', ''), ('주민센터', '왕십리도선동주민센터', '기타', ''), ('후문', '텐즈힐 2단지 후문', '기타', 'noLabel: true, '))): x, z, h = A[k]; add.append(pl(1064 + i, n, 'place_' + {'주민센터': '텐즈힐2주민센터', '후문': '텐즈힐2후문'}.get(k, k), x, z, h, ty=ty, ex=ex))
    x, z, r_, s_, h = GATE; add += [pl(1068, '텐즈힐 2단지 정문', 'place_텐즈힐2정문', x, z, h, S * s_, '기타', 'noLabel: true, ', r_), pl(1069, '텐즈힐 2단지', 'place_텐즈힐2단지', OX, OZ, 0, ex='noLabel: true, '), pl(1070, '텐즈힐몰 간판', 'place_텐즈힐2간판', OX, OZ, 0, ty='기타', ex='noLabel: true, ')]
    exec('if 1:\n' + cut('apply_map.py', '    ids = {re').replace('텐즈힐 1단지', '텐즈힐 2단지'))
