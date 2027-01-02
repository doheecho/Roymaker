# 롯데월드타워: 지상 123층, 555m. 밑동 윤곽은 layout.TOWER, 높이마다의 폭은 로드뷰(잠실역사거리)에서 잰 값(PROF)
from layout import *
from scipy.interpolate import PchipInterpolator
H = 555.
PROF = PchipInterpolator([0, 60, 110, 150, 167, 185, 204, 225, 247, 270, 296, 324, 355, 388, 425, 465, 510, 530, 541, 550, 555], [1, 1, 1, .996, .99, .978, .96, .937, .908, .877, .833, .787, .718, .632, .532, .444, .368, .315, .262, .2, .15])
SLOT = lambda h: 4.6 + 4.2 * (h / H) ** 1.2                  # 두 껍질 사이 세로 틈의 폭
K = 32                                                      # 껍질 하나의 창 칸 수(세로 살 사이)
_iB = min(range(len(TOWER)), key=lambda i: dist(TOWER[i], SEAM[1]))
HALF = [np.array((TOWER[:_iB + 1])[::-1]), np.array(([TOWER[0]] + TOWER[_iB:][::-1]))]                 # 북쪽 껍질(동남 틈 → 서북 틈), 남쪽 껍질(서북 → 동남). 밖에서 보아 왼 → 오른쪽
HALF[1][0] = TOWER[0]; HN = [np.array(resample(h, n=256)) for h in HALF]; LEN = [LineString(h).length for h in HALF]
def sec(k, h, t, grow=0.):                                  # 껍질 k, 높이 h, 둘레 비율 t(0~1) → (x, z). 위로 갈수록 모서리가 둥글어진다
    s = float(PROF(h)); w = SLOT(h) / 2 / (LEN[k] * s); q = w + (1 - 2 * w) * t; i = q * 256; j = int(min(255, max(0, floor(i)))); p = HN[k][j] + (HN[k][j + 1] - HN[k][j]) * (i - j); r = np.hypot(*p); b = sst((h - 230) / 300) * .62; r2 = r + (39.4 - r) * b
    return p / r * (r2 * s + grow)
TOPH = lambda t: H - 3.5 * sin(pi * t)                       # 꼭대기 선: 틈 쪽이 조금 높다
def textures():
    n = 1024; im = Image.new('RGB', (n, n)); d = ImageDraw.Draw(im); c = n // 4; fl = n // 4                # 4칸 × 4층
    for i in range(4):
        for j in range(4):
            b = [(104, 145, 184), (108, 149, 187), (100, 141, 180), (112, 153, 190), (118, 160, 194)][int(RND.integers(0, 5))]
            for h in range(2): v = RND.uniform(.97, 1.03); x0 = i * c + h * c // 2; d.rectangle((x0, j * fl, x0 + c // 2, j * fl + fl), fill=tuple(int(k * v) for k in b))
            d.rectangle((i * c, j * fl, (i + 1) * c, j * fl + 46), fill=tuple(int(k * .86) for k in b)); d.rectangle((i * c, j * fl + 44, (i + 1) * c, j * fl + 49), fill='#b4c8d8'); d.rectangle((i * c, j * fl, (i + 1) * c, j * fl + 7), fill='#c8d6e1')
            d.rectangle((i * c + c // 2 - 3, j * fl, i * c + c // 2 + 3, (j + 1) * fl), fill='#c6d3dd'); RND.random() < .12 and d.rectangle((i * c + 14, j * fl + 54, i * c + c // 2 - 6, j * fl + 54 + int(RND.integers(30, 120))), fill='#a9c6d8')
    tx('tglass', grain(im, 2), (4, 18), rough=.34, metal=.1, glow=.10)
    lo = im.copy(); e = ImageDraw.Draw(lo); v = np.asarray(lo, float); v = v * .72 + np.array([196, 224, 228]) * .30; lo = Image.fromarray(np.uint8(np.clip(v, 0, 255))); e = ImageDraw.Draw(lo)
    for y in range(0, n, 16):
        for x in range((y // 16 % 2) * 8, n, 16): e.ellipse((x, y, x + 5, y + 5), fill='#dbe8ea')
    for i in range(4): e.rectangle((i * c + c // 2 - 4, 0, i * c + c // 2 + 4, n), fill='#eef3f4'); e.rectangle((0, i * c, n, i * c + 11), fill='#f3f6f7')
    tx('tglow', lo, (4, 22), rough=.2, metal=.15, glow=.12)
    im = Image.new('RGB', (512, 512), '#2b3136'); d = ImageDraw.Draw(im); [d.rectangle((0, y, 512, y + 6), fill='#687177') for y in range(0, 512, 22)]; [d.rectangle((x, 0, x + 12, 512), fill='#b9c1c5') for x in (0, 250, 500)]; tx('tlouv', im, (4, 2.4), rough=.8)
    im = Image.new('RGB', (512, 512), '#4a6475'); d = ImageDraw.Draw(im)
    for j in range(4): y = j * 128; d.rectangle((0, y, 512, y + 26), fill='#2e3e4a'); d.rectangle((0, y + 26, 512, y + 32), fill='#8fa2af'); [d.rectangle((x, y, x + 5, y + 128), fill='#6d828f') for x in (126, 254, 382)]; d.rectangle((int(RND.integers(0, 3)) * 128 + 8, y + 36, int(RND.integers(3, 4)) * 128, y + 120), fill='#6d8ea2')
    tx('tslot', im, (6, 18), rough=.2, metal=.2, glow=.05)
    im = Image.new('RGBA', (256, 256), (196, 205, 210, 205)); d = ImageDraw.Draw(im); [d.rectangle((0, y, 256, y + 5), fill=(226, 231, 233, 255)) for y in range(0, 256, 32)]; [d.rectangle((x, 0, x + 3, 256), fill=(238, 242, 244, 210)) for x in (0, 128)]; tx('crown', im, (4, 9), alpha='BLEND', two=True, rough=.35)
    im = Image.new('RGB', (1024, 512), '#2d4450'); d = ImageDraw.Draw(im)                # 1층 로비 유리와 금색 문
    for i in range(4): x = i * 256; d.rectangle((x + 8, 20, x + 248, 512), fill='#6f97a4'); d.rectangle((x + 8, 20, x + 248, 200), fill='#9dbcc4'); d.rectangle((x + 124, 20, x + 132, 512), fill='#dfe6e8'); d.rectangle((x, 0, x + 12, 512), fill='#f0f3f4'); d.rectangle((x, 196, x + 256, 208), fill='#e4eaeb'); d.rectangle((x + 20, 300, x + 236, 512), fill='#86a9b2')
    for x in (256,): d.rectangle((x + 14, 216, x + 122, 508), outline='#c39a45', width=10); d.rectangle((x + 64, 216, x + 72, 508), fill='#c39a45')
    tx('lobby', im, (16, 7.4), rough=.2, glow=.22)
    im = Image.new('RGB', (512, 512), '#59646b'); d = ImageDraw.Draw(im); [d.rectangle((0, y, 512, y + 20), fill='#39434a') for y in range(0, 512, 42)]; [d.rectangle((x, 0, x + 26, 512), fill='#e9eef0') for x in (0,)]; tx('soffit', im, (3.2, 6), rough=.7, glow=.35)
def shell():
    HS = [8, 15, 23, 31, 39, 46, 60, 76, 92, 108, 124, 138, 150, 162, 174, 186, 198, 210, 222, 234, 246, 258, 270, 282, 294, 306, 318, 330, 342, 354, 366, 378, 390, 402, 414, 426, 438, 450, 462, 474, 486, 498]; T = np.linspace(0, 1, K + 1)
    for k in (0, 1):
        g = lambda hs: np.array([[(lambda p: (p[0], h, p[1]))(sec(k, h, t)) for h in hs] for t in T]); uv = lambda hs, m: [[(i / TEX[m][1][0], -h / TEX[m][1][1]) for h in hs] for i in range(K + 1)]
        sheet('tglass', g(HS[5:]), uv(HS[5:], 'tglass')); sheet('tglow', g(HS[:6]), uv(HS[:6], 'tglow')); g0 = g([0, 8]); sheet('lobby', g0, [[(i * 4 / 16, 1), (i * 4 / 16, 0)] for i in range(K + 1)])
        # 세로 살(흰 금속): 창 칸마다 하나. 위로 갈수록 모인다
        for i in range(K + 1):
            edge = i in (0, K); w = .9 if edge else .42; dp = .95 if edge else .7; top = TOPH(i / K); hs = HS + [h for h in (506, 514, 522, 528, 534, 540, 545, 549) if h < top - 2] + [top]; L, R, O1, O2 = [], [], [], []
            for h in hs:
                p = sec(k, h, i / K); q = sec(k, h, min(1, i / K + .004)) - sec(k, h, max(0, i / K - .004)); q /= np.hypot(*q); n = A(-q[1], q[0]) * 1.; n = n if n @ p > 0 else -n; f = 1 - .35 * sst((h - 250) / 300); a, b = p - q * w * f / 2, p + q * w * f / 2; L.append((a[0], h, a[1])); R.append((b[0], h, b[1])); O1.append((a[0] + n[0] * dp * f, h, a[1] + n[1] * dp * f)); O2.append((b[0] + n[0] * dp * f, h, b[1] + n[1] * dp * f))
            z = np.zeros((2, len(hs), 2)); c = '#f4f6f7' if edge else '#e6ebee'; sheet('fin', [O1, O2], z, c); sheet('fin', [L, O1], z, '#c9d2d8'); sheet('fin', [O2, R], z, '#c9d2d8')
        # 기계실 환기 살창 띠(면 가운데)
        for hs_, a, b in (((70,), 9, 23), ((115, 121, 127), 9, 22), ((205, 211, 217), 10, 22), ((284, 290), 10, 22), ((337, 343, 349, 355), 11, 21), ((371, 379), 11, 21), ((446, 452), 12, 20)):
            for h in hs_:
                G = [[(lambda p: (p[0], y, p[1]))(sec(k, y, i / K, .12)) for y in (h, h + 2.3)] for i in range(a, b + 1)]; sheet('tlouv', G, [[(i, 1), (i, 0)] for i in range(a, b + 1)])
        # 꼭대기 왕관: 비치는 살 껍질 + 안쪽 격자
        n = 15; G = []; U = []
        for i in range(K + 1): top = TOPH(i / K); hh = np.linspace(498, top, n); G.append([(lambda p: (p[0], h, p[1]))(sec(k, h, i / K)) for h in hh]); U.append([(i / 4, -h / 9) for h in hh])
        sheet('crown', G, U); rim = [G[i][-1] for i in range(K + 1)]; [bar(a, b, .7, '#f6f8f9') for a, b in zip(rim, rim[1:])]
        for hh in (505, 513, 521, 529): P = [(lambda p: (p[0], h, p[1]))(sec(k, h, t, -.5)) for t in np.linspace(0, 1, 17) for h in [min(hh, TOPH(t) - 1)]]; [bar(a, b, .34, '#dfe5e8', 'steel', n=3) for a, b in zip(P, P[1:])]
        lv = [499, 509, 519, 529, 539]
        for r in range(4):
            for i in range(8):
                for s_ in (0, 1): t0, t1 = ((i + (r % 2) * .5) / 8, (i + (r % 2) * .5 + (.5 if s_ else -.5)) / 8); t0, t1 = min(1, max(0, t0)), min(1, max(0, t1)); a, b = sec(k, lv[r], t0, -.9), sec(k, lv[r + 1], t1, -.9); ya, yb = lv[r], min(lv[r + 1], TOPH(t1) - .5); yb > ya + 2 and bar((a[0], ya, a[1]), (b[0], yb, b[1]), .42, '#eef1f2', 'steel')
        arcs = [[(lambda p: (p[0], h, p[1]))(sec(k, h, t, .25)) for t in np.linspace(0, 1, 17) for h in [b0]] for b0 in (512, 519, 526, 533, 540, 546, 551)]; [bar(a, b, .28, '#ffe3b0', 'lamp', n=3) for P in arcs for a, b in zip(P, P[1:]) if a[1] < TOPH(0) and True]
def slots():
    HS = [0, 8, 30, 60, 100, 140, 180, 215, 250, 285, 320, 350, 380, 410, 440, 470, 500]
    for s in (0, 1):                                         # 0 = 서북 틈(북쪽 껍질 끝 | 남쪽 껍질 시작), 1 = 동남 틈
        a = lambda h: np.array(sec(0, h, 1 if s == 0 else 0)); b = lambda h: np.array(sec(1, h, 0 if s == 0 else 1)); E = lambda p, d: p * (1 - d / np.hypot(*p)); l, r = (a, b) if s == 0 else (b, a); D = 3.2
        V = lambda f, d, hs: [(E(f(h), d)[0], h, E(f(h), d)[1]) for h in hs]; z = np.zeros((2, len(HS), 2)); U = lambda hs: [[(x, -h / 18) for h in hs] for x in (0, 1)]
        sheet('tslot', [V(l, D, HS), V(r, D, HS)], U(HS)); sheet('fin', [V(l, -.1, HS), V(l, D, HS)], z, '#d4dbe0'); sheet('fin', [V(r, D, HS), V(r, -.1, HS)], z, '#d4dbe0')
        for h in (52, 86, 120, 124, 168, 211, 215, 262, 287, 330, 346, 350, 374, 410, 449, 453, 480): p, q = E(l(h), .8), E(r(h), .8); bar((p[0], h, p[1]), (q[0], h, q[1]), .5, '#20282e', h=1.1)
        for h in range(58, 118, 12): p, q = E(l(h), .5), E(r(h), .5); bar((p[0], h, p[1]), (q[0], h, q[1]), .9, '#e9eef0', h=1.)
        # 전망대(서울스카이) 쪽 둥근 발코니
        for h, o in ((500, .9), (505, .3), (510, -.3)):
            P = [np.array(E(l(h) * (1 - t) + r(h) * t, 1.2 - o - 1.8 * sin(pi * t))) for t in np.linspace(0, 1, 9)]; G = [[(p[0], h - 2.4, p[1]), (p[0], h + 1.6, p[1])] for p in P]; sheet('tslot', G, [[(i / 4, 1), (i / 4, .78)] for i in range(9)]); flat('paint', Polygon([tuple(p) for p in P] + [tuple(E(r(h), 6)), tuple(E(l(h), 6))]).buffer(0), h + 1.6, '#c8cfd3'); [bar((p[0], h + 2.7, p[1]), (q[0], h + 2.7, q[1]), .12, '#f2f5f6') for p, q in zip(P, P[1:])]
def top():
    for h, g in ((498.5, -.7),): flat('paint', Polygon([sec(k, h, t, g) for k in (1, 0) for t in np.linspace(0, 1, 17)]).buffer(0), h, '#8b959b')
    f = Fr(-1, 0, atan2(SEAM[1][1] - SEAM[0][1], SEAM[1][0] - SEAM[0][0])); box('tslot', f, -9, 9, -5, 5, 498.5, 511, '#b9c6cf', mt='paint', ct='#2c3c4c'); box('paint', f, -9.5, 9.5, -5.4, 5.4, 511, 512.2, '#dfe5e8', mt='paint', ct='#33465a')
    cyl(*f(2, 0)[[0, 2]], 512, 517, 2.1, 2.1, 12, '#c9d1d5'); cyl(*f(-6, 1)[[0, 2]], 512, 524, .25, .12, 6, '#e9edef'); [cyl(*f(x, y)[[0, 2]], 512, 515, 1, 1, 8, '#aab4ba') for x, y in ((6, 2), (7, -2), (-3, -2))]
CAN_N = smoothline(FP((915, 1152), (934, 1136), (960, 1113.7), (1002, 1089), (1073, 1076), (1139, 1097), (1199.5, 1147), (1239, 1207), (1246, 1255), (1242.6, 1303), (1236, 1322)), 2)
CAN_S = smoothline(FP((926, 1335), (941.6, 1365), (965, 1402), (1007, 1428), (1065, 1436), (1128, 1428), (1181, 1405), (1227, 1344)), 2)
def canopy():
    base = LineString(TOWER + TOWER[:1])
    for C in (CAN_N, CAN_S):
        C = np.array(resample(C, 1.6)); I = np.array([base.interpolate(base.project(Point(p))).coords[0] for p in C]); T_ = Polygon(C).buffer(0).difference(Polygon(TOWER).buffer(-.6)); flat('roofp', max(geoms(T_), key=lambda g: g.area), 7.7); R = C[::-1] if Polygon(list(C)).exterior.is_ccw == LineString(C).is_closed or True else C
        n = len(C); wl = 0
        for a, b in zip(C, C[1:]):                           # 가장자리 흰 띠(밖을 보게)
            m = (a + b) / 2; d = b - a; out = A(d[1], -d[0]); q = (a, b) if out @ m < 0 else (b, a); wall('paint', q[0], q[1], 6.75, 7.75, '#f5f7f7')
        G = np.array([[(C[i][0], 6.78, C[i][1]), (I[i][0] * .97, 4.7, I[i][1] * .97)] for i in range(n)]); d = C[-1] - C[0]; sheet('soffit', G, [[(i * 1.6 / 3.2, 0), (i * 1.6 / 3.2, 1)] for i in range(n)], flip=np.cross(G[1, 0] - G[0, 0], G[1, 1] - G[0, 0])[1] > 0)
        for i in range(1, n - 1, 3): o, p = C[i], I[i]; q = p + (o - p) * .25; bar((o[0], 6.7, o[1]), (q[0], 4.9, q[1]), .34, '#f2f5f5', h=.6); bar((q[0], 4.95, q[1]), (q[0] * .985, 0, q[1] * .985), .5, '#eef1f2', n=6)
def build(out):
    textures(); PROP['fin'] = dict(rough=.45, metal=.15, glow=.05); im = Image.new('RGB', (256, 256), '#aeb9be'); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 5, 256), fill='#848f95') for x in range(0, 256, 64)]; [d.rectangle((0, y, 256, y + 2), fill='#949ea4') for y in range(0, 256, 128)]; tx('roofp', im, (8, 8))
    shell(); slots(); top(); canopy(); save(f'{out}/tower.glb', '롯데월드타워')
if __name__ == '__main__': build(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/out')
