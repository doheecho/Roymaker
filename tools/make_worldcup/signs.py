# 이름판: 실제로 있는 시설 이름만(회사 로고는 넣지 않는다)
from stadium import *
import park as PK_
M_.clear(); TEX.clear(); PROP.clear(); PROP['paint'] = {}
FN = lambda z, lat=False: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', z)
def sign(k, lines, bg, w, h, ppm=64, op=True):                        # lines: [(글, 크기 비율, 세로 자리, 색)]
    im = Image.new('RGBA', (round(w * ppm), round(h * ppm)), bg if bg else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for s, z, cy, c in lines:
        f = FN(int(h * ppm * z)); b = d.textbbox((0, 0), s, font=f); lim = im.width * .94
        if b[2] - b[0] > lim: f = FN(int(h * ppm * z * lim / (b[2] - b[0]))); b = d.textbbox((0, 0), s, font=f)
        d.text((im.width / 2 - (b[0] + b[2]) / 2, im.height * cy - (b[1] + b[3]) / 2), s, font=f, fill=c)
    b = io.BytesIO()
    if bg: im.convert('RGB').save(b, 'WEBP', quality=90)
    else: im.save(b, 'PNG')
    TEX[k] = (b.getvalue(), (1, 1)); PROP[k] = {} if bg else dict(png=True, alpha='MASK')
def put_(k, f, w, h, y): quad(k, f(-w / 2, 0, y), f(w / 2, 0, y), f(w / 2, 0, y + h), f(-w / 2, 0, y + h), '#ffffff', ((0, 1), (1, 1), (1, 0), (0, 0)))
sign('swcs', [('SEOUL WORLD CUP STADIUM', .42, .36, '#f3f4f3'), ('서울월드컵경기장', .26, .76, '#dfe3e5')], '#6f777d', 30, 4.2, 34)
o0 = WO + .4
for t in (pi / 2, -pi / 2, 0, pi):                                     # 바깥벽 네 방향
    u, v = pol(44 + o0, 69 + o0, expn(o0), t); x, _, z = P(u, v, 0); put_('swcs', Fr(x, z, t + AL - pi / 2, YD), 30, 4.2, 5.2); box_('paint', Fr(x, z, t + AL - pi / 2, YD), -15.2, 15.2, -.5, -.03, 5.0, 9.6, '#565d62')
Fq = lambda px, py, a: fr(px, py, a)
sign('park', [('평화의공원', .5, .32, '#3b3a36'), ('Peace Park', .2, .74, '#5d5b55')], '#e3dfd4', 3, 1.5, 128)
for px, py in ((1133.5, 1009.5), (1149.5, 1018.5)):
    f = Fq(px, py, .95)
    for s in (1, -1): g = lambda a, b, y, s=s, f=f: f(a * s, .57 * s + b, y); put_('park', g, 3, 1.5, 3.0)
sign('dream', [('서울에너지드림센터', .4, .3, '#4b555c'), ('Seoul Energy Dream Center', .26, .75, '#4b555c')], None, 16, 2.4, 50)
def dc(i):
    a, b = PK_.OUT[i] * .97 + PK_.c0 * .03, PK_.OUT[(i + 1) % 8] * .97 + PK_.c0 * .03; m = (a + b) / 2; n = m - PK_.c0; n = n / np.hypot(*n); y = min(PK_.HI[i], PK_.HI[(i + 1) % 8]); return Fr(*(m + n * .35), atan2(n[1], n[0]) - pi / 2, y)
sign('market', [('농수산물시장', .6, .5, '#f4f7f6')], '#2f6f52', 16, 2.6, 40)
x, z = xz_ = (PK_.xz(1450, 894.6)); f = Fr(x, z, pi, PK_.yb); put_('market', lambda a, b, y: f(a, b + .2, y), 16, 2.6, 4.9); x, z = PK_.xz(1421.3, 940); f = Fr(x, z, pi / 2, PK_.yb); put_('market', lambda a, b, y: f(a, b + .2, y), 16, 2.6, 4.9)
for i in (3, 0): put_('dream', (lambda a, b, y, f=dc(i): f(a, b + .35, y)), 10, 1.5, -1.95)
sign('star', [('별자리광장', .5, .5, '#3b3a36')], '#e3dfd4', 1.6, .5, 160); sign('uni', [('유니세프광장', .5, .5, '#3b3a36')], '#e3dfd4', 1.6, .5, 160); sign('pond', [('난지연못', .5, .5, '#3b3a36')], '#e3dfd4', 1.6, .5, 160)
for k, px, py, a in (('star', 1106, 1068, .9), ('uni', 1258, 1021, 0), ('pond', 1212, 1068, 0)):
    f = Fq(px, py, a); box_('paint', f, -.85, .85, -.1, .1, .75, 1.35, '#8a6a4a'); [box_('paint', f, s - .06, s + .06, -.06, .06, 0, .75, '#6b5238', 'nsew') for s in (-.6, .6)]; put_(k, lambda a_, b, y, f=f: f(a_, .11, y), 1.6, .5, .8); put_(k, lambda a_, b, y, f=f: f(-a_, -.11, y), 1.6, .5, .8)
if __name__ == '__main__': print(save(HERE + '/build/signs.glb', '월드컵경기장_이름판'))
