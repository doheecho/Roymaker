# 바닥: 잔디·벽돌길·주차장·광장, 연못가 턱, 지하차도 어귀와 굴, 월드컵터널 어귀
from mk import *
YG = lambda x, z: ghv(x, z) / S
for m, T__ in tiles(): mesh_xy(m, T__, YG)
# 부지 가장자리 밑단(땅 메시와 사이가 비치지 않게)
for g in SITE:
    for ln_ in (lambda q: q.geoms if hasattr(q, 'geoms') else [q])(shapely.geometry.polygon.orient(g).exterior.segmentize(14).difference(tun.line.buffer(THW + 11, cap_style=2))):
        Q = list(ln_.coords)
        for p, q in zip(Q, Q[1:]): y0, y1 = Y(gh(*p)), Y(gh(*q)); quad('conc', (X(q[0]), y1 - 1.2, Z(q[1])), (X(p[0]), y0 - 1.2, Z(p[1])), (X(p[0]), y0, Z(p[1])), (X(q[0]), y1, Z(q[1])))
# 연못가: 나무 데크 밑 자연석 턱
e = POND.buffer(.2).segmentize(6)
walls('stone', e, Y(POND_L - 3), Y(GP + LIFT) + .0, '#ffffff', out=False); tx('stone', pavers(['#8d8a80', '#7f7d74', '#9a978c', '#88857b'], '#5f5d56', 5, 5, brick=True, a=9), (4, 3))
_rs = random.Random(4)
for g in geoms(e):                                             # 남쪽 숲가에 놓인 바위
    L = g.exterior; t = 0
    while t < L.length:
        p = L.interpolate(t); t += _rs.uniform(5, 13)
        if PROM.buffer(4).contains(p): continue
        blob(X(p.x), Y(GP + LIFT) - .15, Z(p.y), _rs.uniform(.5, 1.3), _rs.uniform(.35, .7), _rs.uniform(.5, 1.1), _rs.choice(['#8b887e', '#9a968a', '#77756c']), 'rock')
TEX['rock'] = (webp(noise('#f0f0f0', 12, 128, .6)), (2, 2)); PROP['rock'] = {}
# 잔디 가장자리 경계석
CB = unary_union([g for m, g in ZN if m in ('asph',)]).difference(unary_union([g for m, g in ZN if m in ('brick', 'paver', 'plaza', 'conc', 'granl', 'gran')]).buffer(.5))
def curb(g, w=.18, h=.14, col='#c9c7c0'):
    for q in geoms(g, 30):
        q = shapely.geometry.polygon.orient(q.simplify(.3)); inn = q.buffer(-w * S)
        ring = q.difference(inn).intersection(SU)
        for p in geoms(ring, .1):
            v = np.array(p.exterior.coords)
            T_ = np.array([list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p.segmentize(9)).geoms])[:, :, :2]; mesh_xy('paint', T_, lambda x, z: YG(x, z) + h, col)
        for a, b in zip(list(inn.exterior.coords), list(inn.exterior.coords)[1:]) if inn.geom_type == 'Polygon' else ():
            n = max(1, round(dist(a, b) / 12))
            for i in range(n): p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); r = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n); y0, y1 = gh(*p) / S, gh(*r) / S; both('paint', (X(r[0]), y1 - .05, Z(r[1])), (X(p[0]), y0 - .05, Z(p[1])), (X(p[0]), y0 + h, Z(p[1])), (X(r[0]), y1 + h, Z(r[1])), '#b9b7b0')
curb(unary_union([g for m, g in ZN if m == 'soil' and g.area < 900]), .2, .16)
# ── 월드컵지하차도 ──
tx('tile', pavers(['#d9dbd8', '#d3d5d2', '#dfe0dd'], '#b4b6b3', 8, 8, a=2), (4, 4)); tx('rib', pavers(['#a8a8a3', '#a2a29d'], '#85857f', 6, 1, a=5), (6, 6)); PROP['lite'] = dict(glow=.9)
HWd = UW / 2 + .95                                             # 벽 안쪽까지(raw)
def side_pts(rd_, a, b, off, n): return [(rd_.at(t), np.array((-rd_.tan(t)[1], rd_.tan(t)[0])) * off) for t in np.linspace(a, b, n)]
def sheet2(m, pts, lo, hi, col='#ffffff', flip=False):           # 선을 따라 선 벽: lo(t점), hi(t점) raw 높이
    sheet(m, np.array([[(X(p[0] + o[0]), lo(p) / S, Z(p[1] + o[1])), (X(p[0] + o[0]), hi(p) / S, Z(p[1] + o[1]))] for p, o in pts]), col, flip=flip, smooth=False)
GND = G + .0
for a, b in ((20, uN), (uS, und.len - 20)):                       # 어귀: 옹벽과 난간
    for sg in (-1, 1):
        q = side_pts(und, a, b, sg * HWd, 16); q2 = side_pts(und, a, b, sg * (HWd + 1.1), 16); top = lambda p: GND + 1.5
        sheet2('rib', q, lambda p: p[2] - .4, top, flip=sg > 0); sheet2('rib', q2, lambda p: GND - .6, top, flip=sg < 0)
        sheet('conc', np.array([[(X(p[0] + o[0]), top(p) / S, Z(p[1] + o[1])), (X(r[0] + k[0]), top(p) / S, Z(r[1] + k[1]))] for (p, o), (r, k) in zip(q, q2)]), '#ffffff', flip=sg < 0, smooth=False)
        for (p, o), (r, k) in zip(q2, q2[1:]): bar((X(p[0] + o[0]), top(p) / S + .55, Z(p[1] + o[1])), (X(r[0] + k[0]), top(r) / S + .55, Z(r[1] + k[1])), .07, '#8d989d'); bar((X(p[0] + o[0]), top(p) / S, Z(p[1] + o[1])), (X(p[0] + o[0]), top(p) / S + .55, Z(p[1] + o[1])), .06, '#8d989d')
CE = GND - .9                                                   # 굴 천장(raw)
for sg in (-1, 1): sheet2('tile', side_pts(und, uN, uS, sg * HWd, 18), lambda p: p[2] - .4, lambda p: max(CE, p[2] + 6.2), flip=sg > 0)
q, q2 = side_pts(und, uN, uS, -HWd, 18), side_pts(und, uN, uS, HWd, 18); sheet('conc', np.array([[(X(p[0] + o[0]), CE / S, Z(p[1] + o[1])), (X(r[0] + k[0]), CE / S, Z(r[1] + k[1]))] for (p, o), (r, k) in zip(q, q2)]), '#b9bab5', smooth=False); sheet('conc', np.array([[(X(p[0] + o[0]), CE / S, Z(p[1] + o[1])), (X(r[0] + k[0]), CE / S, Z(r[1] + k[1]))] for (p, o), (r, k) in zip(q, q2)]), '#b9bab5', smooth=False, flip=True)
for off in (-5, 5):
    q = side_pts(und, uN + 6, uS - 6, off, 34)
    for (p, o), (r, k) in list(zip(q, q[1:]))[::2]: bar((X(p[0] + o[0]), CE / S - .12, Z(p[1] + o[1])), (X(r[0] + k[0]), CE / S - .12, Z(r[1] + k[1])), .22, '#fff6dc', 'lite')
for t, sg in ((uN, 1), (uS, -1)):                                 # 어귀 이마
    p = und.at(t); u = und.tan(t); n = np.array((-u[1], u[0])); a, b = p[:2] - n * (HWd + 1.1), p[:2] + n * (HWd + 1.1); d = u * 1.6 * sg
    c = lambda q, y: (X(q[0]), y / S, Z(q[1])); both('rib', c(a, CE), c(b, CE), c(b, GND + 1.5), c(a, GND + 1.5)); both('rib', c(a + d, GND - .5), c(b + d, GND - .5), c(b + d, GND + 1.5), c(a + d, GND + 1.5)); both('conc', c(a, GND + 1.5), c(b, GND + 1.5), c(b + d, GND + 1.5), c(a + d, GND + 1.5))
# ── 월드컵터널: 어귀 두 곳과 굴 안 ──
HT = THW; TH = 9.2                                       # 반폭, 안 높이(raw)
for sg in (-1, 1): sheet2('tile', side_pts(tun, 0, tun.len, sg * HT, 26), lambda p: p[2] - .5, lambda p: p[2] + TH - 2.2, flip=sg > 0)
ARC = [(HT * cos(pi - i * pi / 10), TH - 2.2 + 3.0 * sin(i * pi / 10)) for i in range(11)]
G_t = np.array([[(X(p[0] - u[1] * w), (p[2] + y) / S, Z(p[1] + u[0] * w)) for w, y in ARC] for p, u in ((tun.at(t), tun.tan(t)) for t in np.linspace(0, tun.len, 26))]); sheet('conc', G_t, '#a9aaa6'); sheet('conc', G_t, '#a9aaa6', flip=True)
for off in (-.7, .7): sheet2('tile', side_pts(tun, 0, tun.len, off, 20), lambda p: p[2] - .3, lambda p: p[2] + TH + .7, flip=off < 0)     # 가운데 벽
for off in (-10, 10):
    q = side_pts(tun, 6, tun.len - 6, off, 60)
    for (p, o), (r, k) in list(zip(q, q[1:]))[::2]: y = TH + .1; bar((X(p[0] + o[0]), (p[2] + y) / S, Z(p[1] + o[1])), (X(r[0] + k[0]), (r[2] + y) / S, Z(r[1] + k[1])), .25, '#ffe9c0', 'lite')
for t, sg in ((0, -1), (tun.len, 1)):                               # 이마 벽과 날개벽
    p = tun.at(t); u = tun.tan(t) * sg; n = np.array((-u[1], u[0])); c = lambda w, y, d=0: (X(p[0] + n[0] * w + u[0] * d), (p[2] + y) / S, Z(p[1] + n[1] * w + u[1] * d)); TP = TTOP
    for (w0, y0), (w1, y1) in zip(ARC, ARC[1:]): both('stone', c(w0, y0, .4), c(w1, y1, .4), c(w1, TP, .4), c(w0, TP, .4)); both('conc', c(w0, y0, .4), c(w1, y1, .4), c(w1, y1, -4), c(w0, y0, -4))
    for s2 in (-1, 1):
        for w0, w1, y0, y1, d0, d1 in ((HT, HT + 14, TP, TP, .4, .4), (HT + 14, HT + 34, TP, 9, .4, 12), (HT + 34, HT + 52, 9, 1, 12, 26)): both('stone', c(s2 * w0, -2, d0), c(s2 * w1, -2, d1), c(s2 * w1, y1, d1), c(s2 * w0, y0, d0)); bar(c(s2 * w0, y0 + .3, d0), c(s2 * w1, y1 + .3, d1), .7, '#c9c6bb')
    bar(c(-HT, TP + .3, .4), c(HT, TP + .3, .4), .7, '#c9c6bb')
for q in TMR: flat('forest', q.segmentize(7), lambda x, z: np.maximum(ghv(x, z), 0 * x + float(np.interp(tun.near(q.centroid.coords[0]), tun.cum, tun.L[:, 2])) + TTOP - .5) / S)      # 어귀 위 흙 지붕
if __name__ == '__main__': print(save(HERE + '/build/land.glb', '월드컵경기장_바닥'))
