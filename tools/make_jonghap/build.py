# 종합시장·흥인지문 블록(바닥·공원·상가·출입구·노점·옥상) GLB: python3 build.py 출력폴더 → danji.glb
from ground import *
import mesh as MM
from mesh import MAT, FONT, noise, Image, ImageDraw, ImageFont, hexc
# ── 간판 한 장 그림(atlas) ──
SG = {}                                                 # 이름: (글, 배경, 글자색, 가로, 세로, 세로쓰기)
def sg(k, t, bg, fg, w, h, v=False): SG[k] = (t, bg, fg, w, h, v)
for a in (('chu', '하동 추어탕', '#c8693a', '#ffffff', 420, 90), ('kyo', 'KyoChon 1991  교촌치킨 24시', '#4a4440', '#f2efe8', 760, 90), ('mip', '미플란트 치과', '#4b5258', '#e9d9a8', 460, 90), ('ssh', '동대문 신흥빌딩', '#4b5258', '#e9d9a8', 460, 90), ('onr', '온리원', '#141414', '#ffffff', 260, 100), ('ter', '테르시아 화장품', '#c4283a', '#ffffff', 420, 100), ('nal', '옷은 날개다', '#f1eee6', '#3a3a3a', 340, 100), ('jm', '제이머니 換錢  J.Money', '#e8a91c', '#5b2f86', 560, 130), ('park', '유료 주차장', '#2263c2', '#ffffff', 90, 330, True), ('byo', '별난오리', '#f0cf3a', '#c22a2a', 90, 400, True), ('gam', '감자탕 · 닭갈비', '#d8416c', '#ffffff', 420, 90), ('hd', 'Hotel Dongdaemun', '#a9a49a', '#2c3c5a', 620, 80), ('hd2', '동대문관광호텔', '#8a6d2c', '#ffffff', 440, 80), ('lot', 'LOTTERIA 롯데리아', '#d8296a', '#ffffff', 440, 80), ('cham', '참치  2F', '#eceae6', '#6a6a6a', 100, 330, True), ('biz', '비즈니스노래방 8F', '#1d1d1f', '#f0f0f0', 80, 560, True), ('sau', '사우나', '#f3f0ea', '#c02a2a', 90, 300, True),
          ('dck', '동대문치킨', '#2e6fa8', '#f6e05a', 330, 100), ('dst', 'D.STAY HOSTEL', '#f4f4f2', '#2a2a2c', 110, 640, True), ('mjk', '마작골 흑염소', '#e8b92a', '#2b2320', 420, 100), ('dgm', '동강물고기매운탕', '#f1efec', '#1e1e1e', 100, 520, True), ('gold', '골드 당구장 3F', '#f0ece2', '#b0302a', 520, 90), ('aeng', '앵콜 노래바', '#6b2a3a', '#ffffff', 90, 380, True), ('hong', '홍스치킨 24H', '#d8434a', '#ffffff', 100, 440, True), ('game', '부담없는 게임장', '#f3df3a', '#d0312a', 110, 480, True), ('east', '이스트만 의류', '#141416', '#dddddd', 460, 90), ('djg', '대정어패럴', '#e9e4d8', '#23406e', 380, 90), ('gab', '관광 가방', '#f2c81e', '#24489a', 340, 100), ('hyang', '향기나라', '#d23a98', '#ffffff', 100, 380, True), ('jang', '의류 잡화', '#1f4a3c', '#f1f1ea', 340, 100),
          ('dai', '다이소', '#f7f7f5', '#d8202a', 420, 120), ('sc', 'SC제일은행', '#f4f6f4', '#1470a8', 420, 90), ('shoe', '동대문신발', '#d8262c', '#ffffff', 460, 120), ('kkw', '동대문 꿀꽈배기', '#d8302c', '#fff4d8', 560, 120), ('led', 'DONGDAEMUN', '#16325c', '#bfe6ff', 520, 330), ('ex6', '6  동대문', '#2a2c30', '#f2c93a', 420, 90), ('ex7', '7  동대문', '#2a2c30', '#f2c93a', 420, 90), ('ex8', '8  동대문', '#2a2c30', '#f2c93a', 420, 90), ('ex9', '9  동대문', '#2a2c30', '#f2c93a', 420, 90), ('uc', '동대문지하쇼핑센터', '#5a5d62', '#ffffff', 560, 90), ('jw', 'JW MARRIOTT', '#dcd9d0', '#2a2824', 560, 80), ('dds', 'DONGDAEMUN SQUARE SEOUL', '#dcd9d0', '#2a2824', 760, 70), ('gate', '보물 흥인지문  Heunginjimun Gate', '#5b5648', '#f2eee2', 620, 90)): sg(*a)
AW, AH = 1536, 1536; UV = {}
def atlas():
    im = Image.new('RGB', (AW, AH), (90, 90, 90)); d = ImageDraw.Draw(im); x = y = rh = 0
    for k, (t, bg, fg, w, h, v) in sorted(SG.items(), key=lambda q: -q[1][4]):
        w, h = int(w * .74), int(h * .74)
        if x + w + 4 > AW: x, y, rh = 0, y + rh + 4, 0
        assert y + h < AH, '간판 그림이 넘침'
        d.rectangle((x, y, x + w, y + h), fill=bg); UV[k] = ((x + 1) / AW, (y + 1) / AH, (x + w - 1) / AW, (y + h - 1) / AH); rh = max(rh, h)
        if v:
            c = [q for q in t.replace('  ', ' ')]; n = len(c); s = min(int(h / (n + .4)), int(w * .86)); f = ImageFont.truetype(FONT, s, index=1)
            for i, q in enumerate(c): d.text((x + w / 2, y + h * (i + .5) / n), q, font=f, fill=fg, anchor='mm')
        else:
            s = int(h * .72)
            while ImageFont.truetype(FONT, s, index=1).getlength(t) > w * .92: s -= 1
            d.text((x + w / 2, y + h / 2), t, font=ImageFont.truetype(FONT, s, index=1), fill=fg, anchor='mm')
        x += w + 4
    return im
_AT = atlas()
def perf():                                             # 다이소·SC제일은행 건물의 구멍 난 흰 벽
    im = Image.new('RGB', (256, 256), (238, 238, 236)); d = ImageDraw.Draw(im)
    for j in range(8):
        for i in range(8):
            if (i * 3 + j * 5) % 4 in (0, 1): d.rectangle((i * 32 + (j % 2) * 12 + 3, j * 32 + 8, i * 32 + (j % 2) * 12 + 14, j * 32 + 21), fill=(96, 104, 112))
            d.rectangle((i * 32, j * 32, i * 32 + 31, j * 32 + 1), fill=(222, 222, 220))
    return im
def wallg(base, seed):                                  # 옅은 줄눈이 있는 외벽(색은 꼭짓점 색으로)
    im = noise(256, base, 3, seed); d = ImageDraw.Draw(im); [d.line((0, y, 256, y), fill=tuple(int(v * .9) for v in base)) for y in range(0, 256, 32)]; [d.line((x, 0, x, 256), fill=tuple(int(v * .93) for v in base)) for x in range(0, 256, 64)]; return im
def brick():
    im = Image.new('RGB', (256, 256), (196, 176, 160)); d = ImageDraw.Draw(im); r = np.random.RandomState(3)
    for j in range(16):
        for i in range(-1, 8): t = r.randint(-14, 14); d.rectangle((i * 32 + (j % 2) * 16 + 1, j * 16 + 1, i * 32 + (j % 2) * 16 + 30, j * 16 + 14), fill=(168 + t, 84 + t // 2, 62 + t // 2))
    return im
def corr():                                             # 녹슨 갈색 함석
    im = noise(128, (74, 60, 50), 5, 6); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 5, 128), fill=(56, 45, 38)) for x in range(0, 128, 16)]; return im
MAT.update({'sign': (lambda: _AT, 0, '#ffffff', .55, 0, 1), 'perf': (perf, 6.4, '#ffffff', .8, 0, 0), 'wall': (lambda: wallg((246, 246, 246), 2), 6, '#ffffff', .85, 0, 0), 'brick': (brick, 3.2, '#ffffff', .9, 0, 0), 'corr': (corr, 3, '#ffffff', .8, 0, 1), 'gls': (None, 1, '#ffffff', .22, .15, 1), 'pave2': MAT['pvg']})
M = MM.Mesh(); V = lambda x, z, h: (X(x), h / S, Z(z)); rnd = np.random.RandomState(7); np2 = lambda *q: [np.array(p) for p in N(*q)]
vf = lambda f, p: f(p[:, 0], p[:, 1]); g0 = lambda p: float(gha(*p)[0])
def flat(m, poly, f, s=6., col=None):                   # 다각형 바닥을 칸으로 잘라 높이를 입힌다
    for c in cells(poly, s):
        v, t = tris(c); h = vf(f, v); P = np.stack([X(v[:, 0]), h / S, Z(v[:, 1])], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; b = n < 0; P[b] = P[b][:, ::-1]; M.tri(m, P.reshape(-1, 3), col=col)
def edge(g, s=3.):                                      # 바깥선을 잘게: (점, 다음 점, 바깥 법선)
    for ri, r in enumerate([g.exterior] + list(g.interiors)):
        c = np.array(r.coords); ccw = r.is_ccw if ri == 0 else not r.is_ccw
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            if L < .02: continue
            u = (b - a) / L; o = np.array((u[1], -u[0])) * (1 if ccw else -1); k = max(1, ceil(L / s))
            for i in range(k): yield a + (b - a) * i / k, a + (b - a) * (i + 1) / k, o
# ── 바닥 ──
for n, g, f, m in REG:
    k = g.difference(BLD.buffer(-1)) if n == 'bldg' else g
    for q in geoms(k, .05): flat(m, q, f, 4 if n == 'garden' else 7)
EG = [(a, b, o, f, n) for n, g, f, m in REG for a, b, o in edge(g)]; A_, B_, O_ = (np.array([e[i] for e in EG]) for i in range(3)); T_ = B_ - A_; T_ /= np.linalg.norm(T_, axis=1, keepdims=True); ga, gb = vf(gha, A_ + O_ * .14 + T_ * .05), vf(gha, B_ + O_ * .14 - T_ * .05); outs = ~shapely.contains_xy(SITE, *((A_ + B_) / 2 + O_ * .14).T)
for i, (a, b, o, f, n) in enumerate(EG):
    ha, hb = float(f(*a)[0]), float(f(*b)[0]); da, db = ha - ga[i], hb - gb[i]
    if max(da, db) > .1: M.quad('gran', V(*a, ha), V(*b, hb), V(*b, min(hb, gb[i]) - .2), V(*a, min(ha, ga[i]) - .2))
    elif outs[i] and min(da, db) < -.1: M.quad('gran', V(*a, ga[i]), V(*b, gb[i]), V(*b, hb - .1), V(*a, ha - .1))
# ── 면·간판·건물 ──
def face(m, a, b, y0, y1, off=.12, uv=None, col=None):  # a→b: 바깥에서 볼 때 왼쪽→오른쪽
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); o = np.array((-u[1], u[0])) * off; a, b = a + o, b + o; M.quad(m, V(*a, y0), V(*b, y0), V(*b, y1), V(*a, y1), uv=uv, col=col)
suv = lambda k: ((UV[k][0], UV[k][3]), (UV[k][2], UV[k][3]), (UV[k][2], UV[k][1]), (UV[k][0], UV[k][1]))
def sides(g, tol=.4):                                   # 벽: (왼쪽 끝, 오른쪽 끝, 바깥 법선, 길이 m)
    g = Polygon(g.exterior).simplify(tol); out = []
    for a, b, o in edge(g, 1e9): out.append((a, b, o, np.hypot(*(b - a)) / S) if np.dot(b - a, (o[1], -o[0])) > 0 else (b, a, o, np.hypot(*(b - a)) / S))
    return out
def side(g, d, k=0): d = np.array(d, float) / hypot(*d); return sorted(sides(g), key=lambda e: -(e[2] @ d * 8 + min(e[3], 12) * .25))[k]
def sign(e, k, y0, y1, t=.5, w=None, off=.3):           # 벽 e의 t 자리에 간판 k(높이 y0~y1 m, 바닥 기준)
    a, b, o, L = e; T = SG[k]; w = min(w or (y1 - y0) * T[3] / T[4], L * .97); u = (b - a) / (L * S); c = a + (b - a) * np.clip(t, w / 2 / L, 1 - w / 2 / L); p, q = c - u * w * S / 2, c + u * w * S / 2; h = min(g0(a + o), g0(b + o)); face('sign', p, q, h + y0 * S, h + y1 * S, off, suv(k)); M.box('paint', (X((c + o * off / 2)[0]), Z((c + o * off / 2)[1])), u, w / 2, off / 2 / S - .004, h / S + y0, h / S + y1, col='#55585c')
def blade(e, k, y0, y1, t=.5, w=None):                  # 벽에서 튀어나온 세로 간판(양면)
    a, b, o, L = e; T = SG[k]; w = w or (y1 - y0) * T[3] / T[4]; c = a + (b - a) * t + o * (w / 2 + .15) * S; h = min(g0(a + o), g0(b + o)); r = (b - a) / (L * S); M.box('paint', (X(c[0]), Z(c[1])), o, w / 2, .12, h / S + y0, h / S + y1, col='#d9dadb')
    for s in (1, -1): p, q = c - o * w / 2 * S, c + o * w / 2 * S; (p, q) = (q, p) if s * np.dot(np.array((-(q - p)[1], (q - p)[0])), r) < 0 else (p, q); face('sign', p, q, h + y0 * S, h + y1 * S, .12 * S + .03, suv(k))
def shell(g, y0, y1, m, col, roof='#9a9893', para=.9):  # 벽 + 옥상 + 난간턱
    for a, b, o, L in sides(g, .05): face(m, a, b, y0, y1 + para * S, 0, col=col)
    v, t = tris(g); P = np.stack([X(v[:, 0]), np.full(len(v), y1 / S), Z(v[:, 1])], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; P[n < 0] = P[n < 0][:, ::-1]; M.tri('wall', P.reshape(-1, 3), col=roof)
    i = g.buffer(-.35)
    if para and i.geom_type == 'Polygon' and not i.is_empty:
        for a, b, o, L in sides(i, .05): face(m, b, a, y1, y1 + para * S, 0, col=col)
        r = g.difference(i)
        for q in geoms(r, .01): v, t = tris(q); P = np.stack([X(v[:, 0]), np.full(len(v), y1 / S + para), Z(v[:, 1])], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; P[n < 0] = P[n < 0][:, ::-1]; M.tri(m, P.reshape(-1, 3), col=col)
GL = ['#6d8a99', '#7d98a5', '#5f7c8b', '#8aa2ad']
def win(a, b, h, y0, y1, x0, x1, L, col=None, m='gls'): u = (b - a) / L; face(m, a + u * x0, a + u * x1, h + y0 * S, h + y1 * S, .09, col=col or GL[int(abs(a[0] * 7 + x0 * 13 + y0 * 5)) % 4])
AWN = ['#b8423c', '#3b6fa3', '#2f8a78', '#c79a35', '#7d3a4c', '#5b6d3a']
def awning(p, q, h, y, d, col):                         # 차양
    p, q = np.array(p), np.array(q); u = (q - p) / np.hypot(*(q - p)); o = np.array((-u[1], u[0])); a, b = p + o * .1, q + o * .1; c, e = p + o * d * S, q + o * d * S; M.quad('paint', V(*c, h + (y - .75) * S), V(*e, h + (y - .75) * S), V(*b, h + y * S), V(*a, h + y * S), col=col); M.quad('paint', V(*c, h + (y - 1.05) * S), V(*e, h + (y - 1.05) * S), V(*e, h + (y - .75) * S), V(*c, h + (y - .75) * S), col=col)
def bldg(k):
    g, nf, fh, col, st = B[k]; h = min(g0(p) for p in g.exterior.coords[:-1]); top = h + (nf * fh + (.6 if nf > 1 else .3)) * S; m = dict(perf='perf').get(st, 'brick' if k in ('brick', 'red1') else 'wall'); c1 = None if m in ('perf', 'brick') else col
    shell(g, h - 2.5, top, m, c1, '#4f8f78' if k in ('sc', 'brick', 'hongs') else '#d9dadb' if k in ('sinheung', 'gold', 'eastman') else '#6f8fae' if k in ('chicken', 'blue1', 'smallb') else '#94918b')
    for i, (a, b, o, L) in enumerate(sides(g)):
        if L < (1.0 if st == 'curtain' else 2.2): continue
        street = not unary_union([v[0] for n, v in B.items() if n != k]).buffer(.6).intersects(Point((a + b) / 2 + o * 1.6))      # 옆 건물에 붙은 벽은 비워 둔다
        if not street: continue
        n = max(1, round(L / 3.4))                      # 1층 가게: 유리·셔터와 차양
        for j in range(n):
            x0, x1 = L * j / n + .15, L * (j + 1) / n - .15; r = (i * 5 + j * 3 + len(k)) % 5
            win(a, b, h, .1, 2.7, x0, x1, L, *(('#8f9396', 'paint') if r == 0 else ('#55636c', 'gls'))); p, q = a + (b - a) * x0 / L, a + (b - a) * x1 / L
            if r in (1, 2, 4) and st != 'perf' and k not in ('hotel', 'sinheung'): awning(p, q, h, 3.05, 1.2, AWN[(i * 7 + j + len(k)) % 6])
        for f in range(1, nf):
            y = f * fh
            if st == 'curtain':
                if f == 1: face('paint', a, b, h + (y - .4) * S, h + (y + .7) * S, .1, col='#4a4440')
                win(a, b, h, y + (.7 if f == 1 else 0) + .05, y + fh - .05, .1, L - .1, L, GL[(f + i) % 4])
                for j in range(1, round(L / 1.8)): c = a + (b - a) * j / round(L / 1.8); u = (b - a) / L; face('paint', c - u * .05, c + u * .05, h + y * S, h + (y + fh) * S, .13, col='#3a4a55')
            elif st in ('grid', 'hotel', 'small'):
                w, s = dict(grid=(2.0, 2.9), hotel=(1.0, 2.7), small=(1.1, 3.6))[st]; n = max(1, int((L - .8) / s)); e = (L - n * s) / 2
                for j in range(n): x = e + s * (j + .5); win(a, b, h, y + .8, y + fh - .75, x - w / 2, x + w / 2, L)
            elif st == 'shop': win(a, b, h, y + .9, y + fh - .5, .5, L - .5, L)
    for q in range(1 + (g.area > 300)):                 # 옥상 물탱크·실외기
        p = np.array(g.representative_point().coords[0]) + (q * 7, -q * 5)
        if nf > 2 and g.buffer(-3).contains(Point(p)): M.box('wall', (X(p[0]), Z(p[1])), (1, .3), 1.6, 1.3, top / S, top / S + 2.2, col='#b9bbbd')
    return h, top
HT = {k: bldg(k) for k in B}
e = side
b = lambda k: B[k][0]
sign(e(b('sinheung'), (-.8, .6)), 'chu', 3.0, 4.1); sign(e(b('sinheung'), (.1, -1)), 'chu', 3.0, 4.1); [sign(e(b('sinheung'), d), 'kyo', 7.5, 8.6) for d in ((-.8, .6), (1, .1))]; sign(e(b('sinheung'), (-.8, .6)), 'ssh', 23.4, 25.2); sign(e(b('sinheung'), (.2, -1)), 'mip', 23.4, 25.2); sign(e(b('sinheung'), (1, .1)), 'mip', 23.4, 25.2)
q = e(b('shop1'), (-.8, -.6)); [sign(q, k, 3.1, 4.4, t) for k, t in (('jm', .12), ('nal', .36), ('ter', .62), ('onr', .87))]; sign(e(b('blue1'), (-.6, -.8)), 'jang', 2.6, 3.5); q = e(b('ori'), (.8, .5)); blade(q, 'byo', 5, 11.5, .3); sign(q, 'gam', 3.2, 4.2)
q = e(b('hotel'), (-.7, -.7)); sign(q, 'hd', 28, 29.6, .5); sign(q, 'hd2', 3.6, 4.7, .55); blade(q, 'cham', 6, 11, .95); q = e(b('hotel'), (.6, -.8)); sign(q, 'lot', 4, 5.1, .85); sign(q, 'hd2', 5.4, 6.4, .5); q = e(b('hotel'), (-.7, .6)); blade(q, 'biz', 12, 26, .7); blade(q, 'sau', 5, 10, .7)
sign(e(b('chicken'), (-.8, -.5)), 'dck', 3.1, 4.4); blade(e(b('dstay'), (1, .2)), 'dst', 5, 16, .5); q = e(b('dstay'), (1, .2)); sign(q, 'mjk', 3.0, 4.2); q = e(b('gold'), (-1, .1)); sign(q, 'gold', 7.2, 8.4); q = e(b('gold'), (.9, .4)); blade(q, 'dgm', 4.5, 11, .3); blade(q, 'aeng', 4.5, 10, .8)
q = e(b('hongs'), (.9, .4)); blade(q, 'hong', 4.5, 10, .3); q = e(b('brick'), (.8, .6)); blade(q, 'game', 4, 10.2, .15); sign(q, 'jang', 3.1, 4.2, .6); sign(e(b('eastman'), (-.8, -.6)), 'east', 3.4, 4.7); sign(e(b('daejung'), (-1, 0)), 'djg', 3.2, 4.4); sign(e(b('smallb'), (.8, .6)), 'gab', 3.0, 4.2); blade(e(b('smallb'), (.8, .6)), 'hyang', 4, 8, .9)
q = e(b('daiso'), (0, 1)); sign(q, 'dai', 3.2, 5.0, .4); face('sign', q[0] + (q[1] - q[0]) * .06, q[0] + (q[1] - q[0]) * .94, HT['daiso'][0] + 24 * S, HT['daiso'][0] + 30.5 * S, .3, suv('led')); sign(e(b('sc'), (-1, .1)), 'sc', 3.3, 4.5); sign(e(b('daiso'), (-1, .1)), 'dai', 3.2, 4.8); sign(e(b('shoes'), (.8, .3)), 'shoe', 3.0, 4.3); sign(e(b('shoes'), (0, 1)), 'shoe', 3.0, 4.2); sign(e(b('red1'), (.8, .4)), 'kkw', 2.8, 4.0)
# 다이소 옆 바깥 계단
h = HT['daiso'][0]; p, q = np2((1964.6, 2719), (1964.6, 2709))
for f in range(7):
    a, c = (p, q) if f % 2 else (q, p); y = 3.9 * f + 4.2; M.quad('paint', V(*a, h + y * S), V(*c, h + (y + 3.6) * S), V(*(c + (4, 0)), h + (y + 3.6) * S), V(*(a + (4, 0)), h + y * S), col='#d9d9d6'); M.quad('paint', V(*(a + (4, 0)), h + y * S), V(*(c + (4, 0)), h + (y + 3.6) * S), V(*(c + (4, 0)), h + (y + 4.6) * S), V(*(a + (4, 0)), h + (y + 1) * S), col='#f1f1ee')
# 종로44길 함석 주차장: 기둥 위에 갈색 함석 벽을 두른 지붕
h = min(g0(p) for p in SHED.exterior.coords); y0, y1 = h + 3.0 * S, h + 6.4 * S
for a, c, o, L in sides(SHED, .05): face('corr', a, c, y0, y1, 0); face('paint', a, c, y1 - .5, y1 + .3, .15, col='#6a3526'); M.box('paint', (X(a[0]), Z(a[1])), (1, 0), .14, .14, h / S - .3, y0 / S, col='#e0a41e')
flat('corr', SHED, C(y1), 50); flat('paint', SHED, C(y0), 50, '#2a2522'); blade(side(SHED, (.7, .7)), 'park', 3.2, 6.2, .2)
# ── 지하철 출입구·지하상가 입구: 화강석 턱 + 유리 벽 + 평지붕 ──
def exitb(c, d, l, w, k, hh=3.3, roof=True):
    c = np.array(c); u = np.array(d) / hypot(*d); v = np.array((-u[1], u[0])); y = g0(c) + .02; l, w = l / S, w / S; P = lambda a, t: c + u * a * S + v * t * S; cx = (X(c[0]), Z(c[1]))
    for s in (-1, 1):
        q = P(0, s * w); M.box('gran', (X(q[0]), Z(q[1])), u, l, .18, y / S - .2, y / S + .8); M.quad('glassc', V(*P(-l, s * w), y + .8 * S), V(*P(l, s * w), y + .8 * S), V(*P(l, s * w), y + (hh - .3) * S), V(*P(-l, s * w), y + (hh - .3) * S))
        for t in np.linspace(-l, l, 4): q = P(t, s * w); M.bar('steel', V(*q, y), V(*q, y + hh * S), .07, n=4)
    q = P(-l, 0); M.box('gran', (X(q[0]), Z(q[1])), u, .18, w, y / S - .2, y / S + .8); M.quad('glassc', V(*P(-l, -w), y + .8 * S), V(*P(-l, w), y + .8 * S), V(*P(-l, w), y + (hh - .3) * S), V(*P(-l, -w), y + (hh - .3) * S)); M.box('paint', cx, u, l + .7, w + .6, y / S + hh - .15, y / S + hh + .2, col='#cfd0cc')
    M.quad('paint', V(*P(-l * .5, -w), y + .06), V(*P(l * .85, -w), y + .06), V(*P(l * .85, w), y + .06), V(*P(-l * .5, w), y + .06), col='#191b1e')      # 내려가는 계단 자리
    a, e_ = P(l + .72, -w), P(l + .72, w); r = (a, e_) if np.dot(np.array((-(e_ - a)[1], (e_ - a)[0])), u) > 0 else (e_, a); face('sign', *r, y + (hh - .45) * S, y + (hh + .35) * S, .05, suv(k))
exitb(*EX9, 'ex9'); exitb(*EXS, 'uc', 3.0); exitb(EX6[0], (-10, 13.5), *EX6[2:], 'ex6'); exitb(EX7[0], (-9, 15), *EX7[2:], 'ex7'); exitb(*EXD, 'uc', 3.0)
c = np.array(VENT[0]); M.box('gran', (X(c[0]), Z(c[1])), VENT[1], VENT[2] / S, VENT[3] / S, g0(c) / S - .2, g0(c) / S + 1.5)
def el(c):                                              # 유리 엘리베이터
    c = np.array(N(c)[0]); y = g0(c) / S; M.box('gran', (X(c[0]), Z(c[1])), (1, .5), 1.5, 1.5, y - .2, y + .8); M.box('glassc', (X(c[0]), Z(c[1])), (1, .5), 1.4, 1.4, y + .8, y + 3.6); M.box('paint', (X(c[0]), Z(c[1])), (1, .5), 1.7, 1.7, y + 3.6, y + 4.0, col='#c9cac7')
el((2102, 2826)); el((1994, 2776))
for a, l in (((2079, 2795), 5), ((2068, 2775.5), 4)): c = np.array(N(a)[0]); y = g0(c) / S; M.box('gran', (X(c[0]), Z(c[1])), (.4, 1), l / S, 3.6 / S, y - .2, y + 1.3); M.box('paint', (X(c[0]), Z(c[1])), (.4, 1), l / S - .25, 3.6 / S - .25, y + 1.25, y + 1.33, col='#34383c')      # 환기구
# ── 노점: 검은 상자 + 노란 차양(흥인지문 뒷길), 파라솔 ──
def stall(c, u, w=3.0, d=1.7, col='#d8a62a', body='#2a2a2c'):
    c = np.array(c, float); u = np.array(u, float) / hypot(*u); o = np.array((-u[1], u[0])); y = g0(c) / S; M.box('paint', (X(c[0]), Z(c[1])), u, w / 2, d / 2, y - .1, y + 2.5, col=body); f = c + o * (d / 2 * S); face('paint', c + o * d / 2 * S - u * (w / 2 - .2) * S, c + o * d / 2 * S + u * (w / 2 - .2) * S, y * S + 1.0 * S, y * S + 2.2 * S, .05, col=['#7d6a58', '#8a4a4a', '#50617a'][int(abs(c[0])) % 3]); awning(c + o * d / 2 * S - u * w / 2 * S, c + o * d / 2 * S + u * w / 2 * S, y * S, 2.6, 1.3, col)
def parasol(c, col, r=1.35):
    c = np.array(c, float); y = g0(c) / S; M.bar('steel', V(*c, y * S), V(*c, (y + 2.5) * S), .03, n=4); p = [(X(c[0]) + r * cos(t), y + 2.1, Z(c[1]) + r * sin(t)) for t in np.linspace(0, 2 * pi, 9)]; [M.tri('paint', [p[i + 1], p[i], (X(c[0]), y + 2.6, Z(c[1]))], col=col) for i in range(8)]
for a, b_, n in ((N((1921, 2873))[0], N((1903, 2895))[0], 5), (N((1979, 2791))[0], N((1969, 2806))[0], 3), (N((1949, 2838))[0], N((1939, 2851))[0], 3)):
    a, b_ = np.array(a), np.array(b_); u = b_ - a
    for i in range(n): stall(a + u * (i + .5) / n, u if np.dot((-u[1], u[0]), (1, .7)) > 0 else -u, np.hypot(*u) / n / S - .5, col=['#d8a62a', '#d8a62a', '#c98f22'][i % 3])
for i, c in enumerate(N((1988, 2734), (1986, 2726), (1985, 2716), (1983, 2709), (1916, 2882), (1962, 2812), (1992, 2784), (1953, 2703), (1951, 2709))): parasol(c, ['#3f9a8a', '#7a5aa6', '#4bb0a4', '#c8503c', '#d8c13a'][i % 5])
rw = np.array(R_40.line.coords); 
for i, t in enumerate(np.linspace(.12, .86, 11)):       # 종로40길 원단·부자재 노점
    p = np.array(R_40.line.interpolate(t, normalized=True).coords[0]) + (12.5, 0)
    if SITE_A.buffer(-1.2).contains(Point(p)) and not Polygon([loc(MK, q) for q in ((-117, -71), (109, -71), (109, 71), (-114, 71))]).contains(Point(p + (2.5, 0))): parasol(p, ['#3f9a8a', '#c8503c', '#4a78b8', '#d8c13a'][i % 4], 1.2)
for i, x in enumerate((-2352, -2330, -2309, -2247, -2226)): p = (x, float(-2843.5 + (x + 2300) * -.02)); parasol(p, ['#3f9a8a', '#d8593c', '#d8c13a'][i % 3])
# ── 나무 ── 소나무(흥인지문 둘레·호텔 앞)와 은행나무. 시야를 가리지 않게 성기게 둔다
def pine(c, h, s):
    c = np.array(c); y = g0(c) / S; r = np.random.RandomState(s); t = np.array((X(c[0]) + r.uniform(-.5, .5), y + h * .8, Z(c[1]) + r.uniform(-.5, .5))); M.bar('paint', V(*c, y * S - .3), t, .2, '#7a4f38'); [M.blob(t + (r.uniform(-1.2, 1.2) * k, dy * h * .13, r.uniform(-1.2, 1.2) * k), rr * h * .17, '#3f6638', s + i, .38) for i, (dy, k, rr) in enumerate(((-1.5, 1.3, 1.1), (0, .9, 1.25), (1.2, .3, .85)))]
def tree(c, h, s, col='#5f8a3c'): c = np.array(c); y = g0(c) / S; M.bar('paint', V(*c, y * S - .3), V(*c, (y + h * .5) * S), .18, '#6d5a48'); M.blob((X(c[0]), y + h * .62, Z(c[1])), h * .3, col, s, 1.15)
for i, p in enumerate(N((1912, 2928), (1903, 2918), (1916, 2908), (1925, 2915), (1896, 2925), (1944, 2880), (1932, 2874), (1939, 2869), (1955, 2851), (1964, 2838), (1970, 2826), (1980, 2822), (1984, 2812), (1890, 2941), (1875, 2947), (2098, 2756), (2100, 2745), (2098, 2726), (2088, 2716), (2098, 2705), (2080, 2700), (2112, 2820), (2112, 2805), (2085, 2766), (2078, 2759))): pine(p, 8.5 + (i * 37 % 5) * .6, 40 + i)
for i, p in enumerate(N((2053, 2745), (2050, 2726), (2049, 2708), (2057, 2757))): tree(p, 7.6, 90 + i, '#66843a')
for i, p in enumerate(N((2126, 2824), (2106, 2796), (2098, 2806), (2091, 2791), (2104, 2730), (2076, 2718), (2075, 2696), (2089, 2693), (2106, 2697), (2093, 2736), (2090, 2751), (2105, 2747), (2098, 2739), (2083, 2773), (2071, 2762))): c = np.array(p); M.blob(V(*c, g0(c) + .7), 1.1, ['#4f7a34', '#5f8a3c', '#7a5a3a'][i % 3], i, .7)
# ── 흥인지문 둘레 낮은 철책과 안내판 ──
q = ISG.exterior; n = int(q.length / 4.7); P = [np.array(q.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]
for a, c in zip(P, P[1:]):
    ya, yc = g0(a), g0(c); [M.bar('paint', V(*a, ya + k * S), V(*c, yc + k * S), .025, '#23262a', 3) for k in (.35, .85)]; M.bar('paint', V(*a, ya - .2), V(*a, ya + .95 * S), .035, '#23262a', 4)
c = np.array(N((2046, 2866))[0]); u = np.array((.3, 1.)); u /= hypot(*u); face('sign', c - u * 2.2, c + u * 2.2, g0(c) + .9, g0(c) + 2.0, 0, suv('gate')); face('sign', c + u * 2.2, c - u * 2.2, g0(c) + .9, g0(c) + 2.0, .1, suv('gate')); [M.bar('paint', V(*(c + u * s), g0(c) - .1), V(*(c + u * s), g0(c) + 1.2), .05, '#3a3730') for s in (-1.8, 1.8)]
# ── 종합시장 옥상(사용자 GLB 위에 얹는다): 주차장·정원·호텔 흰 윗동 ──
RY = lambda v: MK['y'] + v * MK['sy']; L2 = lambda a, b_: np.array(loc(MK, (a, b_))); RP = lambda x0, z0, x1, z1: Polygon([L2(x0, z0), L2(x1, z0), L2(x1, z1), L2(x0, z1)])
def slab(x0, z0, x1, z1, y, col, m='paint'): p, q, r, s = L2(x0, z0), L2(x1, z0), L2(x1, z1), L2(x0, z1); M.quad(m, V(*s, y), V(*r, y), V(*q, y), V(*p, y), col=col)
def rbox(x0, z0, x1, z1, y0, y1, col, m='wall'): c = L2((x0 + x1) / 2, (z0 + z1) / 2); k = MK['s'] / S; M.box(m, (X(c[0]), Z(c[1])), L2(1, 0) - L2(0, 0), (x1 - x0) / 2 * k, (z1 - z0) / 2 * k, y0 / S, y1 / S, col=col)
for x0, x1, col in ((-66.5, -13, '#a59a8d'), (9, 66.5, '#c6c5c0')):
    y = RY(31) + .4; slab(x0, 19.5, x1, 69.5, y, col)
    for z0, z1 in ((20.5, 26), (33, 38.5), (38.5, 44), (51, 56.5), (56.5, 62), (64, 69)):
        slab(x0 + 5, z1 - .12, x1 - 5, z1 + .12, y + .06, '#f2f2f0'); [slab(x - .1, z0, x + .1, z1, y + .06, '#f2f2f0') for x in np.arange(x0 + 5, x1 - 4.8, 2.9)]
    rbox(x1 - 9, 45, x1 - 1.5, 51, RY(31), RY(33.6), '#d6d5cf'); rbox(x0 + 1, 27, x0 + 6, 33, RY(31), RY(32.8), '#bfc1c2')
cars = [(-58, 23, '#e9e9ea'), (-52, 23, '#2b2d31'), (-40, 36, '#d8d9da'), (-29, 41, '#3a4a66'), (18, 23, '#ececec'), (27, 23, '#8e9296'), (36, 54, '#232529'), (45, 59, '#f0f0f0'), (51, 23, '#b03a34'), (24, 66, '#d9dadb')]
for a, z_, col in cars: rbox(a - .9, z_ - 2, a + .9, z_ + 2, RY(31) + .5, RY(31) + 1.4, col, 'paint'); rbox(a - .75, z_ - 1.1, a + .75, z_ + 1.1, RY(31) + 1.4, RY(31) + 2.3, '#2b3238', 'paint')
y = RY(36) + .5; slab(-13, -69, 64, -24, y, '#bcbab3'); slab(-4, -65, 30, -30, y + .08, '#6a5548'); slab(-4, -68, 30, -64, y + .2, '#5f8a3c'); slab(-4, -31, 30, -27, y + .2, '#5f8a3c'); rbox(33, -69, 40, -30, RY(36), RY(38.2), '#d6d5cf'); slab(43, -66, 62, -48, y + .15, '#6b8f45')
rbox(66.5, -45.9, 86.5, 26.5, RY(0), RY(34), '#e4e1d8'); y = RY(34) + .4; slab(67.5, -8, 77, 68, y, '#7d9a4a'); slab(67.5, -45, 77, -8, y, '#8b8e90'); slab(77.5, -45.5, 86, 26, y + .02, '#f1efe8')
for z_ in np.arange(-42, -9, 4.2): rbox(69, z_, 75.5, z_ + 2.8, RY(34), RY(35), '#6d7174', 'paint')
for z_ in np.arange(-44.5, 24, 4.4):                    # 어두운 곡면 위로 보이는 맨 위층 창
    a, c = L2(86.5, z_ + 3.2), L2(86.5, z_ + .8); face('gls', a, c, RY(28.8), RY(32.6), .08, col='#33404a')
a, c = L2(90, -45.92), L2(66.5, -45.92); [face('gls', a + (c - a) * t0, a + (c - a) * (t0 + .13), RY(30.6), RY(33.2), .1, col='#33404a') for t0 in np.arange(.04, .85, .19)]
# ── 호텔 어두운 화강석 곡면: 사용자 GLB의 매끈한 면 위에 실제처럼 돌 띠·기둥·큰 창을 입힌다 ──
CV = [(66.2, -70), (88, -70), (92.2, -69.7), (96, -68.9), (100.2, -66.9), (103.6, -63.9), (105.5, -61), (107.2, -56.2), (108.2, -48.1), (108.8, -32.8), (108.9, -21.6), (108.7, -10.6), (108.3, -3.4), (107.6, 7.1), (106.9, 14), (105.6, 24.1), (104, 34)]
CL = LineString([L2(*p) for p in CV]); nb = round(CL.length / 7.4); Q = [np.array(CL.interpolate(i / nb, normalized=True).coords[0]) for i in range(nb + 1)]
for i, (p, q) in enumerate(zip(Q, Q[1:])):              # Q는 북쪽 → 동쪽 → 남쪽: 바깥에서 보면 오른쪽이 앞 점
    a, c = q, p; T = RY(29.9) if CL.project(Point((p + q) / 2)) < CL.project(Point(L2(90, -70))) else RY(27.9); u = lambda t: a + (c - a) * t
    A_, C_ = u(-.04), u(1.04); face('wall', A_, C_, RY(5), RY(26.4), .5, col='#7a7d81'); face('gls', A_, C_, RY(26.4), T, .5, col='#4b5862'); face('gls', A_, C_, RY(.1), RY(5), .45, col='#4a565e'); face('wall', u(0), u(.16), RY(-1), RY(5), .7, col='#85888b')
    for y0 in (6.0, 12.9, 19.8): face('gls', u(.16), u(.86), RY(y0), RY(y0 + 5.4), .62, col=['#5f717e', '#6b7f8c', '#566874'][(i + int(y0)) % 3]); face('paint', u(.16), u(.86), RY(y0 + 1.9), RY(y0 + 2.2), .66, col='#3b444b'); face('paint', u(.5), u(.53), RY(y0), RY(y0 + 5.4), .66, col='#3b444b')
# ── 부지 모서리와 보도 사이의 틈을 메운다 ──
_car = unary_union([r.car(.2) for r in ROADS])
for g in AREAS:
    q = g.exterior.simplify(4); c = np.array(q.coords)[:-1]
    for i in range(len(c)):
        a, b_ = c[i - 1] - c[i], c[(i + 1) % len(c)] - c[i]
        if np.dot(a, b_) / np.hypot(*a) / np.hypot(*b_) > -.8:
            for k in geoms(Point(c[i]).buffer(13).difference(_car).difference(SITE), .03): k.intersects(g.buffer(.3)) and flat('pvg', k, lambda x, z: OUT(x, z) - .1, 5)
M.write(sys.argv[1] + '/danji.glb')
