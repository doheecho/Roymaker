# 모양 도구: ../make_lottetower/kit.py(재질별로 모아 GLB로 저장) 위에 입체 창·벽·계단을 더한다
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_h, '../make_lottetower')); sys.path.insert(0, _h)
os.environ.setdefault('FONT_DIR', '/home/claude/nm/node_modules/@fontsource')
from kit import *; import kit
from PIL import ImageFont
def fin(path, root, o=(0, 0, 0)):                            # 원점을 o로 옮겨 저장하고 비운다
    for m, s in M_.items(): s[0][:] = [p - np.array(o, np.float32) for p in s[0]]
    n = sum(len(i) for s in M_.values() for i in s[4]) // 3; save(path, root); M_.clear(); return n
def brick(cols, joint, z=512, nx=8, ny=24, a=4): return pavers(cols, joint, nx, ny, z, True, a, jw=1)
def panel(base, line, nx, ny, zx=512, zy=512, var=.03, a=2.5, lw=2, off=0):
    im = Image.new('RGB', (zx, zy), base); d = ImageDraw.Draw(im); w, h = zx / nx, zy / ny; c0 = rgb(base)
    for j in range(ny):
        for i in range(-1, nx + 1): o = off * w * (j % 2); c = c0 * RND.uniform(1 - var, 1 + var); d.rectangle((i * w + o, j * h, (i + 1) * w + o - 1, (j + 1) * h - 1), fill=tuple(int(min(255, v)) for v in c), outline=line, width=lw)
    return grain(im, a)
def cwall(nx, ny, cells, line, z=512, lw=6, sp=None, a=2, var=.1):    # 커튼월: nx × ny 칸(한 칸 = 한 층의 유리)
    im = Image.new('RGB', (z, z), line); d = ImageDraw.Draw(im); w, h = z / nx, z / ny
    for j in range(ny):
        for i in range(nx):
            c = rgb(str(RND.choice(cells))) * RND.uniform(1 - var, 1 + var); x, y = i * w + lw / 2, j * h + lw / 2
            for k in range(int(h - lw) + 1): q = c * (1.12 - .24 * k / h); d.line((x, y + k, x + w - lw, y + k), fill=tuple(int(min(255, v)) for v in q))
            if sp: d.rectangle((x, y + h * (1 - sp[0]), x + w - lw, y + h - lw), fill=sp[1])
    return grain(im, a)
def ivy():
    im = Image.new('RGB', (256, 256), '#37502a'); d = ImageDraw.Draw(im)
    for _ in range(2600): x, y, r = RND.uniform(0, 256), RND.uniform(0, 256), RND.uniform(3, 7); c = ['#4c6b34', '#3d5a2b', '#5b7c3d', '#2f4722', '#678845'][int(RND.integers(0, 5))]; [d.ellipse((x + ax - r, y + ay - r * .8, x + ax + r, y + ay + r * .8), fill=c) for ax in (-256, 0, 256) for ay in (-256, 0, 256) if -8 < x + ax < 264 and -8 < y + ay < 264]
    return im
def leafy(base, cols, z=512, n=5200, r0=2, r1=5):
    im = Image.new('RGB', (z, z), base); d = ImageDraw.Draw(im)
    for _ in range(n): x, y, r = RND.uniform(0, z), RND.uniform(0, z), RND.uniform(r0, r1); c = str(RND.choice(cols)); [d.ellipse((x + ax - r, y + ay - r, x + ax + r, y + ay + r), fill=c) for ax in (-z, 0, z) for ay in (-z, 0, z) if -8 < x + ax < z + 8 and -8 < y + ay < z + 8]
    return im.filter(ImageFilter.GaussianBlur(.8))
def mats():
    tx('brick_b', brick(['#8a5847', '#7f4f40', '#935f4c', '#865343', '#7a4a3c'], '#6b4a3e'), (2., 2.)); tx('brick_r', brick(['#a5523c', '#9b4a36', '#ae5a43', '#a04e39'], '#8a5c4c'), (2., 2.)); tx('brick_d', brick(['#6b2f2a', '#743530', '#612a26', '#7c3b33'], '#4d2a26'), (2., 2.))
    tx('brick_p', brick(['#a9705c', '#a06754', '#b17965', '#9a6250'], '#8d6658'), (2., 2.))
    tx('stone_b', panel('#cfc6b8', '#aba293', 4, 8, off=.5), (4.8, 4.8)); tx('stone_w', panel('#d4d5d3', '#b2b4b2', 4, 8), (4.8, 4.8)); tx('stone_g', panel('#77766f', '#5f5e58', 4, 8, var=.07, off=.5), (4.8, 4.8)); tx('stone_n', panel('#9a9186', '#7e766c', 6, 6, var=.14), (5.4, 5.4))
    tx('gate', panel('#dccdb9', '#b9a892', 4, 8, var=.04), (4.8, 4.8)); tx('panel_w', panel('#dfe3e6', '#aeb5ba', 4, 2), (4.8, 7.2), rough=.5, metal=.1); tx('tile_c', panel('#d9d2c4', '#bdb5a5', 8, 16, off=.5, lw=1), (2.4, 2.4)); tx('conc', noise('#e4e1da', 3, 256, 1, .02), (4, 4)); tx('conc_g', noise('#b9b6ae', 5, 256, 1, .05), (4, 4))
    tx('terra', panel('#b5654a', '#8f4d38', 1, 8, lw=3), (2.4, 2.4)); tx('zinc', panel('#4d5358', '#383d42', 12, 1, lw=3, var=.05), (4.8, 4.8), rough=.5, metal=.25); tx('ivy', ivy(), (2.5, 2.5)); tx('cream', panel('#e9dfc4', '#cfc4a6', 4, 4, lw=1, var=.015), (9.6, 9.6)); tx('louv', panel('#2c3134', '#0f1214', 1, 8, lw=8), (2, 2.4))
    tx('roof_g', noise('#6fae95', 6, 256, 2, .08), (6, 6)); tx('roof_c', noise('#9b9287', 7, 256, 2, .12), (8, 8)); tx('roof_d', noise('#6e625a', 6, 256, 2, .1), (8, 8)); tx('tile_br', panel('#6e4a3c', '#54372c', 8, 10, lw=3, var=.08), (3.2, 3.2)); tx('solar', cwall(6, 4, ['#26365c', '#2b3d66', '#22315a'], '#9aa3ad', 256, 3), (6, 4), rough=.3, metal=.2)
    tx('cw_blue', cwall(6, 6, ['#3d7fa8', '#3673a0', '#4a8cb2', '#2f6690', '#5a9abd'], '#33444f', lw=5, sp=(.22, '#2c5f83')), (9, 21.6), rough=.12, metal=.35, glow=.05); tx('cw_teal', cwall(6, 6, ['#4b9fa8', '#3f929d', '#5aacb3', '#37858f'], '#4a5a5e', lw=5, sp=(.16, '#357c84')), (10.8, 21.6), rough=.12, metal=.35, glow=.05)
    tx('cw_dark', cwall(6, 6, ['#39505c', '#425c69', '#30454f', '#4d6875'], '#22282c', lw=6), (9, 21.6), rough=.15, metal=.3, glow=.03); tx('slatb', panel('#8ba9ba', '#4f6572', 1, 8, lw=6), (3, 2.4), rough=.35, metal=.3)
    PROP['gl'] = dict(rough=.1, metal=.35, glow=.03); PROP['glass'] = dict(rough=.1, metal=.35)
    # 바닥
    tx('asph', noise('#6a6b6c', 7, 256, 0, .05), (6, 6)); tx('pv_r', pavers(['#a4796a', '#9a6f61', '#ab8272', '#94695c'], '#84695f', 8, 16, 512, True, 4), (2.4, 2.4)); tx('pv_g', pavers(['#c6beb2', '#beb6aa', '#cdc6bb', '#b9b1a5'], '#a49c90', 6, 6, 512, False, 3, jw=2), (3.6, 3.6)); tx('pv_b', pavers(['#b3a695', '#a99c8b', '#baae9e', '#a09382'], '#8d8273', 8, 16, 512, True, 4), (2.4, 2.4))
    im = pavers(['#c9bfae', '#c2b8a7', '#cfc6b6'], '#a89e8e', 8, 8, 512, False, 3, jw=1); d = ImageDraw.Draw(im); [d.rectangle((0, y, 512, y + 63), fill='#b48f7d') for y in (0,)]; [d.rectangle((x, 0, x + 63, 512), fill='#a8a7a2') for x in (0, 256)]; [d.line((0, y, 512, y), fill='#8f8678') for y in range(0, 512, 64)]; [d.line((x, 0, x, 512), fill='#8f8678') for x in range(0, 512, 32)]; tx('pv_p', grain(im, 3), (7.2, 7.2))
    tx('turf', leafy('#4c7d47', ['#548850', '#47763f', '#5b8f55', '#43703e'], 256, 2500, 1, 3), (4, 4)); tx('turf2', leafy('#41703f', ['#487a45', '#3c6839', '#4f824b'], 256, 2500, 1, 3), (4, 4)); tx('lawn', leafy('#6b8f46', ['#749a4c', '#628540', '#7fa556', '#5a7c3a']), (6, 6)); tx('forest', leafy('#5b6a3c', ['#66763f', '#516034', '#73804a', '#6b5d3e', '#495a30']), (7, 7))
    tx('shrub', leafy('#4f7436', ['#5d8540', '#456a2f', '#6a9348', '#3d5f2a'], 256, 1800, 3, 6), (3, 3)); tx('ct_g', noise('#5d8f86', 4), (4, 4)); tx('ct_b', noise('#5b7f93', 4), (4, 4)); tx('clay', noise('#b87e55', 7, 256, 1, .06), (5, 5)); tx('ct_s', noise('#8e969a', 4), (4, 4)); tx('track', noise('#a4604c', 5), (4, 4)); tx('dirt', noise('#a08d70', 8, 256, 1, .08), (4, 4)); tx('bluep', panel('#a7cdd6', '#d9e6e8', 6, 6, lw=3, var=.05), (3, 3)); tx('wood', panel('#8a6a4c', '#6b5139', 1, 10, lw=2, var=.08), (2, 1.5))
GLS = ['#4f7f92', '#456f84', '#5b8ea0', '#3c6478', '#6a9cae']
# ── 벽: a→b는 밖에서 보아 왼→오른쪽. P(u, y, d) = 벽 위의 점(d 바깥쪽 +) ──
class W_:
    def __init__(s, a, b): s.a = np.array(a, float); s.b = np.array(b, float); s.L = float(np.hypot(*(s.b - s.a))); s.t = (s.b - s.a) / s.L; s.n = np.array((-s.t[1], s.t[0]))
    def __call__(s, u, y, d=0): p = s.a + s.t * u + s.n * d; return (p[0], y, p[1])
def wq(m, w, u0, u1, y0, y1, d=0, col='#ffffff'):
    if u1 - u0 > 1e-3 and y1 - y0 > 1e-3: quv(m, w(u0, y0, d), w(u1, y0, d), w(u1, y1, d), w(u0, y1, d), u0, u1, y0, y1, col)
def wbox(m, w, u0, u1, y0, y1, d0, d1, col='#ffffff', faces='fudlr'):  # 벽에서 튀어나온 상자(d0 안쪽, d1 바깥쪽)
    if 'f' in faces: wq(m, w, u0, u1, y0, y1, d1, col)
    if 'u' in faces: quad(m, w(u0, y1, d1), w(u1, y1, d1), w(u1, y1, d0), w(u0, y1, d0), col)
    if 'd' in faces: quad(m, w(u0, y0, d0), w(u1, y0, d0), w(u1, y0, d1), w(u0, y0, d1), col)
    if 'l' in faces: quad(m, w(u0, y0, d0), w(u0, y0, d1), w(u0, y1, d1), w(u0, y1, d0), col)
    if 'r' in faces: quad(m, w(u1, y0, d1), w(u1, y0, d0), w(u1, y1, d0), w(u1, y1, d1), col)
def window(w, u0, u1, y0, y1, rec=.22, nv=1, nh=0, fr='#e8e8e6', rv='#d8d5cf', gc=None, gm='gl', fw=.06, sash=True):   # 파인 창: 옆면 + 유리 + 창틀
    q = [(u0, y0), (u1, y0), (u1, y1), (u0, y1)]; c = gc or rq.choice(GLS)
    for (a, b), (e, f) in zip(q, q[1:] + q[:1]): quad('paint', w(a, b, 0), w(a, b, -rec), w(e, f, -rec), w(e, f, 0), rv) if 0 else quad('paint', w(a, b, 0), w(e, f, 0), w(e, f, -rec), w(a, b, -rec), rv)
    quad(gm, w(u0, y0, -rec), w(u1, y0, -rec), w(u1, y1, -rec), w(u0, y1, -rec), [c, c, *(['#8fb9c8'] * 2)] if gm == 'gl' else '#ffffff')
    d = -rec + .05
    if fw:
        for i in range(nv + 1): u = u0 + (u1 - u0) * i / nv; e = fw if 0 < i < nv else fw * 2; a = min(max(u - e / 2, u0), u1 - e); wq('paint', w, a, a + e, y0, y1, d, fr)
        for i in range(nh + 2): y = y0 + (y1 - y0) * (i / (nh + 1)); e = fw * (1 if 0 < i < nh + 1 else 1.4); a = min(max(y - e / 2, y0), y1 - e); wq('paint', w, u0, u1, a, a + e, d, fr)
def grid_wall(m, w, y0, rows, fh, bay=3.6, ww=2., wh=1.7, sill=.95, mar=.8, n=None, col='#ffffff', top=0, skip=None, pick=None, sillbar=None, **k):
    """벽 한 장: 층마다 창 줄. skip(층, 칸) → 창 없음, pick(층, 칸) → (폭 배율, 높이 배율, 좌우 밀기)"""
    L = w.L; n = n if n is not None else int((L - 2 * mar + bay - ww) // bay); y1 = y0 + rows * fh + top
    if n < 1 or L < ww + .6: wq(m, w, 0, L, y0, y1, 0, col); return
    b = (L - 2 * mar) / n if n * bay > (L - 2 * mar) else bay; s0 = (L - b * n) / 2
    for r in range(rows):
        yb = y0 + r * fh; ys, yt = yb + sill, min(yb + sill + wh, yb + fh - .05); wq(m, w, 0, L, yb, ys, 0, col); wq(m, w, 0, L, yt, yb + fh, 0, col); u = 0
        for i in range(n):
            if skip and skip(r, i): continue
            sw, sh, sx = pick(r, i) if pick else (1, 1, 0); c = s0 + b * (i + .5) + sx; a, e = c - ww * sw / 2, c + ww * sw / 2; yy = ys + (yt - ys) * (1 - sh)
            wq(m, w, u, a, ys, yt, 0, col); yy > ys + .01 and wq(m, w, a, e, ys, yy, 0, col); window(w, a, e, yy, yt, **k); u = e
            if sillbar: wbox('paint', w, a - .05, e + .05, yy - .1, yy, 0, .07, sillbar, 'fud')
        wq(m, w, u, L, ys, yt, 0, col)
    if top: wq(m, w, 0, L, y1 - top, y1, 0, col)
def ribbon(m, w, y0, rows, fh, wh=1.8, sill=.9, bay=1.5, col='#ffffff', mar=.3, top=0, rec=.18, fr='#dfe3e4', gc=None, rv='#cfd2d2', pier=0, pc='#ffffff', pm='paint', pd=.3, nh=1):   # 가로 띠창. pier > 0이면 그 간격마다 세로 기둥
    L = w.L; y1 = y0 + rows * fh + top; wq(m, w, 0, mar, y0, y1, 0, col); wq(m, w, L - mar, L, y0, y1, 0, col)
    for r in range(rows): yb = y0 + r * fh; wq(m, w, mar, L - mar, yb, yb + sill, 0, col); wq(m, w, mar, L - mar, yb + sill + wh, yb + fh, 0, col); window(w, mar, L - mar, yb + sill, yb + sill + wh, rec, max(1, round((L - 2 * mar) / bay)), nh, fr, rv, gc)
    if top: wq(m, w, mar, L - mar, y1 - top, y1, 0, col)
    if pier:
        k = max(1, round(L / pier))
        for i in range(k + 1): u = min(max(L * i / k, .25), L - .25); wbox(pm, w, u - .25, u + .25, y0, y1, 0, pd, pc, 'flru')
def curtain(m, w, y0, y1, fin=0, fc='#c9d0d4', fd=.16, col='#ffffff', d=0, hb=0):           # 유리벽 + 세로 살(fin m 간격)·가로 살
    wq(m, w, 0, w.L, y0, y1, d, col)
    if fin: k = max(1, round(w.L / fin)); [wbox('steel', w, max(0, w.L * i / k - .035), min(w.L, w.L * i / k + .035), y0, y1, d, d + fd, fc, 'flr') for i in range(k + 1)]
    if hb: [wbox('steel', w, 0, w.L, y, y + .07, d, d + fd * .7, fc, 'fud') for y in np.arange(y0 + hb, y1 - .1, hb)]
def edges(g):                                                # 둘레 벽들(밖에서 왼→오른쪽)
    P = ring(shapely.geometry.polygon.orient(g, -1)); return [W_(a, b) for a, b in zip(P, P[1:]) if dist(a, b) > .05]
def side(w): a = degrees(atan2(w.n[0], -w.n[1])) % 360; return 'nesw'[int(((a + 45) % 360) // 90)]   # 벽이 보는 쪽
def roof(g, y, m='roof_c', ph=1., pc='#e6e3dc', pw=.35, pm='paint', col='#ffffff'):      # 지붕 바닥 + 난간벽
    flat(m, g.buffer(-pw, join_style=2), y, col)
    if ph: r = g.difference(g.buffer(-pw, join_style=2)); flat(pm, r, y + ph, pc); walls(pm, g.buffer(-pw, join_style=2), y, y + ph, pc, out=False); walls(pm, g, y - .02, y + ph, pc)
def obox(cx, cz, a, b, ang=0): c, s = cos(ang), sin(ang); return Polygon([(cx + x * c - z * s, cz + x * s + z * c) for x, z in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))])
def block(g, y0, h, m='conc_g', col='#ffffff', top='roof_c'): walls(m, g, y0, y0 + h, col); flat(top, g, y0 + h)
def units(g, y, n=5, seed=1, h=(1., 2.2)):                   # 옥상 설비
    r = random.Random(seed); q = g.buffer(-2.5); b = q.bounds; k = 0
    if q.is_empty: return
    for _ in range(200):
        if k >= n: break
        x, z = r.uniform(b[0], b[2]), r.uniform(b[1], b[3]); o = obox(x, z, r.uniform(1.4, 3), r.uniform(1.2, 2.2), -.26)
        if q.contains(o): prism(o, y, y + r.uniform(*h), r.choice(['#c9cccc', '#b6babb', '#d7d9d8']), 'paint'); k += 1
def steps(g, p0, p1, y0, y1, m='conc', col='#ffffff', rise=.17, rc='#cfc8bb', nose=True):    # 계단: 다각형 g를 p0(아래)→p1(위)로 오른다
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.hypot(*(p1 - p0)); t = (p1 - p0) / L; n = max(1, ceil((y1 - y0) / rise)); N = np.array((-t[1], t[0])); far = 400.
    for i in range(n):
        a, e = L * i / n, (L * (i + 1) / n if i < n - 1 else L); y = y0 + (y1 - y0) * (i + 1) / n; q = Polygon([tuple(p0 + t * a + N * far), tuple(p0 + t * e + N * far), tuple(p0 + t * e - N * far), tuple(p0 + t * a - N * far)]).intersection(g)
        for h in geoms(q):
            flat(m, h, y, col); P = list(h.exterior.coords)
            for c, d in zip(P, P[1:]):
                if dist(c, d) < .05: continue
                s0, s1 = (np.array(c) - p0) @ t, (np.array(d) - p0) @ t; dwn = y - (y1 - y0) / n if abs(s0 - a) < .02 and abs(s1 - a) < .02 else (y0 - .6 if not (abs(s0 - e) < .02 and abs(s1 - e) < .02) else None)
                if dwn is not None: both('paint' if dwn > y - .5 else m, (c[0], dwn, c[1]), (d[0], dwn, d[1]), (d[0], y, d[1]), (c[0], y, c[1]), rc if dwn > y - .5 else col)
def rail(P, h=1., col='#9aa0a3', gap=2., n=2, r=.05):        # P = (x, y, z) 점들: 난간
    for a, b in zip(P, P[1:]):
        L = dist((a[0], a[2]), (b[0], b[2])); k = max(1, round(L / gap)); a, b = A(*a), A(*b)
        for j in range(1, n + 1): bar(a + A(0, h * j / n, 0), b + A(0, h * j / n, 0), r, col, n=4)
        for i in range(k): p = a + (b - a) * i / k; bar(p, p + A(0, h, 0), r, col, n=4)
    bar(A(*P[-1]), A(*P[-1]) + A(0, h, 0), r, col, n=4)
def bark(x, z, y, k, s): cyl(x, z, y - .4, y + k, .18 * s, .11 * s, 5, '#6b5a49', cap=False)
def tree5(x, z, k, s=1., y=0):                               # 나무 5종(.claude/CLAUDE.md): round · maple · ginkgo · pine · meta
    s *= rq.uniform(.88, 1.14)
    if k in ('round', 'maple'): tree(x, z, k, s, y)
    elif k == 'ginkgo':
        h = 8.6 * s; c = rq.choice(['#8fb04c', '#9dba55', '#86a845']); bark(x, z, y, h * .6, s); blob(x, y + h * .58, z, 1.9 * s, 2.3 * s, 1.9 * s, c); blob(x, y + h * .86, z, 1.25 * s, 1.7 * s, 1.25 * s, c)
    else:
        h = (8.5 if k == 'pine' else 11.5) * s; c = rq.choice(['#4d7a45', '#456f44', '#55803f'] if k == 'pine' else ['#6a8f4b', '#5f8544']); cyl(x, z, y - .4, y + h * .8, .17 * s, .1 * s, 5, '#8a5a40' if k == 'pine' else '#7a5b47', cap=False)
        for r, a, b in (((2.3, .42, .68), (1.8, .58, .84), (1.15, .74, 1.)) if k == 'pine' else ((1.9, .22, .66), (1.3, .5, 1.))):
            t = rq.random() * 6; P = [(x + r * s * cos(i * 2 * pi / 5 + t), y + h * a, z - r * s * sin(i * 2 * pi / 5 + t)) for i in range(5)]
            for i in range(5): tri('leaf', P[i], P[(i + 1) % 5], (x, y + h * b, z), c)
            [tri('leaf', P[0], P[i + 1], P[i], '#33502f') for i in (1, 2, 3)]
def label(w, txt, u, y, h, col='#ffffff', d=.08, dp=.06, k=KR, side='#777777', m='paint'):     # 벽 위의 입체 글자(가운데 u)
    f = lambda q, v: (A(*w(u + q, y + v, d)), A(w.n[0], 0, w.n[1])); return text3(txt, f, h, dp, col, side, m, k, .02, .76)
