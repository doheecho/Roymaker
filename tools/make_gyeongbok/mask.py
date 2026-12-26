"""궁 바닥 무늬 지도 → img/ground/gyeongbok.png   (python3 mask.py 네이버일반지도.jpg)
빨강 = 잔디·숲, 파랑 = 회색 포장(박물관 터), 초록 = 궁 안(이 안만 새 바닥을 깐다). 지도의 녹지 색을 읽고, 글자·아이콘·선은 둘레 색으로 메운다."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np, layout as Y
BOX = Y.SPLAT; K = Y.SPLAT_K
def main(src):
    im = cv2.imread(src); W, H = round((BOX[2] - BOX[0]) / K), round((BOX[3] - BOX[1]) / K)
    a, b, c = Y._V[0]; d, e, f = Y._V[1]; V = np.array([[a, b, c], [d, e, f], [0, 0, 1]]); P = np.array([[K, 0, BOX[0]], [0, K, BOX[1]], [0, 0, 1]])
    small = cv2.warpAffine(cv2.GaussianBlur(im, (3, 3), 0), (np.linalg.inv(V) @ P)[:2], (W, H), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderValue=(245, 248, 249)).astype(int)
    near = lambda rgb, t: np.abs(small - np.array(rgb[::-1])).max(-1) < t
    g = near((186, 228, 164), 14); w = near((249, 248, 245), 9) | near((241, 248, 237), 7) | near((249, 236, 225), 10) | near((255, 255, 255), 6); water = near((163, 209, 243), 16)
    known = g | w | water
    # 모르는 곳(글자·아이콘·선)은 가장 가까운 아는 색으로
    _, lab = cv2.distanceTransformWithLabels((~known).astype('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    val = np.zeros(lab.max() + 1, 'u1'); val[lab[known]] = g[known]; G = val[lab]
    k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    G = cv2.morphologyEx(cv2.morphologyEx(G, cv2.MORPH_CLOSE, k(7)), cv2.MORPH_OPEN, k(5)); G = cv2.GaussianBlur(G * 255, (0, 0), 1.6)
    # 궁 안: 성곽 선
    import re
    F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../map_data.js'); ring = []
    for l in open(F, encoding='utf8'):
        m = 'gyeongbok_wall' in l and re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if m: ring += [(float(m[1]), float(m[2])), (float(m[3]), float(m[4]))]
    I = np.zeros((H, W), 'u1'); cv2.fillPoly(I, [np.round([((x - BOX[0]) / K, (z - BOX[1]) / K) for x, z in ring]).astype(int)], 255)
    I = cv2.dilate(I, k(2 * round(7 / K) + 1)); I = cv2.GaussianBlur(I, (0, 0), 1.2)
    # 경복궁 앞쪽 마당(흥례문·광화문 안)은 모두 흙마당
    import sites as ST
    B = np.zeros((H, W), 'u1'); pl = lambda A, P, v: cv2.fillPoly(A, [np.round([((q[0] - BOX[0]) / K * 16, (q[1] - BOX[1]) / K * 16) for q in (Y.L2R(*p) for p in P)]).astype(int)], v, cv2.LINE_AA, 4)
    for P in [p or r[0] for p, r in ST.SITES.values()] + list(ST.MUSEUM.values()) + [ST.PARK]: pl(G, P, 0)          # 터·박물관·주차장엔 잔디 없음
    for P in ST.MUSEUM.values(): pl(B, P, 255)                                                                       # 파랑 = 회색 포장
    pl(G, [Y.HBW(*q) for q in ((-69, -4), (-53, -4), (-53, 18), (-69, 18))], 255); pl(G, [Y.HBW(-46, Y.HBG - 3), Y.HBW(-46, Y.HBG + 3), Y.HBW(-73, Y.HBG + 4.2), Y.HBW(-73, Y.HBG - 4.2)], 0)      # 선의문 앞 곧은 흙길(문 가운데에 맞춤)
    # 동궁 남쪽 뜰: 솔숲은 흙바닥에 듬성한 풀, 동남쪽은 잔디밭(위성·거리뷰)
    N_ = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (H, W)).astype('f4'), (0, 0), 4.5); N_ = (N_ - N_.mean()) / N_.std()
    for P, t in ((ST.GROVE, .75), ([(157, -16), (212, -16), (212, 25), (157, 25)], .1)): a = np.zeros((H, W), 'u1'); pl(a, P, 255); G = np.where(a > 0, np.clip((N_ - t) * 420 + 60, 0, 255) * (a / 255.) + G * (1 - a / 255.), G).astype('u1')
    pl(G, [(159, 26), (213, 26), (213, 61), (159, 61)], 255)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../img/ground'); os.makedirs(out, exist_ok=True)
    cv2.imwrite(out + '/gyeongbok.png', np.dstack([B, I, G]), [cv2.IMWRITE_PNG_COMPRESSION, 9]); print(W, H, os.path.getsize(out + '/gyeongbok.png') // 1024, 'KB', '잔디', round((G[I > 128] > 128).mean(), 2))
main(sys.argv[1])
