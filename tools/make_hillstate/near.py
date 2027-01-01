# 둘레 건물: 독서당인문아카데미센터·금호스포츠센터·펌프장, 금호로 북동 모퉁이 네 채, 리버마이다스빌, 금호제일감리교회, 성동구보훈회관 / 금호로 서쪽 주택가
def bld(g, y0, n, m, fh=3.0, roof='hsroof', par='wall', first=None, fh1=3.6, pr=1.0):      # 단순 건물: 층 무늬를 되풀이
    y1 = y0 + (fh1 if first else 0) + n * fh
    for q_ in geoms(g, .5):
        C = list(q_.exterior.coords)
        for a, b in zip(C, C[1:]):
            if dist(a, b) < .6: continue
            w = outw(a, b, q_); ya = y0 - .6; t = TX[m][1]; c = max(1, round(w.L / t[0]))
            if first: w.pic(first, 0, w.L, 0, y0, y0 + fh1, max(1, round(w.L / 7))); w.face('conc', 0, w.L, .01, ya, y0 + .1); ya = y0 + fh1
            z0 = y0 + (fh1 if first else 0); w.face(m, 0, w.L, 0, ya, y1, ((0, -(ya - z0) / fh / (t[1] / 2.85)), (c, -(ya - z0) / fh / (t[1] / 2.85)), (c, -(y1 - z0) / fh / (t[1] / 2.85)), (0, -(y1 - z0) / fh / (t[1] / 2.85))))
        top(roof, q_, y1); pr and parapet(q_, y1, pr, par, .2)
    return y1
def sides(g): C = list(g.exterior.coords); return [outw(a, b, g) for a, b in zip(C, C[1:]) if dist(a, b) > .6]
def side(g, dx, dz): return max(sides(g), key=lambda w: w.n @ np.array((dx, dz)) / hypot(dx, dz) + min(w.L, 20) * .004)
# ════════ 금호로 서쪽 주택가(바닥은 게임 땅, 건물마다 땅 높이에 맞춘다) ════════
_rw = ROADO.buffer(.6)
def west():
    PART[0] = '금호로 서쪽'; used_ = []
    def put(g, n, m, roof='groof', par='conc', first=None, pr=.9):
        C = np.array(g.exterior.coords); h = OUT(*C.T) ; y = Y(float(h.max())) - .05; ylow = Y(float(h.min())); walls('conc', g, ylow - 1.2, y + .05); used_.append(g); return y, bld(g, y, n, m, 2.9, roof, par, first, 3.4, pr)
    for x, z, l, w, a, n in ((60, 1218, 52, 11, 6, 5), (64, 1252, 40, 10, 10, 5)): g = rect(x, z, l, w, a).difference(_rw); y, y1 = put(g, n, 'hsCb', 'groof', 'bgst')
    lab(side(rect(60, 1218, 52, 11, 6), -1, 0), 'samsan', 3.5, y1 - 2, 1, .06, 3.2)
    g = rect(150, 1222, 34, 23, -70).difference(_rw); y, y1 = put(g, 7, 'hsCg', 'hsroof', 'gwall', 'sf_grey'); lab(side(g, 1, .2), 'yoyang', 7, y1 - 2.2, 1.1, .06, 7); g = rect(92, 1278, 40, 12, -24).difference(_rw); put(g, 2, 'villa3', 'hsroof', 'conc', 'sf_grey'); g = rect(126, 1262, 26, 11, 62).difference(_rw); put(g, 2, 'villa3', 'hsroof', 'wall', 'sf_blu')
    x, z = 118, 1311; C = rect(x, z, 26, 17, -18); y = Y(float(OUT(x, z)[0])); walls('paint', C, y + 5, y + 6.3, '#1f7f93'); top('paint', C, y + 6.3, '#e9eceb'); top('paint', C, y + 5, '#dfe3e3'); [w_.bot('paint', 0, w_.L, -5, 0, y + 5, '#dfe3e3') for w_ in sides(C)]; f = Fr(x, z, radians(18)); [cyl('paint', *f(i, j, 0)[::2], y - .6, y + 5, .22, n=8, col='#e3e6e6', cap=False) for i in (-5, 5) for j in (-2.6, 2.6)]; [box3('paint', f, i - .5, i + .5, j - .9, j + .9, y - .3, y + 1.9, '#1f9fae', 'nsewt') for i in (-5, 5) for j in (-.4,)]; [lab(w_, 'gscar', w_.L / 2, y + 5.1, 1.0, .05, 4) for w_ in sides(C)[:2]]; used_.append(C.buffer(7)); g = rect(132, 1334, 16, 9, 60).difference(_rw); put(g, 1, 'villa3', 'hsroof')
    blk = [Polygon([(0, 1147), (186, 1158), (176, 1196), (60, 1166), (4, 1170)]), Polygon([(40, 1186), (178, 1212), (160, 1260), (120, 1330), (20, 1215)]), Polygon([(-36, 1128), (4, 1140), (2, 1176), (-10, 1172)])]; q = random.Random(4); MM = ['villa1', 'villa2', 'villa3', 'villa4', 'villa1', 'villa2']
    for bi, B_ in enumerate(blk):
        B_ = B_.difference(_rw); ang = (4, 14, -60)[bi]; u = np.array((cos(radians(ang)), sin(radians(ang)))); v = np.array((-u[1], u[0])); c0 = np.array((B_.centroid.x, B_.centroid.y))
        for i in range(-9, 10):
            for j in range(-6, 7):
                c = c0 + u * i * 17.5 + v * j * 16; g = rect(*c, 14.2 + q.uniform(-1.5, 1.2), 12.4 + q.uniform(-1.4, 1.2), ang + q.uniform(-3, 3))
                if not B_.buffer(.8).contains(g) or any(g.distance(o) < 1.4 for o in used_): continue
                n = q.choice([2, 3, 3, 4, 4]); road = c[0] > 150 or c[1] < 1160; m = q.choice(MM); y, y1 = put(g, n, m, q.choice(['groof', 'groof', 'hsroof', 'groofc']), 'conc', q.choice(['sf_grey', 'sf_wh', 'sf_blu', 'sf_wood', 'sf_red']) if road else None); hr = rect(*(c + u * 3), 4.5, 4, ang); walls('conc', hr, y1, y1 + 2.4); top('groof', hr, y1 + 2.4); cyl('paint', X(c[0] - 4), Z(c[1] + 2), y1, y1 + 1.5, .7, n=9, col=q.choice(['#2f6fb0', '#e0c23a', '#d8d9d6']))
