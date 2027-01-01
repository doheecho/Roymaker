# 카카오맵 일반지도 화면(KM.png, 세로 = K1 y + 589)에서 작은 건물 윤곽을 뽑아 foot.json으로 남긴다(한 번만 돌리면 된다): python3 foot.py KM.png
import cv2, numpy as np, json, sys, os
M = cv2.imread(sys.argv[1]).astype(int); m = (np.abs(M - 254).max(2) == 0).astype(np.uint8); road = (M.min(2) == 255).astype(np.uint8)
n, L, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4); o = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a < 40 or w > 140 or h > 140: continue
    q = np.zeros((h + 12, w + 12), np.uint8); q[6:-6, 6:-6] = (L[y:y + h, x:x + w] == i); q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); c, _ = cv2.findContours(q, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea)
    p = cv2.approxPolyDP(c, 1.3, True)[:, 0]; A = cv2.contourArea(p)
    if A < 45 or len(p) < 4: continue
    hull = cv2.contourArea(cv2.convexHull(p)); 
    if A / hull < .68: continue
    if A / hull > .76 and A < 2600: p = cv2.approxPolyDP(cv2.convexHull(p), 1.6, True)[:, 0]      # 글자에 가려 파인 자리를 편다
    o.append([[int(v[0] + x - 6), int(v[1] + y - 6 - 589)] for v in p])
yl = ((np.abs(M - np.array((203, 252, 255))).max(2) <= 2)).astype(np.uint8); yl = cv2.morphologyEx(yl, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); c, H = cv2.findContours(yl, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); Y = []
for k, p in enumerate(c):
    if H[0][k][3] >= 0 or cv2.contourArea(p) < 400: continue
    e = cv2.approxPolyDP(p, 1.0, True)[:, 0]; ho = []; j = H[0][k][2]
    while j >= 0:
        if cv2.contourArea(c[j]) > 260: ho.append([[int(v[0]), int(v[1] - 589)] for v in cv2.approxPolyDP(c[j], 1.0, True)[:, 0]])
        j = H[0][j][0]
    Y.append([[[int(v[0]), int(v[1] - 589)] for v in e], ho])
json.dump(dict(small=o, yellow=Y), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foot.json'), 'w')); print(len(o), len(Y))
