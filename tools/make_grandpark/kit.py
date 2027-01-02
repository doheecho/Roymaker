# 건물 모듈이 함께 쓰는 도구: 간판 글자, 난간, 가로등, 벤치, 사람 동상 …
from ground import *
import mesh as MM
from mesh import Mesh, MAT, hroof, proof, VF, Image, ImageDraw, ImageFont, ImageFilter
YB = lambda n: bh[n] / S
YG = lambda x, z: hh(x, z) / S
G_ = Mesh(); SIGNAME = {}                               # 간판 모음, 편집기에 보일 이름
SA = {}
def word(k, s, fg, font='noto-sans-kr-900.ttf', px=200, name=None, sp=0, line=None, bg=None, pad_=.25, w=None, sub=None):   # 글자 그림. bg가 없으면 글자만(투명)
    def f():
        F = ImageFont.truetype(VF + font, px); rows = s.split('\n'); ims = []
        for t in rows:
            W_ = int(sum(F.getlength(c) + sp for c in t)) + px; im = Image.new('L', (W_, px * 2), 0); d = ImageDraw.Draw(im); x = px // 4
            for c in t: d.text((x, px // 3), c, font=F, fill=255, stroke_width=line or 0); x += F.getlength(c) + sp
            ims.append(im.crop((0, im.getbbox()[1], W_, im.getbbox()[3])).crop(im.crop((0, im.getbbox()[1], W_, im.getbbox()[3])).getbbox()))
        W_ = max(i.width for i in ims); H_ = sum(i.height for i in ims) + int(px * .3) * (len(ims) - 1); a = Image.new('L', (W_, H_), 0); y = 0
        for i in ims: a.paste(i, ((W_ - i.width) // 2, y)); y += i.height + int(px * .3)
        p = int(px * pad_) if bg else 8; o = Image.new('RGBA' if not bg else 'RGB', (a.width + 2 * p, a.height + 2 * p), (fg + (0,)) if not bg else bg); o.paste(Image.new('RGB', a.size, fg), (p, p), a) if bg else o.paste(Image.merge('RGBA', [Image.new('L', a.size, v) for v in fg] + [a]), (p, p)); m = max(o.size); return o.resize((o.width * 1024 // m, o.height * 1024 // m), 3) if m > 1024 else o
    q = f(); SA[k] = q.width / q.height; MAT[k] = (f, 1, '#ffffff', .6, 0, 1, 'MASK') if not bg else (f, 1, '#ffffff', .6, 0, 1); SIGNAME[k] = name or s.replace('\n', ' ')
def put_sign(k, c, yaw, h=None, w=None): h = h or w / SA[k]; G_.sign(k, c, h * SA[k], h, yaw)
def rail(M, pts, yf, h=1.1, col='#a33a2c', step=2.2, mid=2, r=.045, closed=False):
    l = LineString(pts + pts[:1] if closed else pts); n = max(1, round(l.length / step)); p = [l.interpolate(i * l.length / n).coords[0] for i in range(n + 1)]; yv = lambda q: yf(*q) if callable(yf) else yf
    for q in p: M.box('paint', q, .1, .1, yv(q) - .1, yv(q) + h, 0, col)
    for a, b in zip(p, p[1:]):
        for j in range(1, mid + 1): M.bar('paint', (a[0], yv(a) + h * j / mid, a[1]), (b[0], yv(b) + h * j / mid, b[1]), r, col, 4)
def fence(M, pts, yf, h=1.8, m='fence', closed=False, col='#4d6b48', step=3.):
    l = LineString(pts + pts[:1] if closed else pts); n = max(1, round(l.length / step)); p = [l.interpolate(i * l.length / n).coords[0] for i in range(n + 1)]
    for q in p: M.box('paint', q, .09, .09, yf(*q) - .1, yf(*q) + h + .08, 0, col)
    M.wall(m, p, lambda x, z: yf(x, z), lambda x, z: yf(x, z) + h, sz=h)
def lamp(M, x, z, h=4.6, col='#2f3436', y=None): y = YG(x, z) if y is None else y; M.cyl('paint', (x, z), .07, y, y + h, 6, .05, col, cap=False); M.cyl('paint', (x, z), .34, y + h - .05, y + h + .12, 8, .1, '#3a4043'); M.ico((x, y + h - .28, z), (.22, .26, .22), '#f6f0dc', 1, m='paint', shade=False)
def bench(M, x, z, deg, y=None): y = YG(x, z) if y is None else y; M.box('wood', (x, z), 1.8, .5, y + .4, y + .47, deg); a = radians(deg); [M.box('paint', (x + cos(a) * k, z + sin(a) * k), .1, .45, y - .05, y + .4, deg, '#4a4e50') for k in (-.7, .7)]
def statue(M, x, z, deg, base=1.8, h=2.6, col='#5b5348', y=None):        # 동상: 단순한 사람 모양
    y = YG(x, z) if y is None else y; M.box('gran', (x, z), 3.2, 3.2, y - .2, y + .3, deg); M.box('gran', (x, z), 1.5, 1.5, y + .3, y + .3 + base, deg); t = y + .3 + base; k = h / 2.6; M.cyl('paint', (x, z), .42 * k, t, t + 1.25 * k, 8, .3 * k, col); M.cyl('paint', (x, z), .36 * k, t + 1.2 * k, t + 2.05 * k, 8, .3 * k, col); M.ico((x, t + 2.35 * k, z), (.2 * k, .25 * k, .2 * k), col, 3, m='paint'); a = radians(deg); [M.bar('paint', (x + cos(a) * .36 * k * s, t + 1.95 * k, z + sin(a) * .36 * k * s), (x + cos(a) * .52 * k * s, t + 1.05 * k, z + sin(a) * .52 * k * s), .1 * k, col) for s in (1, -1)]
def parasol(M, x, z, col, y=None, r=1.5, h=2.5): y = YG(x, z) if y is None else y; M.cyl('paint', (x, z), .04, y, y + h, 5, col='#d8d8d4', cap=False); M.cyl('paint', (x, z), r, y + h - .1, y + h + .5, 8, .02, col, cap=False, sm=False); M.cyl('paint', (x, z), .5, y + .7, y + .76, 8, col='#e8e4da'); [M.box('paint', (x + .85 * cos(t), z + .85 * sin(t)), .4, .4, y, y + .45, 0, '#c9a05a') for t in (0, 2.1, 4.2)]
def steps(M, a, b, w, ya, yb_, n, m='gran'):            # a(높은 쪽)에서 b(낮은 쪽)으로 내려가는 계단
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); l = np.hypot(*(b - a)) / n; deg = degrees(atan2(u[1], u[0]))
    for i in range(n): M.box(m, a + u * l * (i + .5), l + .02, w, yb_ - .5, ya + (yb_ - ya) * i / n, deg)
def facing(a, b):                                       # 변 a→b 의 바깥 법선이 보는 방향(yaw): 시계방향 윤곽 기준 왼쪽
    d = np.array(b, float) - np.array(a, float); o = np.array((d[1], -d[0])) / np.hypot(*d); return degrees(atan2(o[0], o[1])), o
def outward(g, a, b): y, o = facing(a, b); m = (np.array(a) + np.array(b)) / 2 + o * .3; return (y, o) if not g.contains(Point(*m)) else (y + 180, -o)
def band(M, m, g, y0, y1, d=.05, col=None): M.prism(m, None, g.buffer(d, join_style=2), y0, y1, col)
def cap(M, g, y, d=.35, h=.5, col='#8d9094', m='paint'): M.prism(m, None, g.buffer(d, join_style=2), y - h * .6, y + h * .4, col); r = g.buffer(d, join_style=2).difference(g.buffer(-.3, join_style=2)); M.poly(m, r, y + h * .4, True, col); M.poly(m, r, y - h * .6, False, col)
