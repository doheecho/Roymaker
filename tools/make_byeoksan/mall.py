# 벽산하이피아 상가: 회색 타일 + 청록 창틀, 남북 끝 둥근 탑과 갈색 돔, 서쪽 아치 유리문과 데크, 동쪽 뒷길 다리와 별관 주차장 벽
MJ = json.load(open(os.path.join(HERE, 'mall.json'))); MO = MJ['o']; X0m, Z0m = X(MO[0]), Z(MO[1]); f = Fr(*MO); f.o = (0.0, 0.0)          # 이 모델은 자기 중심이 원점(높이 0 = 1층 바닥)
y0 = -30.2; HW, HL = 11.6, 25.0; FH = [4.2, 3.6, 3.6, 3.6, 3.6, 3.6]; LV = np.cumsum([0] + FH); TOP = LV[-1]
P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2])
def sq(m, pts, uv=((0, 1), (1, 1), (1, 0), (0, 0))): quad(m, *pts, uv)
def west(k, b0, b1, z0, z1, off=.06): sign(k, P(-HW, b0), P(-HW, b1), z0, z1, off)
def east(k, b0, b1, z0, z1, off=.06): sign(k, P(HW, b1), P(HW, b0), z0, z1, off)
def winW(b0, b1, z0, z1, m='twin'): n = (b1 - b0) / 6; sq(m, [f(-HW - .05, b0, z0), f(-HW - .05, b1, z0), f(-HW - .05, b1, z1), f(-HW - .05, b0, z1)], ((0, 1), (n, 1), (n, 0), (0, 0)))
def winE(b0, b1, z0, z1, m='twin'): n = (b1 - b0) / 6; sq(m, [f(HW + .05, b1, z0), f(HW + .05, b0, z0), f(HW + .05, b0, z1), f(HW + .05, b1, z1)], ((0, 1), (n, 1), (n, 0), (0, 0)))
box3('mtile', f, -HW, HW, -HL, HL, -2.5, TOP + 1.1, faces='nsew'); box3('conc', f, -HW + .3, HW - .3, -HL + .3, HL - .3, TOP, TOP + .1, faces='t'); box3('mtile', f, -HW + .3, HW - .3, -HL + .3, HL - .3, TOP + .1, TOP + 1.1, faces='')
for s in (1, -1): quad('mtile', *([f(-HW + .3, s * (HL - .3), TOP), f(HW - .3, s * (HL - .3), TOP), f(HW - .3, s * (HL - .3), TOP + 1.1), f(-HW + .3, s * (HL - .3), TOP + 1.1)][::-s]))
box3('curb', f, -HW, HW, -HL, -HL + .3, TOP + 1.1, TOP + 1.2); box3('curb', f, -HW, HW, HL - .3, HL, TOP + 1.1, TOP + 1.2); box3('curb', f, -HW, -HW + .3, -HL, HL, TOP + 1.1, TOP + 1.2); box3('curb', f, HW - .3, HW, -HL, HL, TOP + 1.1, TOP + 1.2)
for k in range(1, 6):                                   # 층 이음 띠
    for s in (-1, 1): a = s * (HW + .02); q = [f(a, -HL, LV[k] - .12), f(a, HL, LV[k] - .12), f(a, HL, LV[k] + .06), f(a, -HL, LV[k] + .06)]; quad('paint', *(q if s < 0 else [q[1], q[0], q[3], q[2]]), None, '#8b8a88')
# 옥상: 계단탑·물탱크·초록 바닥
box3('paint', f, -8, 8, -9, 9, TOP + .1, TOP + .16, '#4f8a66', 't'); box3('mtile', f, -5, 2, 11, 18, TOP, TOP + 3.4); box3('paint', f, 4, 8, -18, -14, TOP, TOP + 2.4, '#d6d8d8')
for b in np.arange(-9, 9.1, 3): [bar('paint', f(a, b, TOP + .1), f(a, b, TOP + 3.2), .07, '#4f6f63') for a in (-8, 8)]
# 둥근 탑
def tower(b, h, base=-2.5):
    n = 24; r = 6.6; c = f(1.0, b, 0); Q = [(c[0] + cos(i * 2 * pi / n) * r, c[2] - sin(i * 2 * pi / n) * r) for i in range(n + 1)]; t = TX['mtile'][1]; arc = 2 * pi * r / n
    for i in range(n):
        (xa, za), (xb, zb) = Q[i], Q[i + 1]; quad('mtile', (xa, base, za), (xb, base, zb), (xb, h, zb), (xa, h, za), ((i * arc / t[0], -base / t[1]), ((i + 1) * arc / t[0], -base / t[1]), ((i + 1) * arc / t[0], -h / t[1]), (i * arc / t[0], -h / t[1])))
        ang = (i + .5) * 2 * pi / n; tall = i % 6 == 3
        for k in range(1, 6):
            if (not tall and i % 2): continue
            o = 1.008; w_ = .8 if tall else .42; m = ((xa + xb) / 2, (za + zb) / 2); g = lambda u: (c[0] + (m[0] + (xb - xa) * u - c[0]) * o, c[2] + (m[1] + (zb - za) * u - c[2]) * o); p, q = g(-w_ / 2), g(w_ / 2); z0, z1 = LV[k] + (.1 if tall else .9), LV[k] + (3.5 if tall else 2.9); quad('twin1', (p[0], z0, p[1]), (q[0], z0, q[1]), (q[0], z1, q[1]), (p[0], z1, p[1]), ((0, 1), (1, 1), (1, 0), (0, 0)))
    cyl('paint', c[0], c[2], h, h + .5, r + .25, n=n, col='#a9a7a3'); rr = r - 1.2; pr = [(rr, h + .5), (rr * .97, h + 1.4), (rr * .82, h + 2.5), (rr * .5, h + 3.4), (.05, h + 3.8)]
    for (ra, ya), (rb, yb) in zip(pr, pr[1:]): cyl('paint', c[0], c[2], ya, yb, ra, rb, n, '#6b4a3a' if ya > h + .6 else '#5a3e31', False)
tower(-HL - 1.5, TOP + 3.6); tower(HL + 1.5, TOP + 3.6)
# 서쪽 정면 창: 가운데 튀어나온 유리칸 양쪽으로 층마다 띠창
for k in range(1, 6):
    z = LV[k] + 1.0
    for b0, b1 in ((-23, -19), (-17, -5), (6.5, 14.5), (17, 23)): winW(b0, b1, z, z + 1.8)
for k in range(3, 6): box3('twin', f, -HW - 1.6, -HW, -2.5, 3.5, LV[k] + .5, LV[k] + 3.1, faces='nsw'); box3('mtile', f, -HW - 1.7, -HW, -2.7, 3.7, LV[k] + 3.1, LV[k] + 4.1 if k < 5 else TOP + 1.6, faces='nswtb')
box3('mtile', f, -HW - 1.7, -HW, -2.7, 3.7, LV[3] - .3, LV[3] + .5, faces='nswb')
west('store', -14, 0, TOP + .15, TOP + .95, .1); west('tkd', -16, -8.5, LV[5] + 1.1, LV[5] + 2.3, .1); west('church', -8, -1.5 - 3.5, LV[5] + 1.1, LV[5] + 2.1, .1); west('storew', -16.6, -7, LV[3] + 1.1, LV[3] + 2.6, .1); west('rent', -15, -10, LV[3] - .55, LV[3] + .15, .1); west('ban', -17, -5.5, LV[1] + 1.0, LV[1] + 2.6, .12); west('golf', -14, -8.5, LV[2] - .5, LV[2] + .1, .1); west('smile2', 7, 12, LV[1] + 1.1, LV[1] + 2.7, .1)
# 정문: 반원 아치 유리문(북쪽)
ab = -21.0; aw = 7.0; ah = 7.0
for i in range(16):                                     # 아치 돌테
    t0, t1 = pi * i / 16, pi * (i + 1) / 16; p = lambda t_, r: (ab - cos(t_) * r, ah - aw / 2 + sin(t_) * r); r1_, r2_ = aw / 2, aw / 2 + 1.0; q = [(-HW - .9, *p(t0, r2_)), (-HW - .9, *p(t0, r1_)), (-HW - .9, *p(t1, r1_)), (-HW - .9, *p(t1, r2_))]; F_ = [f(*v) for v in q]; quad('wall', *F_); quad('wall', *F_[::-1])
    a, b = p(t0, r2_), p(t1, r2_); quad('wall', f(-HW - .9, *a), f(-HW - .9, *b), f(-HW, *b), f(-HW, *a)); a, b = p(t0, r1_), p(t1, r1_); quad('wall', f(-HW - .9, *b), f(-HW - .9, *a), f(-HW, *a), f(-HW, *b))
for s in (-1, 1): box3('mtile', f, -HW - .9, -HW, ab + s * (aw / 2 + .5) - .5, ab + s * (aw / 2 + .5) + .5, -.3, ah - aw / 2)
sq('signarch', [f(-HW - .3, ab - aw / 2, 0), f(-HW - .3, ab + aw / 2, 0), f(-HW - .3, ab + aw / 2, ah), f(-HW - .3, ab - aw / 2, ah)]); sign('archname', P(-HW - .9, ab - 3.4), P(-HW - .9, ab + 3.4), ah + 1.1, ah + 1.85, .05)
# 1층 가게
winW(-15.8, 22.5, .15, 3.0, 'shopf')
for i in range(8): b = -16 + i * 5.5; box3('mtile', f, -HW - .35, -HW, b - .3, b + .3, -.3, 4.1, faces='nsw')
for k, b in (('hana', -15.4), ('smile', -9.9), ('park', -4.4), ('hyun', 1.1), ('cafe', 6.6), ('cvs', 12.1)): west(k, b, b + 4.8, 3.02, 3.95, .14)
west('hanav', -16.35, -15.7, .5, 3.4, .42); west('smilev', -10.9, -10.2, .5, 3.4, .42)
box3('canopyg', f, -HW - 1.6, -HW, -15.5, 6, 4.1, 4.18, '#7fb0a8', 'tb') if 'canopyg' in TX else None
# 데크: 가게 앞 마당 — 화단, 난간, 넓은 계단
def fl(m, a0, a1, b0, b1, y): box3(m, f, a0, a1, b0, b1, y - 2.2, y, faces='nsewt')
fl('paver', -HW - 5.0, -HW, -17, 21, .02)
for i in range(4): fl('curb', -HW - 5.0 - (4 - i) * .35, -HW - 5.0 - (3 - i) * .35, -24.5, -15, -.02 - (4 - i) * .16)
fl('paver', -HW - 5.0, -HW - .9, -24.5, -17, .0)
for b0, b1 in ((-13, -7), (-4, 3), (7, 13)): box3('pstone', f, -HW - 5.0, -HW - 3.6, b0, b1, 0, .5, faces='nsew'); box3('grass', f, -HW - 4.95, -HW - 3.65, b0 + .05, b1 - .05, .4, .46, faces='t'); [blob(*f(-HW - 4.3, b, .75), .75, .5, .8, '#5f8a3c') for b in np.arange(b0 + .8, b1 - .3, 1.1)]
def fen(a0, b0, a1, b1, y, h=1.1): L = hypot(a1 - a0, b1 - b0); sq('rail', [f(a0, b0, y), f(a1, b1, y), f(a1, b1, y + h), f(a0, b0, y + h)], ((0, 1), (L / 4, 1), (L / 4, 0), (0, 0)))
fen(-HW - 4.95, -13, -HW - 4.95, 21, .0); fen(-HW - 4.95, 21, -HW, 21, 0)
# 남쪽 끝: 데크에서 보도로 내려가는 계단, 지하주차장 입구
for i in range(8): fl('curb', -HW - 4.6, -HW - 2.2, 21 + i * .32, 21.32 + i * .32, -(i + 1) * .19)
box3('paint', f, -HW - .05, -HW, 21.4, 24.6, -1.4, 1.3, '#17191b', 'w')
# 동쪽 뒷길 쪽: 뒷길 바닥이 3층쯤이다
for k in range(2, 6):
    z = LV[k] + .9
    for b0, b1 in ((-22, -16), (-14, -5), (5, 12), (14, 22)): winE(b0, b1, z, z + 1.9)
for k, b, w, l in (('safe', 5, 8.5, 3), ('study', 15, 5, 3), ('math', 5.4, 5.4, 2), ('read', 12, 4, 2) if 0 else ('read', 14.4, 3.6, 2), ('nori', -8.6, 3.4, 2), ('moon', -13.6, 4.6, 2)): east(k, b, b + w, LV[l] + 1.0, LV[l] + 2.5, .1)
for i in range(9): b = -20 + i * 4.8; z = LV[2 + i % 3] + .1; box3('paint', f, HW, HW + .55, b, b + 1.0, z, z + .75, '#d9dad8', 'nsewtb')
for z in (LV[2] + .35, LV[3] + .5): bar('paint', f(HW + .16, -23, z), f(HW + .16, 23, z), .12, '#7d4a44')
# 실외기 발코니(탑 옆)
for s in (-1, 1):
    for k in range(2, 6): z = LV[k]; box3('wall', f, HW - 2.6, HW - .2, s * HL if s > 0 else -HL - 1.3, s * HL + 1.3 if s > 0 else -HL, z, z + .25, faces='nsewtb'); box3('wall', f, HW - .5, HW - .2, HL if s > 0 else -HL - 1.3, HL + 1.3 if s > 0 else -HL, z, z + 1.7); [bar('paint', f(HW - 2.6, s * (HL + 1.25), z + .5 + j * .32), f(HW - .4, s * (HL + 1.25), z + .5 + j * .32), .05, '#a99a7c') for j in range(4)]
# 뒷길을 건너는 다리 → 단지 쪽 별관 옥상
zb = Y(-17.0 - y0) - .05; xe = X(PADG['proof'].bounds[0] + 3) - X0m; bb = 1.5 
box3('mtile', f, HW, xe, bb - 4, bb + 4, zb - 1.3, zb, faces='nsewb', mt='paver'); box3('paver', f, HW, xe, bb - 4, bb + 4, zb - .1, zb + .02, faces='t')
for s in (-4, 4): box3('mtile', f, HW, xe, bb + s - .15, bb + s + .15, zb, zb + .9); fen(HW, bb + s, xe, bb + s, zb + .9, .5)
# 별관 주차장 입구(뒷길 동쪽 벽)
gx = 1217.5; g0 = R_(gx, 1112); L = LineString(max(geoms(SITE), key=lambda g: g.contains(PADG['proof'].centroid)).exterior.coords); d = L.project(Point(R_(1210, 1108))); a, b = L.interpolate(d - 8.5), L.interpolate(d + 8.5); a, b = (a, b) if a.y < b.y else (b, a)
pw = lambda t, o: (X(a.x + (b.x - a.x) * t) - X0m - o * (b.y - a.y) / dist((a.x, a.y), (b.x, b.y)), Z(a.y + (b.y - a.y) * t) - Z0m + o * (b.x - a.x) / dist((a.x, a.y), (b.x, b.y)))
zg = Y(float(outer(a.x - 2, (a.y + b.y) / 2)[0]) + .45 - y0); hh = Y(-17 - y0)
def face(m, t0, t1, z0, z1, o, col=None): p, q = pw(t0, o), pw(t1, o); quad(m, (p[0], z0, p[1]), (q[0], z0, q[1]), (q[0], z1, q[1]), (p[0], z1, p[1]), None, col)
face('wall', 0, 1, zg - .6, hh, .25); face('paint', .12, .88, zg, zg + 2.7, .3, '#1a1a1c'); face('paint', .12, .88, zg, zg + .5, .32, '#7a2622'); sign('pin', pw(.06, .32), pw(.94, .32), zg + 2.75, min(hh, zg + 4.7), .02); sign('pv', pw(.0, .3), pw(.07, .3), zg + 1.8, zg + 3.8, .02)
p = pw(1.12, 1.2); cyl('paint', p[0], p[1], zg - .3, zg + 2.5, 1.0, n=10, col='#b9bbb9'); sign('booth', (p[0] - 1.02, p[1] - .9), (p[0] - 1.02, p[1] + .9), zg + 1.0, zg + 1.9, .02); blob(p[0], zg + 2.8, p[1], .35, .35, .35, '#e9e0b4')
kit.ANG = 0; save(os.path.join(OUT, 'mall.glb'), 'ByeoksanHipia'); keep_signs('벽산하이피아', (X(MO[0]), Y(MJ['y']), Z(MO[1])))
