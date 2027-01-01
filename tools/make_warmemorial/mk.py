# 공용 도구: 입체 입면(../make_bongwan/relief.py) + 이 블록의 무늬·간판·자리표
import sys, os, io, random
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); sys.path += [os.path.join(H_, '../make_bongwan'), os.path.join(H_, '../make_xi')]
from relief import *
from ground import *
import kit, relief, signs as SG
import importlib.util as _iu
_sp = _iu.spec_from_file_location('bw_tex', os.path.join(H_, '../make_bongwan/tex.py')); TXM = _iu.module_from_spec(_sp); _sp.loader.exec_module(TXM)
from PIL import Image, ImageDraw, ImageFilter
from shapely import affinity as AF
rr = random.Random(7)
OWN = {'namsan', 'blue', 'dream', 'church1', 'yellow', 'cu', 'cathedral', 'restel', 'church2', 'woori', 'nasan', 'police', 'boy', 'mong', 'arch', 'pb'}      # 간판을 따로 그린 곳
for k in [h['n'] for h in HS if h['n'] and h['k'] not in OWN]: SG.shop(k)
PG, SBYTES, CELLS = SG.atlas(); SQ = []
# ── 무늬 ──
def tx(k, im, size, q=88): b = io.BytesIO(); im.convert('RGB').save(b, 'WEBP', quality=q, method=5); kit.TX[k] = (b.getvalue(), size)
for k_, v_ in TXM.webp().items():
    if k_ in ('paver', 'plaza', 'gran', 'conc', 'grass', 'asph', 'dirt', 'heli', 'roof', 'roofg', 'seong', 'court'): kit.TX.setdefault(k_, v_)
im = TXM.noise(Image.new('RGB', (128, 128), (238, 238, 238)), 16, 60); _b = io.BytesIO(); im.save(_b, 'WEBP'); kit.TX['leaf'] = (_b.getvalue(), (1, 1))
TXM.stones('paver', 256, ['#b9b3a7', '#b3ada1', '#bfb9ad', '#aea89c'], '#9b9589', 5, 10, 74); tx('paver', TXM.T['paver'], (2.4, 2.4)); TXM.stones('redb', 256, ['#a4624c', '#9a5a46', '#ad6c55', '#94543f'], '#7f4636', 4, 8, 71); TXM.stones('beig', 256, ['#d8c9a8', '#d2c29f', '#decfb0'], '#bfae8c', 4, 8, 72); TXM.stones('slate', 512, ['#a8a59c', '#9f9c94', '#b1aea5', '#98958c'], '#85827a', 4, 14, 73)
for k, s in (('redb', (1.6, 1.6)), ('beig', (1.6, 1.6)), ('slate', (8, 8))): tx(k, TXM.T[k], s)
N_ = lambda c, a, s, z=256: TXM.noise(Image.new('RGB', (z, z), TXM.hx(c)), a, s)
tx('tealp', N_('#8fbcbc', 5, 74), (4, 4)); tx('bluep', N_('#3f7fa6', 5, 75), (4, 4)); tx('orang', N_('#d99a68', 6, 76), (4, 4)); tx('sand', N_('#cdb48c', 9, 77).filter(ImageFilter.GaussianBlur(.7)), (6, 6)); tx('soil', N_('#5f6a42', 16, 78).filter(ImageFilter.GaussianBlur(1.1)), (5, 5))
w_ = np.random.default_rng(5); A = np.array([58, 84, 88.]) + gaussian_filter(w_.normal(0, 1, (256, 256)), 9, mode='wrap')[..., None] * 90 + gaussian_filter(w_.normal(0, 1, (256, 256)), 2, mode='wrap')[..., None] * 14; tx('water', Image.fromarray(np.uint8(np.clip(A, 0, 255))), (14, 14))
def _disc():                                             # 평화의광장 바닥: 돌바닥 + 둘레로 뻗은 흰 무늬 + 가운데 햇살 무늬(스카이뷰)
    n = 1536; R_ = 42.; k = n / 2 / R_; im = N_('#8d8a84', 9, 79, n); d = ImageDraw.Draw(im); P = lambda r, a: (n / 2 + r * k * sin(a), n / 2 - r * k * cos(a)); ci = lambda r, c, w=None: d.ellipse((n / 2 - r * k, n / 2 - r * k, n / 2 + r * k, n / 2 + r * k), **(dict(outline=c, width=w) if w else dict(fill=c)))
    q = random.Random(3)
    for _ in range(5200):
        r = R_ * sqrt(q.random()); a = q.uniform(0, 2 * pi); x, y = P(r, a); z = q.uniform(5, 13); g = q.randint(118, 152); d.polygon([(x + z * cos(t + q.uniform(-.3, .3)), y + z * sin(t) * .8) for t in np.arange(0, 6.2, 1.1)], fill=(g, g - 3, g - 9))
    im = im.filter(ImageFilter.GaussianBlur(.6)); d = ImageDraw.Draw(im); [ci(r, (186, 182, 172), 9) for r in (41.6, 36.4)]; d.ellipse((n / 2 - 41.4 * k, n / 2 - 41.4 * k, n / 2 + 41.4 * k, n / 2 + 41.4 * k), outline=(176, 172, 162), width=int(4.6 * k)); L_ = (196, 192, 182)
    for i in range(12):
        a = i * pi / 6; s = 1.0
        def q_(r0, r1, w0, w1): d.polygon([P(r0, a - w0), P(r1, a - w1), P(r1, a + w1), P(r0, a + w0)], fill=L_)
        for sg in (-1, 1): d.line([P(12.5, a + .02 * sg), P(21, a + sg * .12), P(26, a + sg * .09), P(27, a + sg * .17), P(31, a + sg * .15), P(31.5, a + sg * .05), P(34, a + sg * .05)], fill=L_, width=int(1.05 * k), joint='curve')
        d.line([P(33.6, a - .05), P(33.6, a + .05)], fill=L_, width=int(1.1 * k)); d.line([P(12, a + pi / 12), P(30, a + pi / 12)], fill=(160, 156, 147), width=int(.35 * k))
    ci(12.2, (182, 178, 168)); [d.line([P(5, i * pi / 48), P(12, i * pi / 48)], fill=(143, 139, 130), width=3) for i in range(96)]; ci(5, (203, 198, 186)); ci(3.3, (150, 146, 137)); ci(2.3, (205, 200, 188)); ci(1.1, (110, 107, 100)); return TXM.noise(im, 3, 80)
tx('disc', _disc(), (84, 84), 90)
def _tile():                                             # 기와(골이 진 지붕)
    im = Image.new('RGB', (256, 256), (225, 225, 225)); d = ImageDraw.Draw(im)
    for i in range(8): x = i * 32; [d.line((x + j, 0, x + j, 256), fill=(int(168 + 80 * sin(pi * j / 32)),) * 3) for j in range(32)]
    [d.line((0, y, 256, y), fill=(150, 150, 150), width=3) for y in range(0, 256, 42)]; return TXM.noise(im, 7, 81)
tx('v_tile', _tile(), (2, 2))
def _names():
    im = Image.new('RGB', (512, 768), (26, 27, 30)); d = ImageDraw.Draw(im); q = random.Random(2); d.rectangle((6, 6, 506, 762), outline=(70, 72, 76), width=5); d.rectangle((120, 34, 392, 62), fill=(176, 178, 180)); d.polygon([(70, 24), (104, 24), (104, 56), (87, 72), (70, 56)], fill=(196, 160, 70))
    for y in range(92, 742, 17):
        for x in range(28, 484, 46): [d.rectangle((x + j * 11, y + q.randint(0, 2), x + j * 11 + 7, y + 8), fill=(q.randint(112, 160),) * 3) for j in range(3)]
    return im
tx('names', _names(), (1, 1))
def _camo(c, s):
    r = np.random.default_rng(s); n = 256; im = np.zeros((n, n, 3)) + TXM.hx(c[0])
    for j, k in enumerate(c[1:]): A = gaussian_filter(r.normal(0, 1, (n, n)), 15, mode='wrap'); im[A > A.std() * (.25 + .15 * j)] = TXM.hx(k)
    return TXM.noise(Image.fromarray(np.uint8(im)), 4, s)
tx('camoA', _camo(['#5f6a4c', '#3f4a38', '#8a7f5c'], 82), (7, 7)); tx('camoT', _camo(['#5a6244', '#3c4434', '#6f6446', '#2c2f2a'], 83), (4, 4))
# 고층 아파트 외벽 한 장 = 4칸 × 4층
def _wall(k, nb, nf, cw, ch, bg, fn, size, seed): TXM.wall(k, nb, nf, cw, ch, bg, fn, seed); tx(k, TXM.T[k], size)
def f_xi(d, x, y, w, h, q, b, f): TXM.pane(d, x, y + 8, x + w, y + h * .62, ['#5f9a98', '#6ea6a2', '#4f8a8c', '#86b4ae'], q, .4); d.rectangle((x, y + h * .62, x + w, y + h), fill=TXM.hx(q.choice(['#9cc4bd', '#a6ccc5']))); d.rectangle((x, y, x + w, y + 8), fill=TXM.hx('#dfe5e3')); d.rectangle((x, y, x + 7, y + h), fill=TXM.hx('#e6ebe9')); d.line((x + w / 2, y, x + w / 2, y + h), fill=TXM.hx('#cfd8d6'), width=3)
_wall('v_xi', 4, 4, 96, 96, '#dfe5e3', f_xi, (9.6, 12), 90)
def f_xiw(d, x, y, w, h, q, b, f): d.rectangle((x, y, x + w, y + h), fill=TXM.hx('#e9e9e4')); d.line((x, y, x + w, y), fill=TXM.hx('#c9cac4'), width=3); (TXM.pane(d, x + w * .2, y + h * .24, x + w * .8, y + h * .72, ['#56707a', '#688490', '#47606a'], q, .3), d.rectangle((x + w * .2, y + h * .24, x + w * .8, y + h * .72), outline=TXM.hx('#f6f6f2'), width=4)); d.line((x + w / 2, y + h * .24, x + w / 2, y + h * .72), fill=TXM.hx('#f1f1ed'), width=3)
_wall('v_xiw', 4, 4, 96, 96, '#e9e9e4', f_xiw, (12, 12), 91)
def f_wm(d, x, y, w, h, q, b, f): [TXM.pane(d, x + i * w / 2 + 2, y + h * .2, x + (i + 1) * w / 2 - 2, y + h * .78, ['#4f7f88', '#3d6a74', '#5f9098', '#2f5059'], q, .45) for i in (0, 1)]; d.rectangle((x, y, x + w, y + h * .2), fill=TXM.hx('#5b5e63')); d.rectangle((x, y + h * .78, x + w, y + h), fill=TXM.hx('#54575c')); d.line((x, y + h * .2, x + w, y + h * .2), fill=TXM.hx('#8d9196'), width=3); d.line((x, y, x, y + h), fill=TXM.hx('#3c3f44'), width=4)
_wall('v_wm', 4, 4, 96, 96, '#54575c', f_wm, (11, 12.4), 92)
def f_ve(d, x, y, w, h, q, b, f): d.rectangle((x, y, x + w, y + h), fill=TXM.hx('#e7e6e1')); d.line((x, y, x + w, y), fill=TXM.hx('#cfcec8'), width=2); TXM.pane(d, x + w * .16, y + h * .2, x + w * .84, y + h * .8, ['#4a5a66', '#5b6c78', '#3c4a55'], q, .3); d.rectangle((x + w * .16, y + h * .2, x + w * .84, y + h * .8), outline=TXM.hx('#f4f4f0'), width=4); d.line((x + w / 2, y + h * .2, x + w / 2, y + h * .8), fill=TXM.hx('#dddddb'), width=3)
_wall('v_ve', 4, 4, 88, 88, '#e7e6e1', f_ve, (11.2, 11.4), 93)
def f_ve2(d, x, y, w, h, q, b, f): TXM.pane(d, x, y + h * .12, x + w, y + h * .74, ['#5f7480', '#6f8590', '#4e626e'], q, .3); d.rectangle((x, y, x + w, y + h * .12), fill=TXM.hx('#9aa0a2')); d.rectangle((x, y + h * .74, x + w, y + h), fill=TXM.hx('#8d9396')); d.line((x, y, x, y + h), fill=TXM.hx('#c4c8c9'), width=5)
_wall('v_ve2', 4, 4, 88, 88, '#8d9396', f_ve2, (11.2, 11.4), 94)
# 깃발 24장(참전국 깃발을 줄무늬로 단순하게)
FL = ['wkw', 'rwb_', 'us', 'r-w-r', 'bwr|', 'ryg', 'ybr', 'gwr|', 'bw+', 'rw+', 'rwr-', 'bwb', 'kyr', 'rb/', 'ob', 'gyb', 'rwr|', 'bwr-', 'ry', 'wr', 'bw+', 'rw+', 'gyr', 'kr']
def _flags():
    im = Image.new('RGB', (6 * 96, 4 * 64), 'white'); d = ImageDraw.Draw(im); K_ = dict(r='#c8242c', w='#f6f6f4', b='#23408f', k='#1c1c1e', y='#f2c21e', g='#1f7a46', o='#e8702a')
    for i, s in enumerate(FL):
        x, y = i % 6 * 96, i // 6 * 64; c = [K_[q] for q in s if q in K_]
        if s == 'wkw': d.rectangle((x, y, x + 96, y + 64), fill='#f8f8f6'); d.pieslice((x + 32, y + 16, x + 64, y + 48), 180, 360, fill='#c8242c'); d.pieslice((x + 32, y + 16, x + 64, y + 48), 0, 180, fill='#23408f'); [d.rectangle((x + a, y + b, x + a + 12, y + b + 9), fill='#222') for a, b in ((14, 9), (70, 9), (14, 46), (70, 46))]
        elif s == 'us': [d.rectangle((x, y + j * 5, x + 96, y + j * 5 + 4), fill=K_['r' if j % 2 == 0 else 'w']) for j in range(13)]; d.rectangle((x, y, x + 40, y + 34), fill=K_['b'])
        elif '+' in s: d.rectangle((x, y, x + 96, y + 64), fill=c[0]); d.rectangle((x + 30, y, x + 42, y + 64), fill=c[1]); d.rectangle((x, y + 26, x + 96, y + 38), fill=c[1])
        elif '|' in s: [d.rectangle((x + j * 96 / len(c), y, x + (j + 1) * 96 / len(c), y + 64), fill=q) for j, q in enumerate(c)]
        else: [d.rectangle((x, y + j * 64 / len(c), x + 96, y + (j + 1) * 64 / len(c)), fill=q) for j, q in enumerate(c)]
    return im
tx('flags', _flags(), (1, 1), 92); relief.TWOS = {'flags'}
# ── 자리표·도형 ──
def UF(u, v, rot=0): return Fr(*UR(u, v), AL + rot)      # 기념관 좌표 자리표: a 동, b 남(미터)
def PF(x, y, d=0): return Fr(*D(x, y), -radians(d))      # 그림 px 자리표: d = 화면 시계방향 각도
def gy(f, a=0, b=0): p = f(a, b, 0); return YG(p[0] * S + OX, p[2] * S + OZ)
def ygm(g, q=60): x, z = np.array(g.buffer(.5).exterior.segmentize(4).coords).T; return Y(float(np.percentile(ghv(x, z), q)))
def low(g): x, z = np.array(g.exterior.segmentize(4).coords).T; return Y(float(ghv(x, z).min())) - 1.0
def loft(m, R, col, cap=True, uvs=.25):                  # 고리(점 목록)들을 이어 붙인 껍질
    n = len(R[0]); c = L3(col); L = 0
    for A_, B_ in zip(R, R[1:]):
        d = dist(A_[0], B_[0]); w = 0
        for i in range(n):
            a, b, e, f = A_[i], A_[(i + 1) % n], B_[(i + 1) % n], B_[i]; s = dist(a, b); uv = ((w * uvs, L * uvs), ((w + s) * uvs, L * uvs), ((w + s) * uvs, (L + d) * uvs), (w * uvs, (L + d) * uvs)); w += s
            if dist(e, f) < 1e-4: tri(m, a, b, e, uv[:3], c)
            elif dist(a, b) < 1e-4: tri(m, a, e, f, (uv[0], uv[2], uv[3]), c)
            else: quad(m, a, b, e, f, uv, c)
        L += d
    if cap:
        for q, s in ((R[0], -1), (R[-1], 1)):
            m_ = tuple(np.mean(q, 0)); [tri(m, *((q[i], q[(i + 1) % n], m_) if s > 0 else (q[(i + 1) % n], q[i], m_)), ((0, 0),) * 3, c) for i in range(n) if dist(q[i], q[(i + 1) % n]) > 1e-4]
def body(m, f, ST, col, n=12, up=0):                     # 앞뒤로 긴 몸통: ST = (a, 가로 반지름, 세로 반지름, 중심 높이)
    loft(m, [[f(a, -cos(i * 2 * pi / n) * rw, zc + up + sin(i * 2 * pi / n) * rh) for i in range(n)] for a, rw, rh, zc in ST], col)
def slab(m, P, t, col, up=(0, 1, 0)):                    # 얇은 판(날개): 점 목록(위에서 본 시계 반대)과 두께
    P = [np.array(p, float) for p in P]; u = np.array(up) * t / 2; A_ = [tuple(p + u) for p in P]; B_ = [tuple(p - u) for p in P]; c = L3(col); n = len(P); sz = kit.TX[m][1][0] if m in kit.TX else 1
    nr = np.cross(P[1] - P[0], P[2] - P[0]); A2, B2 = (A_, B_) if np.dot(nr, up) > 0 else (A_[::-1], B_[::-1]); uv = lambda q: [(p[0] / sz, p[2] / sz + p[1] / sz) for p in q]
    for i in range(1, n - 1): T1 = (A2[0], A2[i], A2[i + 1]); T2 = (B2[0], B2[i + 1], B2[i]); tri(m, *T1, uv(T1), c); tri(m, *T2, uv(T2), L3(col, .8))
    for i in range(n): a, b, e, g = B2[i], B2[(i + 1) % n], A2[(i + 1) % n], A2[i]; quad(m, a, b, e, g, None, L3(col, .9)) if dist(a, b) > 1e-3 else 0
def pipe(m, A_, B_, r0, r1=None, n=8, col='#888888', cap=True):
    r1 = r0 if r1 is None else r1; a, b = np.array(A_, float), np.array(B_, float); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 1, 0)); s = np.array((1., 0, 0)) if np.linalg.norm(s) < 1e-3 else s / np.linalg.norm(s); t = np.cross(s, d)
    loft(m, [[tuple(p + s * r * cos(i * 2 * pi / n) + t * r * sin(i * 2 * pi / n)) for i in range(n)] for p, r in ((a, r0), (b, r1))], col, cap)
def ball(m, p, r, col, n=8, k=5, sq=1, lo=-.5):          # 공(위쪽 일부)
    loft(m, [[(p[0] + cos(i * 2 * pi / n) * r * cos(t), p[1] + r * sq * sin(t), p[2] - sin(i * 2 * pi / n) * r * cos(t)) for i in range(n)] for t in np.linspace(lo * pi, pi / 2, k + 1)], col, False)
def prism(m, f, P, b0, b1, col, side=None):              # (a, y) 윤곽을 b 방향으로 밀어낸 모양
    pg = orient(Polygon(P) if not hasattr(P, 'exterior') else P, 1); c, c2 = L3(col), L3(side or col, .9 if not side else 1)
    for t in shapely.constrained_delaunay_triangles(pg).geoms:
        q = list(orient(t, 1).exterior.coords)[:3]; A_ = [f(a, b1, y) for a, y in q]; B_ = [f(a, b0, y) for a, y in q][::-1]; tri(m, *A_, [(a / 4, -y / 4) for a, y in q], c); tri(m, *B_, [(a / 4, -y / 4) for a, y in q[::-1]], c)
    for rg in [pg.exterior, *pg.interiors]:
        q = list(rg.coords); [quad(m, f(a[0], b0, a[1]), f(b[0], b0, b[1]), f(b[0], b1, b[1]), f(a[0], b1, a[1]), None, c2) for a, b in zip(q, q[1:]) if dist(a, b) > 1e-4]
# ── 간판 ──
def put(k, w, t, y, W=None, h=None, o=.18, shop='기타', deep=1):
    c = CELLS[k]; r = c[3] / c[4]; W, h = (W, W / r) if W else (h * r, h)
    if W > w.L - .2: W, h = w.L - .2, (w.L - .2) / r
    s = min(max(w.L * t, W / 2 + .1), w.L - W / 2 - .1)
    for d in range(deep): p = w.P(s, o - (deep - 1 - d) * .045, y); SQ.append((k, *p, W, h, *w.n, shop))
    return s, W, h
def board(k, w, t, y, h, shop, col='#3f4245', th=.18, o=0): s, W, h = put(k, w, t, y, h=h, o=o + th + .03, shop=shop); w.box('paint', s - W / 2 - .06, s + W / 2 + .06, o, o + th, y - .06, y + h + .06, col); return s, W, h
def signf(k, f, a, b, y, W, shop, face=(0, 1)):          # 자리표 위의 간판(면이 보는 방향 = face (a,b))
    c = CELLS[k]; h = W * c[4] / c[3]; p = f(a, b, y); q = f(a + face[0], b + face[1], y); SQ.append((k, *p, W, h, q[0] - p[0], q[2] - p[2], shop)); return h
def steps_(s, col='#cdc8bd', rise=.16, side=True):       # 계단: (위 두 점, 아래 두 점, 위 높이, 아래 높이)
    a, b, c, d, ht, hb = s; y1, y0 = Y(ht + LIFT), Y(hb + LIFT); n = max(1, round((y1 - y0) / rise)); A_, B_, C_, D_2 = [np.array((X(p[0]), Z(p[1]))) for p in (a, b, c, d)]
    for i in range(n):
        p0, p1, q0, q1 = A_ + (D_2 - A_) * i / n, A_ + (D_2 - A_) * (i + 1) / n, B_ + (C_ - B_) * i / n, B_ + (C_ - B_) * (i + 1) / n; y = y1 - (y1 - y0) * (i + 1) / n + .0; yy = y; h = (y1 - y0) / n; v = vary(col, .03)
        quad('v_pl', (p1[0], yy, p1[1]), (q1[0], yy, q1[1]), (q0[0], yy, q0[1]), (p0[0], yy, p0[1]), None, v) if np.cross(np.append(q1 - p1, 0), np.append(p0 - p1, 0))[2] < 0 else quad('v_pl', (q1[0], yy, q1[1]), (p1[0], yy, p1[1]), (p0[0], yy, p0[1]), (q0[0], yy, q0[1]), None, v)
        e = [(p0[0], yy, p0[1]), (q0[0], yy, q0[1]), (q0[0], yy + h, q0[1]), (p0[0], yy + h, p0[1])]; quad('v_pl', *e, None, L3(col, .86)); quad('v_pl', *e[::-1], None, L3(col, .86))
