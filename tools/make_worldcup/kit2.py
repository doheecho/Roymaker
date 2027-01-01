# 시설 모델이 같이 쓰는 재질과 작은 물건
from mk import *
_z = np.linspace(0, 1, 256)
def ribs(c, n, z=256, a=.16): im = np.array(noise(c, 2, z), float); x = np.arange(z) * n / z % 1; im *= (1 - a * (x < .14) + .05 * (x > .8))[None, :, None]; return Image.fromarray(np.uint8(np.clip(im, 0, 255)))
def std():
    tx('metal', ribs('#c3ced6', 8), (4, 4), rough=.6); tx('metalw', ribs('#e9ecec', 8), (4, 4), rough=.6); tx('roofc', noise('#d6d0c2', 6), (6, 6)); tx('timber', pavers(['#a07c55', '#94714b', '#ab875f'], '#6a5138', 1, 14, a=7), (3, 2.1)); tx('stone', pavers(['#a9a69b', '#9f9c91', '#b3b0a5'], '#84817a', 4, 6, brick=True, a=7), (4, 3)); tx('facade', pavers(['#d9dad7', '#d3d4d1'], '#b3b5b2', 3, 2, a=2), (6, 4))
    im = Image.new('RGB', (128, 128), '#20304a'); d = ImageDraw.Draw(im); [d.line((i * 16, 0, i * 16, 127), fill='#49607f') for i in range(8)]; [d.line((0, i * 32, 127, i * 32), fill='#8fa0b5', width=2) for i in range(4)]; tx('solar', im, (4, 4), rough=.35)
    im = Image.new('RGB', (256, 256), '#6b7d87'); d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4): k = rq.uniform(.8, 1.15); d.rectangle((i * 64 + 4, j * 64 + 4, i * 64 + 60, j * 64 + 60), fill=tuple(int(v * k) for v in (62, 80, 92)))
    tx('win', im, (6, 6), rough=.3)
    im = Image.new('RGBA', (64, 64), (225, 232, 232, 0)); d = ImageDraw.Draw(im); [(d.line((i * 16 + 8, 0, i * 16 + 8, 63), fill=(225, 232, 232, 255), width=2), d.line((0, i * 16 + 8, 63, i * 16 + 8), fill=(225, 232, 232, 255), width=2)) for i in range(4)]; b = io.BytesIO(); im.save(b, 'PNG'); TEX['net'] = (b.getvalue(), (1.2, 1.2)); PROP['net'] = dict(png=True, alpha='BLEND', op=.5)
    PROP['railg'] = dict(alpha='BLEND', op=.38, rough=.3); PROP['tent'] = dict(two=True, glow=.18, rough=.8); PROP['line'] = dict(rough=.9)
std()
xz = lambda px, py: (X(D(px, py)[0]), Z(D(px, py)[1]))
gy = lambda px, py: Y(gh(*D(px, py)))
def pt(px, py, h=0): x, z = xz(px, py); return (x, gy(px, py) + h, z)
def rail2(pts, h=1.1, glass=True, col='#c3c8ca', y=None):        # 난간: (x, z) 또는 (x, y, z) 모델 점
    for a, b in zip(pts, pts[1:]):
        if glass: both('railg', a, b, (b[0], b[1] + h, b[2]), (a[0], a[1] + h, a[2]), '#a9bcc4')
        else: [bar((a[0], a[1] + h * k, a[2]), (b[0], b[1] + h * k, b[2]), .04, col, n=3) for k in (.35, .65)]
        bar((a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), .08, col)
        n = max(1, round(dist(a, b) / 2.4)); [bar(tuple(a[k] + (b[k] - a[k]) * i / n for k in range(3)), tuple(a[k] + (b[k] - a[k]) * i / n + (h if k == 1 else 0) for k in range(3)), .06, col) for i in range(n)]
def fence(pts, h, col='#4d6b5a', post=5):                        # 그물 울타리(px 점)
    P_ = [pt(*p) for p in pts]
    for a, b in zip(P_, P_[1:]):
        both('net', a, b, (b[0], b[1] + h, b[2]), (a[0], a[1] + h, a[2])); n = max(1, round(dist(a, b) / post)); [bar(tuple(a[k] + (b[k] - a[k]) * i / n for k in range(3)), tuple(a[k] + (b[k] - a[k]) * i / n + (h if k == 1 else 0) for k in range(3)), .1, col) for i in range(n + 1)]; bar((a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), .08, col)
def qpx(g): g = shapely.geometry.polygon.orient(g); return [PX(*p) for p in list(g.exterior.coords)[:-1]]
def strip(a, b, w=.12, h=.05, col='#f2f4f0'):                    # 바닥 선(px)
    P1, P2 = np.array(xz(*a)), np.array(xz(*b)); d = P2 - P1; l = np.hypot(*d)
    if l < .05: return
    n = np.array((-d[1], d[0])) / l * w / 2; k = max(1, ceil(l / 14)); Q = [P1 + d * i / k for i in range(k + 1)]; yy = [Y(gh(q[0] * S + OX, q[1] * S + OZ)) + h for q in Q]
    for (p, y0), (q, y1) in zip(zip(Q, yy), list(zip(Q, yy))[1:]): quad('line', (p[0] + n[0], y0, p[1] + n[1]), (q[0] + n[0], y1, q[1] + n[1]), (q[0] - n[0], y1, q[1] - n[1]), (p[0] - n[0], y0, p[1] - n[1]), col)
def bench(px, py, ang=0, l=1.8): f = fr(px, py, ang); box_('timber', f, -l / 2, l / 2, -.22, .22, .38, .46); [box_('paint', f, a - .05, a + .05, -.2, .2, 0, .38, '#6c7174', 'nsew') for a in (-l / 2 + .2, l / 2 - .2)]
def hall(px, py, ang, w, l, h, wall='facade', roof='metal', wc='#ffffff', rc='#ffffff', gable=0, win=True, rise=None):     # 네모 건물(w 동서, l 남북)
    f = fr(px, py, ang, -.1); lo = min(Y(gh((f(a, b, 0)[0]) * S + OX, f(a, b, 0)[2] * S + OZ)) for a in (-w / 2, w / 2) for b in (-l / 2, l / 2)); f.y = min(f.y, lo); box_(wall, f, -w / 2, w / 2, -l / 2, l / 2, -.5, h, wc, 'nsew')
    if gable:
        for s in (-1, 1): q = (f(0, l / 2 + .4, h + gable), f(s * (w / 2 + .4), l / 2 + .4, h - .1), f(s * (w / 2 + .4), -l / 2 - .4, h - .1), f(0, -l / 2 - .4, h + gable)); quad(roof, *(q if s < 0 else q[::-1]), rc); quad(roof, *(q[::-1] if s < 0 else q), rc)
        tri(wall, f(-w / 2, l / 2, h), f(w / 2, l / 2, h), f(0, l / 2, h + gable), wc); tri(wall, f(w / 2, -l / 2, h), f(-w / 2, -l / 2, h), f(0, -l / 2, h + gable), wc)
    else: box_('paint', f, -w / 2 - .15, w / 2 + .15, -l / 2 - .15, l / 2 + .15, h - .3, h + .35, '#c9cccb', 'nsew'); quad(roof, f(-w / 2 - .15, l / 2 + .15, h + .3), f(w / 2 + .15, l / 2 + .15, h + .3), f(w / 2 + .15, -l / 2 - .15, h + .3), f(-w / 2 - .15, -l / 2 - .15, h + .3), rc)
    if win: box_('win', f, -w / 2 - .04, w / 2 + .04, -l / 2 - .04, l / 2 + .04, 1.0, min(h - .8, 3.2), '#ffffff', 'nsew')
    return f
