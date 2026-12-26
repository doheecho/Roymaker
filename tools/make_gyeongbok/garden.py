"""경복궁 경내 조경 → palace_garden.js   (python3 garden.py 위성을_raw에_맞춘.png)
위성사진(LAYOUT의 SPLAT 네모, 한 점 .4 raw)에서 나무 숲 화소를 읽어 나무 자리를 뽑는다. 어두운 숲 = 소나무, 밝은 숲 = 활엽수,
나무 없는 잔디 가장자리 = 관목. 게임의 city_fill.js가 숲·가로수와 같은 방식(칸마다 묶어 그림)으로 심는다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np, layout as Y
HERE = os.path.dirname(os.path.abspath(__file__)); BOX = Y.SPLAT; K = .4; rng = np.random.default_rng(11)
def main(src):
    im = cv2.imread(src).astype(int); H, W = im.shape[:2]; b, g, r = im[..., 0], im[..., 1], im[..., 2]
    px = lambda p: [round((p[0] - BOX[0]) / K), round((p[1] - BOX[1]) / K)]
    e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    tree = ((g - b >= 9) & (g - r >= -2) & (g < 108)).astype('u1')            # 나무 수관(지붕은 푸른 기, 흙·잔디는 밝고 붉은 기)
    dens = cv2.blur(tree.astype('f4'), (15, 15)); tree = (dens > .58).astype('u1')
    sp = cv2.imread(os.path.join(HERE, '../../img/ground/gyeongbok.png')); sp = cv2.resize(sp, (W, H), interpolation=cv2.INTER_LINEAR); inside = (sp[..., 1] > 200).astype('u1'); lawn = sp[..., 2] > 128
    inside = cv2.erode(inside, e(round(9 / K)))                                # 성곽에 붙지 않게
    no = np.zeros((H, W), 'u1'); poly = lambda P: cv2.fillPoly(no, [np.array([px(p) for p in P])], 255)
    for P in (Y.POND, Y.HPOND): poly(P)
    no = cv2.dilate(no, e(round(3 / K)))
    for n, x0, x1, z0, z1, h in Y.PADS:                                        # 마당·전각 터(뒤뜰 아미산은 아래에서 따로)
        if '동궁 남쪽' in n: continue
        poly([Y.L2R(x, z) for x, z in ((x0 - 2, z0 - 2), (x1 + 2, z0 - 2), (x1 + 2, z1 + 2), (x0 - 2, z1 + 2))])
    q = [Y.L2R(Y.HB[0] + a, Y.HB[1] + c) for a, c in ((-46, -47), (46, -47), (46, 48), (-46, 48))]; poly(q)
    poly([Y.L2R(*Y.HBW(*q)) for q in ((-90, -12), (-46, -16), (-46, 26), (-90, 18))])                    # 선의문 앞 잔디밭(거리뷰: 나무 없음)
    import sites as ST
    for P in [p or r[0] for p, r in ST.SITES.values()] + list(ST.MUSEUM.values()) + [ST.PARK]: poly([Y.L2R(*p) for p in P])
    for P in ([(105, 1190), (460, 1190), (460, 1340), (105, 1340)], [(765, 1590), (865, 1590), (865, 1650), (765, 1650)], [(118, 510), (250, 510), (250, 690), (118, 690)]):      # 연구소·공사장(반으로 줄인 위성 그림의 점, 한 점 .8 raw)
        poly([(BOX[0] + x * .8, BOX[1] + y * .8) for x, y in P])
    for _, runs in ST.DAM.values():                                            # 담 위에는 심지 않는다
        for pts, _g in runs:
            for a, c in zip(pts, pts[1:]): cv2.line(no, px(Y.L2R(*a)), px(Y.L2R(*c)), 255, round(7 / K))
    gv = np.zeros((H, W), 'u1'); cv2.fillPoly(gv, [np.array([px(Y.L2R(*p)) for p in ST.GROVE])], 1); poly([Y.L2R(*p) for p in ((158, -20), (214, -20), (214, 61), (158, 61))])      # 동궁 남쪽: 솔숲 / 나무 없는 잔디밭
    for x, z, *_ in ST.PINES: cv2.circle(no, px(Y.L2R(x, z)), round(9 / K), 255, -1)
    S = [(p[0], p[1]) for p in getattr(Y, 'STREAM', [])]
    for a, c in zip(S, S[1:]): cv2.line(no, px(a), px(c), 255, round(9 / K))
    import re                                                                  # 이미 선 건물
    for l in open(os.path.join(HERE, '../../map_data.js'), encoding='utf8'):
        m = re.match(r'\s*\{ id: \d+, name: "([^"]*)".*?x: ([-\d.]+), z: ([-\d.]+)', l)
        if m:
            x, z = float(m[2]), float(m[3])
            if BOX[0] < x < BOX[2] and BOX[1] < z < BOX[3] and '행각이음' not in m[1] and '담' not in m[1] and 'noBox' not in l: cv2.circle(no, px((x, z)), round((16 if 'model' in l else 12) / K), 255, -1)
    ok = (inside > 0) & (no == 0); lum = cv2.blur((r + g + b).astype('f4') / 3, (13, 13))
    occ = np.zeros((H, W), 'u1'); T = []; Q = []
    def scatter(mask, gap, fn, lim):
        ys, xs = np.nonzero(mask); i = rng.permutation(len(xs))
        n = 0
        for j in i:
            x, y = xs[j], ys[j]
            if occ[y, x]: continue
            fn(x, y); cv2.circle(occ, (int(x), int(y)), round(gap / K), 1, -1); n += 1
            if n >= lim: break
        return n
    def t_(x, y): L = lum[y, x]; T.append((x, y, 1 if L < 58 + rng.normal(0, 7) or (gv[y, x] and rng.random() < .75) else 0, rng.uniform(.8, 1.35)))
    for x, z, s, k, _p in ST.PINES: q = Y.L2R(x, z); T.append(((q[0] - BOX[0]) / K - .5, (q[1] - BOX[1]) / K - .5, k, s))
    grass = cv2.erode(lawn.astype('u1'), e(round(1.2 / K))) > 0; grass |= gv > 0                 # 줄기는 풀밭에만(흙길·마당 한가운데 서지 않게)
    n1 = scatter(ok & grass & (tree > 0), 9.2, t_, 4000)
    # 관목: 숲 밖 잔디의 가장자리(길가)
    er = cv2.erode(lawn.astype('u1'), e(round(2 / K))); er2 = cv2.erode(lawn.astype('u1'), e(round(5 / K))); edge = (er > 0) & (er2 == 0) & ok
    occ[:] = 0
    for x, y, *_ in T: cv2.circle(occ, (int(x), int(y)), round(3.2 / K), 1, -1)
    n2 = scatter(edge, 6.5, lambda x, y: Q.append((x, y, 2 if rng.random() < .82 else 3, rng.uniform(.7, 1.25))), 1500)
    # 잔디 한가운데 띄엄띄엄 선 나무
    occ[:] = 0
    for x, y, *_ in T: cv2.circle(occ, (int(x), int(y)), round(17 / K), 1, -1)
    n3 = scatter((er2 > 0) & ok, 30, t_, 200)
    out = []
    for x, y, k, s in T + Q: out += [round((BOX[0] + (x + .5) * K) * 10), round((BOX[1] + (y + .5) * K) * 10), k, round(s * 100)]
    open(os.path.join(HERE, '../../palace_garden.js'), 'w', encoding='utf8').write('// 경복궁 경내 나무·관목 자리 — tools/make_gyeongbok/garden.py가 위성사진에서 읽어 만든다(손으로 고치지 않는다)\n// [x×10, z×10, 종류(0 활엽수 · 1 소나무 · 2 관목 · 3 꽃나무), 크기×100] 반복\nexport const PALACE_GARDEN = [' + ','.join(map(str, out)) + '];\n')
    v = im.astype('u1').copy()
    for x, y, k, s in T + Q: cv2.circle(v, (int(x), int(y)), [9, 9, 4, 4][k], [(0, 255, 255), (0, 120, 255), (255, 0, 255), (255, 80, 255)][k], 2)
    cv2.imwrite('/tmp/w/garden.png', cv2.resize(v, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); print('나무', n1, '관목', n2, '잔디 나무', n3, '소나무', sum(t[2] for t in T))
main(sys.argv[1])
