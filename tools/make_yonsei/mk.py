# 무늬와 부품(make_thehill의 mesh·bld를 함께 쓴다)
from ground import *; import random
import mesh as MS; from mesh import Mesh, MAT, noise, stain, panels, brickt, rustic, FB, FR
import bld; from bld import Fr, flat, cw, inset, WIN
from PIL import Image, ImageDraw, ImageFilter, ImageFont
def rubble(seed=21, n=512, ivy=0.):                       # 어두운 막돌 쌓기(운모편암) + 담쟁이
    im = Image.new('RGB', (n, n), (70, 64, 56)); d = ImageDraw.Draw(im); r = random.Random(seed); y = 0
    for h in [30, 24, 36, 28, 32, 22, 38, 30, 26, 34, 28, 36, 24, 32, 30, 32, 30]:
        x = -r.randint(0, 40)
        while x < n: w = r.randint(28, 86); t = r.randint(-20, 20); c = r.choice([(124, 114, 98), (112, 104, 92), (136, 124, 104), (102, 97, 90), (128, 112, 92)]); d.rectangle((x + 1, y + 1, x + w - 2, y + h - 2), fill=tuple(v + t for v in c)); d.line((x + 2, y + 2, x + w - 3, y + 2), fill=tuple(min(255, v + t + 20) for v in c)); x += w
        y += h
    im = stain(im, seed, 26)
    if ivy:
        R = np.random.RandomState(seed + 1); a = R.rand(n, n); f = gaussian_filter(a, 26, mode='wrap'); m = f > np.quantile(f, 1 - ivy); d = ImageDraw.Draw(im)
        ys, xs = np.nonzero(m); k = R.permutation(len(xs))[:int(len(xs) * .05)]
        for x, y in zip(xs[k], ys[k]):
            t = r.randint(-22, 26); c = (62 + t, 92 + t, 40 + t // 2); q = r.randint(4, 8); d.polygon([(x, y - q), (x + q, y), (x, y + q), (x - q, y)], fill=tuple(int(v) for v in c))
    return im
def lousing(n=512):                                       # 학생회관: 청록 세로살 + 뾰족 아치 무늬
    im = Image.new('RGB', (n, n), (128, 146, 140)); d = ImageDraw.Draw(im)
    for i in range(4):
        x = i * 128; d.rectangle((x + 14, 40, x + 114, 500), fill=(58, 82, 84)); d.polygon([(x + 14, 92), (x + 64, 26), (x + 114, 92)], fill=(58, 82, 84)); d.rectangle((x + 60, 30, x + 68, 500), fill=(150, 168, 160)); d.rectangle((x + 14, 250, x + 114, 268), fill=(150, 168, 160)); d.rectangle((x + 20, 110, x + 56, 240), fill=(84, 112, 116)); d.rectangle((x + 72, 280, x + 108, 490), fill=(88, 118, 122))
    return im.filter(ImageFilter.GaussianBlur(.6))
def seatt(n=256):
    im = noise(n, (186, 182, 172), 8, 31, 1); d = ImageDraw.Draw(im); [d.line((x, 0, x, n), fill=(150, 146, 138), width=2) for x in range(0, n, 64)]; return stain(im, 31, 22)
def track(n=256): return noise(n, (72, 96, 138), 7, 33, 1)
def turfs(n=512):
    im = noise(n, (74, 122, 58), 9, 34, 1); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, n // 2, n), fill=(20, 50, 10, 34)); return im
def shin(c, c2, w=42, h=32, seed=35, n=512): return brickt(c, c2, seed, w, h, n, 9)
def louv(c=(120, 102, 84), n=256):
    im = noise(n, c, 4, 36); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 9, n), fill=tuple(v - 46 for v in c)), d.rectangle((x + 10, 0, x + 12, n), fill=tuple(v + 24 for v in c))) for x in range(0, n, 32)]; return im
def cwl(seed, g=(104, 146, 152), fr=(196, 202, 204), nx=4, ny=4, n=512):      # 유리벽 무늬
    im = Image.new('RGB', (n, n), fr); d = ImageDraw.Draw(im); r = random.Random(seed); w, h = n // nx, n // ny
    for i in range(nx):
        for j in range(ny):
            t = r.randint(-20, 20); x, y = i * w, j * h
            for k in range(h - 8): q = k / h; d.line((x + 4, y + 4 + k, x + w - 5, y + 4 + k), fill=tuple(int(v * (1.14 - .5 * q) + t) for v in g))
            if r.random() < .35: d.rectangle((x + 5, y + 5, x + w - 6, y + 4 + int(h * r.uniform(.15, .5))), fill=tuple(int(v * .6 + 96) for v in g))
        for j in range(ny): pass
    return im.filter(ImageFilter.GaussianBlur(.5))
def roofc(n=512): return stain(noise(n, (176, 174, 168), 7, 41, 1), 41, 26)
def paver(n=512): return MS.pave(45, n, ((186, 180, 170), (176, 170, 160), (194, 188, 178)), (150, 145, 136))
def gatep(n=1024):                                        # 정문 안 갈매기 무늬 돌바닥
    im = noise(n, (198, 190, 176), 6, 46); d = ImageDraw.Draw(im); [d.line([(0, y), (n // 2, y - 180), (n, y)], fill=(126, 116, 104), width=12) for y in range(0, n + 260, 74)]; return im
def asph(n=512): return stain(noise(n, (88, 88, 90), 8, 47), 47, 14)
def floorl(n=512):
    im = noise(n, (84, 94, 54), 12, 48, 1); return stain(im, 48, 30)
def lawnl(n=512): return stain(noise(n, (126, 138, 74), 11, 49, 1), 49, 26)
for k, v in {
 'rub': (lambda: rubble(), 3.6, '#ffffff', .95, 0, 0), 'ivy': (lambda: rubble(22, 512, .62), 4.6, '#ffffff', .96, 0, 0), 'dwg': (lambda: panels((196, 191, 183), (158, 152, 144, 255), 171, 64, 51, amp=8, off=85, var=7), 4.2, '#ffffff', .85, 0, 0), 'dwr': (lambda: rustic((176, 170, 160), 52), 4.6, '#ffffff', .95, 0, 0),
 'wht': (lambda: panels((226, 224, 217), (200, 197, 189, 255), 256, 128, 53, amp=4, var=3), 5, '#ffffff', .85, 0, 0), 'lime': (lambda: panels((222, 214, 200), (190, 181, 166, 255), 171, 86, 54, amp=5), 3.8, '#ffffff', .85, 0, 0), 'beige': (lambda: panels((216, 201, 176), (190, 174, 150, 255), 128, 43, 55, amp=5, var=4), 4, '#ffffff', .88, 0, 0), 'greyp': (lambda: panels((212, 212, 209), (176, 176, 174, 255), 171, 86, 56, amp=3, var=3), 4, '#ffffff', .8, 0, 0), 'stgy': (lambda: panels((164, 160, 153), (128, 124, 118, 255), 256, 86, 57, amp=8, off=128), 4.4, '#ffffff', .85, 0, 0),
 'orng': (lambda: brickt((206, 128, 78), (170, 112, 76), 58, 64, 16, 512, 10), 2.4, '#ffffff', .9, 0, 0), 'yelb': (lambda: brickt((204, 176, 130), (168, 146, 110), 59, 64, 16, 512, 10), 2.4, '#ffffff', .9, 0, 0), 'redb': (lambda: brickt((160, 88, 72), (128, 84, 72), 60, 64, 16, 512, 10), 2.4, '#ffffff', .9, 0, 0), 'brnb': (lambda: brickt((134, 112, 92), (104, 88, 74), 61, 64, 16, 512, 10), 2.4, '#ffffff', .9, 0, 0),
 'slt': (lambda: shin((122, 110, 96), (82, 74, 64)), 4, '#ffffff', .9, 0, 1), 'sltd': (lambda: shin((92, 92, 94), (60, 60, 62), seed=37), 4, '#ffffff', .9, 0, 1), 'giwa': (lambda: louv((92, 94, 98)), 2.2, '#ffffff', .85, 0, 1), 'copg': (lambda: shin((116, 156, 136), (86, 122, 104), seed=38), 4, '#ffffff', .7, .1, 1), 'dwro': (lambda: shin((122, 134, 130), (88, 100, 96), seed=39), 4, '#ffffff', .8, .05, 1), 'brnr': (lambda: louv((118, 82, 66)), 5, '#ffffff', .7, .1, 0), 'blur': (lambda: louv((74, 128, 184)), 5, '#ffffff', .6, .1, 0), 'gryr': (lambda: louv((160, 164, 168)), 5, '#ffffff', .5, .25, 1),
 'louv': (louv, 2.4, '#ffffff', .6, .2, 0), 'stu': (lousing, 7, '#ffffff', .6, .1, 0), 'cwa': (lambda: cwl(1), 6, '#ffffff', .2, .25, 0), 'cwg': (lambda: cwl(2, (96, 156, 142), (150, 186, 176)), 6, '#ffffff', .2, .25, 0), 'cwb': (lambda: cwl(3, (92, 138, 178), (222, 224, 226)), 7, '#ffffff', .2, .25, 0), 'cwd': (lambda: cwl(4, (58, 72, 84), (34, 40, 46), 8, 2), 6, '#ffffff', .2, .3, 0),
 'seat': (seatt, 3, '#ffffff', .95, 0, 1), 'track': (track, 5, '#ffffff', .95, 0, 0), 'turfg': (turfs, 16, '#ffffff', 1, 0, 0), 'roof': (roofc, 9, '#ffffff', .95, 0, 0), 'pav': (paver, 4.2, '#ffffff', .95, 0, 0), 'gatep': (gatep, 20, '#ffffff', .9, 0, 0), 'asph': (asph, 8, '#ffffff', .96, 0, 0), 'floor': (floorl, 11, '#ffffff', 1, 0, 0), 'lawn': (lawnl, 10, '#ffffff', 1, 0, 0), 'white': (None, 1, '#f1f1ee', .6, 0, 1),
}.items(): MAT[k] = v
rr = random.Random(5)
# ── 나무(공용 규칙: 5종, 잎 덩어리 20면 둘, 소나무 원뿔 3단) ──
GREEN = ['#5f7f3e', '#6a8a44', '#567538', '#73914a', '#4f6e36']
def tree(M, x, y, z, kind='b', s=1., seed=0):
    r = random.Random(seed); tr = '#5d4c3c'
    if kind == 'p':
        M.bar('paint', (x, y - .3, z), (x, y + 2.6 * s, z), .16 * s, tr, 3); c = r.choice(['#3f5f38', '#47683c']); [M.cone5((x, y + (1.9 + i * 1.5) * s, z), (2.3 - i * .55) * s, 2.5 * s, c, seed + i) for i in range(3)]
    elif kind == 'g': M.bar('paint', (x, y - .3, z), (x, y + 3.4 * s, z), .15 * s, tr, 3); c = r.choice(['#8aa04a', '#93a650', '#7f9a46']); M.ico((x, y + 4.6 * s, z), 1.9 * s, c, seed, 1.05); M.ico((x, y + 6.9 * s, z), 1.35 * s, c, seed + 1, 1.15)
    elif kind == 'm': M.bar('paint', (x, y - .3, z), (x, y + 2.4 * s, z), .2 * s, tr, 3); c = '#5b7c42'; M.cone5((x, y + 1.9 * s, z), 2. * s, 5.4 * s, c, seed); M.cone5((x, y + 5 * s, z), 1.4 * s, 5 * s, c, seed + 1)
    else: M.bar('paint', (x, y - .3, z), (x, y + 2.9 * s, z), .17 * s, tr, 3); c = r.choice(GREEN) if kind == 'b' else r.choice(['#a5603f', '#b26a72', '#8f4a3a']); a = r.uniform(0, 6.3); M.ico((x, y + 4.1 * s, z), 2.35 * s, c, seed, .82); M.ico((x + 1.1 * s * cos(a), y + 5.5 * s, z + 1.1 * s * sin(a)), 1.7 * s, c, seed + 1, .85)
# ── 벽 ── st = dict(m 벽, bay 칸 폭, win (종류, 폭, 높이, 아래), rec, …)
def face(F, H, nf, fh, st, found, g0=0., seed=0, shop=True):
    L_ = F.L; r = random.Random(seed); m = st['m']; b = st['bay']; k, ww, wh, sill = st['win']; n = max(0, int((L_ - 1.0) // b)); holes = []
    if L_ < 2.2: n = 0
    off = (L_ - n * b) / 2; frame = st.get('frame'); rec = st.get('rec', .25); base = st.get('base')
    for f in range(nf):
        y = f * fh
        if y + sill + wh > H - .2: break
        if k == 'rib':                                    # 띠창
            if L_ < 3: continue
            u0, u1 = .7, L_ - .7; holes.append((u0, u1, y + sill, y + sill + wh, 'rib'))
        else:
            for i in range(n): c = off + (i + .5) * b; holes.append((c - ww / 2, c + ww / 2, y + sill, y + sill + wh, k))
    ms = [(m, -found, H)] if not base else [(base[0], -found, base[1] * fh), (m, base[1] * fh, H)]
    for mm, a, t in ms: F.wall(mm, 0, L_, a, t, holes)
    for h in holes:
        if h[4] == 'rib':
            s = max(1, round((h[1] - h[0]) / 4.2)); w = (h[1] - h[0]) / s
            for q, c, d_ in ((h[2], 0, 1), (h[3], 1, 0)): pass
            P = F.p; M = F.M; e = -rec; M.quad('paint', P(h[0], h[2], e), P(h[1], h[2], e), P(h[1], h[2], 0), P(h[0], h[2], 0), col='#c9c4ba'); M.quad('paint', P(h[0], h[3], 0), P(h[1], h[3], 0), P(h[1], h[3], e), P(h[0], h[3], e), col='#a9a59c'); M.quad('paint', P(h[0], h[2], e), P(h[0], h[2], 0), P(h[0], h[3], 0), P(h[0], h[3], e), col='#b9b4aa'); M.quad('paint', P(h[1], h[2], 0), P(h[1], h[2], e), P(h[1], h[3], e), P(h[1], h[3], 0), col='#b9b4aa')
            [F.glass(st.get('glass', 'band'), h[0] + i * w, h[0] + (i + 1) * w, h[2], h[3], e, None, r) for i in range(s)]
        else:
            F.win(h[4], h[0], h[1], h[2], h[3], rec, 0, r=r, rc=st.get('rc'), sill=st.get('sill'))
            if frame: a, c = h[0], h[1]; F.box(frame, a - .22, c + .22, h[3], h[3] + .3, 0, .08, None, 'flrb'); F.box(frame, a - .22, c + .22, h[2] - .24, h[2], 0, .1, None, 'flrt'); F.box(frame, a - .22, a, h[2], h[3], 0, .06, None, 'flr'); F.box(frame, c, c + .22, h[2], h[3], 0, .06, None, 'flr')
    for y, h, d_, c in st.get('bands', ()):
        for f in range(nf) if y == 'f' else [None]:
            yy = (f * fh if f is not None else H + d_[1]); d0 = d_[0] if isinstance(d_, tuple) else d_; F.box(c if c in MAT else 'paint', -d0 * .0, L_, yy - h / 2, yy + h / 2, 0, d0, None if c in MAT else c, 'ftb')
    if st.get('pier'):
        pm, pw, pd = st['pier']; [F.box(pm, max(0, off + i * b - pw / 2), min(L_, off + i * b + pw / 2), -found, H, 0, pd, None, 'flr') for i in range(n + 1)]
def ringq(Q): Q = cw(Q); return list(zip(Q, list(Q[1:]) + [Q[0]]))
def foot(Q, others=()):                                   # 바닥 높이(모델 m): (1층 바닥, 기초 깊이)
    P = [np.array(a) + (np.array(b) - a) * t for a, b in ringq(Q) for t in (0, .25, .5, .75)]; h = [float(hm(p[0], p[1])[0]) for p in P]; return float(np.median(h)), float(np.median(h) - min(h))
def door(F, u, w=3., h=2.9, m='gran', canopy=True):
    F.box('glsd', u - w / 2, u + w / 2, 0, h, 0, .06, None, 'flrt'); F.glass('door', u - w / 2 + .12, u, .05, h - .1, .08, 0); F.glass('door', u, u + w / 2 - .12, .05, h - .1, .08, 0)
    if canopy: F.box('paint', u - w * .8, u + w * .8, h + .1, h + .42, 0, 2.1, '#d9d8d3', 'flrtb')
def topflat(M, Q, H, m='roof', par=.9, pm='conc', eq=True, seed=0):
    I = inset(cw(Q), .35); flat(M, m, [tuple(q) for q in I], H - par + .05); A = cw(Q)
    for a, b in zip(A, list(A[1:]) + [A[0]]): pass
    n = len(A)
    for i in range(n): j = (i + 1) % n; M.quad(pm, (*[A[i][0], H], A[i][1]), (A[j][0], H, A[j][1]), (I[j][0], H, I[j][1]), (I[i][0], H, I[i][1])); M.quad(pm, (I[i][0], H, I[i][1]), (I[j][0], H, I[j][1]), (I[j][0], H - par, I[j][1]), (I[i][0], H - par, I[i][1]))
    if eq:                                                # 옥상 설비
        P = Polygon([tuple(q) for q in inset(cw(Q), 2.6)]).buffer(0); r = random.Random(seed + 9); E = max(ringq(Q), key=lambda e: np.hypot(*(np.array(e[1]) - e[0]))); u = np.array(E[1]) - E[0]; u = u / np.hypot(*u); c = np.array(P.representative_point().coords[0]) if not P.is_empty else None
        if c is not None and P.area > 60:
            for _ in range(min(7, int(P.area / 110) + 1)):
                x0, y0, x1, y1 = P.bounds; p = np.array((r.uniform(x0, x1), r.uniform(y0, y1))); hx, hz = r.uniform(1.2, 2.6), r.uniform(.9, 1.5); B = Polygon([p + u * a * hx + np.array((-u[1], u[0])) * b * hz for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                if P.contains(B): M.box('paint', tuple(p), u, hx, hz, H - par, H - par + r.uniform(1.1, 2.), r.choice(['#b9bcbd', '#c8c8c4', '#a7abac']))
            C = Polygon([c + u * a * 3 + np.array((-u[1], u[0])) * b * 2.4 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if P.contains(C): M.box(pm, tuple(c), u, 3, 2.4, H - par, H + 2.4)
def gableroof(M, Q, y0, rise, m='slt', wall='rub', over=.35, copen=None, dormer=0):
    Q = cw(Q); e = [np.hypot(*(np.array(Q[(i + 1) % 4]) - Q[i])) for i in range(4)]; k = 0 if e[0] + e[2] > e[1] + e[3] else 1; A, B_, C_, D_ = [np.array(Q[(i + k) % 4], float) for i in range(4)]      # A→B 긴 변
    m1, m2 = (A + D_) / 2, (B_ + C_) / 2; u = bld.unit(m2 - m1); T = lambda p, y: (p[0], y, p[1]); h = np.hypot(*(A - D_)) / 2
    for P, q, R, W in ((A, B_, m2, m1), (C_, D_, m1, m2)):
        o = bld.unit((P + q) / 2 - (m1 + m2) / 2) * over; dy = -rise * over / h; M.quad(m, T(P + o, y0 + dy), T(q + o, y0 + dy), T(R, y0 + rise), T(W, y0 + rise)); M.quad('paint', T(q + o, y0 + dy), T(P + o, y0 + dy), T(P, y0 + dy - .1), T(q, y0 + dy - .1), col='#8a8174')
        for i in range(dormer):
            t = (i + .5) / dormer; c = P + (q - P) * t; n_ = bld.unit(o); w = .9; f = c + n_ * (-.5); yb = y0 + rise * .12; F = Fr(M, *( (f - bld.unit(q - P) * w, f + bld.unit(q - P) * w)), yb); F.q(wall, 0, 2 * w, 0, 1.3); F.glass('w2', .25, 2 * w - .25, .15, 1.2, .03); ap = f + n_ * 0; ridge = c - n_ * (h * .62); M.tri(wall, [F.p(0, 1.3), F.p(2 * w, 1.3), F.p(w, 2.1)]); M.quad(m, F.p(w, 2.1, .15), F.p(2 * w + .15, 1.25, .15), T(ridge + bld.unit(q - P) * w, yb + 1.25), T(ridge, yb + 2.1)); M.quad(m, F.p(-.15, 1.25, .15), F.p(w, 2.1, .15), T(ridge, yb + 2.1), T(ridge - bld.unit(q - P) * w, yb + 1.25)); M.quad(wall, F.p(0, 0), T(ridge - bld.unit(q - P) * w, yb), T(ridge - bld.unit(q - P) * w, yb + 1.3), F.p(0, 1.3)); M.quad(wall, T(ridge + bld.unit(q - P) * w, yb), F.p(2 * w, 0), F.p(2 * w, 1.3), T(ridge + bld.unit(q - P) * w, yb + 1.3))
    for P, q, c, s in ((D_, A, m1, -1), (B_, C_, m2, 1)):    # 박공벽
        M.tri(wall, [T(P, y0), T(q, y0), T(c, y0 + rise)])
        if copen:
            for a, b in ((P, c), (c, q)): ya, yb = (y0 - .1, y0 + rise + .1) if b is c else (y0 + rise + .1, y0 - .1); n_ = u * s; M.quad(copen, T(a + n_ * .12, ya), T(b + n_ * .12, yb), T(b + n_ * .12, yb + .45), T(a + n_ * .12, ya + .45)); M.quad(copen, T(a + n_ * .12, ya + .45), T(b + n_ * .12, yb + .45), T(b - n_ * .4, yb + .45), T(a - n_ * .4, ya + .45)); M.quad(copen, T(b - n_ * .4, yb - .3), T(a - n_ * .4, ya - .3), T(a - n_ * .4, ya + .45), T(b - n_ * .4, yb + .45))
def merlon(M, Q, y, m='gran', w=.9, h=.9, t=.35):          # 흉벽 톱니
    for a, b in ringq(Q):
        F = Fr(M, a, b, y); F.box(m, -.1, F.L + .1, -.25, .1, 0, .16, None, 'flrtb'); n = max(2, int(F.L / (w * 2))); s = F.L / n
        for i in range(n + 1): u = min(max(i * s, w / 2), F.L - w / 2); F.box(m, u - w / 2, u + w / 2, .1, h, -t, .1, None, 'flrtk')
def sub(Q, others):                                       # 다른 덩어리에 묻힌 벽은 그리지 않는다
    U_ = unary_union([Polygon(o).buffer(.25) for o in others]) if others else None; o = []
    for a, b in ringq(Q):
        l = LineString([a, b]); d = l.difference(U_) if U_ is not None else l
        for g in (d.geoms if hasattr(d, 'geoms') else [d]):
            if g.length > .6: c = list(g.coords); p0, p1 = np.array(c[0]), np.array(c[-1]); o.append((p0, p1) if (p1 - p0) @ (np.array(b) - a) > 0 else (p1, p0))
    return o
SIGNS = []                                                # (글자, 번호, 위치 프레임 …)
