# 중앙차로 정류장(models/asset_중앙차로정류장.glb): python3 busstop.py 출력폴더 — 앞(+Z)이 버스 차로, 뒤가 일반 차로. 길이 16·폭 2.6(게임에서 1.5배)
import sys; sys.argv = [sys.argv[0], sys.argv[1], 'none']
import os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex, io
from PIL import Image, ImageDraw
t, _ = btex.textures(); TX.update({k: t[k] for k in ('paver2', 'glrail', 'canopy', 'curb')}); MASK.add('glrail')
q = Image.new('RGB', (256, 384), '#20262c'); g = ImageDraw.Draw(q); g.rectangle((10, 10, 246, 70), fill='#2f62c0'); [g.rectangle((14, 84 + i * 36, 74, 108 + i * 36), fill=c) for i, c in enumerate(('#2f62c0', '#3a9a4a', '#2f62c0', '#d84a3a', '#3a9a4a', '#2f62c0', '#3a9a4a'))]; [g.rectangle((86, 90 + i * 36, 190 + (i * 37) % 50, 102 + i * 36), fill='#c8ced4') for i in range(7)]; u = io.BytesIO(); q.save(u, 'WEBP', quality=85); TX['midmap'] = u.getvalue(), [1, 1]
q = Image.new('RGB', (128, 32), '#14181a'); g = ImageDraw.Draw(q); [g.rectangle((6 + i * 15, 9, 15 + i * 15, 22), fill=('#f0a030' if i % 3 else '#58d06a')) for i in range(8)]; u = io.BytesIO(); q.save(u, 'WEBP', quality=90); TX['midled'] = u.getvalue(), [1, 1]
f = Fr(0, 0, 0); f.o = (0, 0); L, W = 8.0, 1.3; h = .2; DK, ST = '#2e3338', '#8d959b'
box3('curb', f, -L, L, -W, W, -1.6, h, None, 'nsew'); quad('paver2', f(-L, W, h), f(L, W, h), f(L, -W, h), f(-L, -W, h)); box3('paint', f, -L + .2, L - .2, W - .55, W - .25, h, h + .012, '#e6b820', 't')      # 노란 점자블록
for s in (-1, 1): box3('paint', f, s * L - (.35 if s > 0 else 0), s * L + (0 if s > 0 else .35), -W, W, h, h + .9, '#e8b020', 'nsewt'); box3('paint', f, s * L - (.36 if s > 0 else -.0), s * L + (.0 if s > 0 else .36), -W - .01, W + .01, h + .3, h + .55, '#24282c', 'nsew')      # 끝 보호턱
for a in np.arange(-L + .6, L - .8, 1.45): box3('glrail', f, a, a + 1.4, -W + .1, -W + .12, h, h + 1.15, None, 'ns')      # 일반 차로 쪽 울타리
H = 2.75
for a in (-5.2, -1.75, 1.75, 5.2): box3('paint', f, a - .07, a + .07, -.95, -.8, h, h + H, DK, 'nsew'); bar('paint', f(a, -.88, h + H - .25), f(a, 1.0, h + H + .12), .1, DK)
box3('paint', f, -5.9, 5.9, -1.05, -.75, h + H - .1, h + H + .1, DK, 'nsewtb'); q = [f(-6, 1.15, h + H + .22), f(6, 1.15, h + H + .22), f(6, -1.15, h + H + .06), f(-6, -1.15, h + H + .06)]; quad('canopy', *q); quad('canopy', *q[::-1]); [bar('paint', a, b, .09, ST) for a, b in zip(q, q[1:] + q[:1])]
for a in (-5.1, -1.65, 1.85): box3('glrail', f, a, a + 3.25, -.88, -.86, h + .35, h + 2.2, None, 'ns')
for a in (-3.5, 3.4): box3('paint', f, a - 1.3, a + 1.3, -.6, -.2, h + .42, h + .48, '#9a6a42', 'nsewtb'); [box3('paint', f, a + b - .05, a + b + .05, -.55, -.25, h, h + .42, DK, 'nsew') for b in (-1.1, 1.1)]
def pan(m, a0, a1, b, y0, y1, back=True): quad(m, f(a0, b, y0), f(a1, b, y0), f(a1, b, y1), f(a0, b, y1), ((0, 1), (1, 1), (1, 0), (0, 0))); back and quad(m, f(a1, b - .1, y0), f(a0, b - .1, y0), f(a0, b - .1, y1), f(a1, b - .1, y1), ((0, 1), (1, 1), (1, 0), (0, 0)))
box3('paint', f, -.75, .75, -.84, -.74, h + .5, h + 2.3, DK, 'nsewt'); pan('midmap', -.68, .68, -.73, h + .58, h + 2.22, False); box3('paint', f, -.95, .95, .3, .42, h + 2.28, h + 2.72, '#14181a', 'nsewtb'); pan('midled', -.9, .9, .43, h + 2.31, h + 2.69, False); quad('midled', f(.9, .29, h + 2.31), f(-.9, .29, h + 2.31), f(-.9, .29, h + 2.69), f(.9, .29, h + 2.69), ((0, 1), (1, 1), (1, 0), (0, 0)))
c0 = f(6.9, .7, 0); cyl('paint', c0[0], c0[2], h, h + 2.9, .05, n=8, col=DK); box3('paint', f, 6.55, 7.25, .66, .74, h + 1.5, h + 2.75, '#2f62c0', 'nsewt'); cyl('paint', c0[0], c0[2], h + 2.8, h + 3.3, .3, n=14, col='#2f62c0'); pan('midmap', 6.6, 7.2, .75, h + 1.55, h + 2.45, False)
save(os.path.join(sys.argv[1], 'midstop.glb'), 'MidRoadBusStop')
