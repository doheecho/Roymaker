# 건물 공통 도구: 창이 안으로 들어간 벽, 커튼월, 가게 앞, 옥상, 간판
from land import *
class Edge:                                               # 벽 한 면: u 가로(m), v 높이(m), d 밖으로(+)
    def __init__(s, a, b, y0): s.a, s.b = np.array(a[:2], float), np.array(b[:2], float); t = s.b - s.a; s.L = float(np.linalg.norm(t)); s.t = t / max(s.L, 1e-9); s.n = np.array((-s.t[1], s.t[0])); s.y = y0
    def p(s, u, v, d=0.): u, v, d = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(d, float)); return np.stack([s.a[0] + s.t[0] * u + s.n[0] * d, s.y + v, s.a[1] + s.t[1] * u + s.n[1] * d], -1)
    def rect(s, M, m, u0, u1, v0, v1, d=0., col=None, uv=None, flip=False):       # 배열 가능
        u0, u1, v0, v1 = [np.atleast_1d(np.asarray(q, float)) for q in (u0, u1, v0, v1)]; u0, u1, v0, v1 = np.broadcast_arrays(u0, u1, v0, v1); k = (u1 - u0 > 1e-4) & (v1 - v0 > 1e-4); u0, u1, v0, v1 = u0[k], u1[k], v0[k], v1[k]
        if not len(u0): return
        P = np.stack([s.p(u0, v0, d), s.p(u1, v0, d), s.p(u1, v1, d), s.p(u0, v1, d)], 1)
        if uv is None:
            tw, th = TEX[m][1] if m in TEX else (1, 1); o = (s.a[0] * s.t[0] + s.a[1] * s.t[1]); uv = np.stack([np.stack([(u + o) / tw, -(v + s.y) / th], -1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], 1)
        elif uv == 'fit': uv = np.broadcast_to(np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float), (len(u0), 4, 2))
        M.quads(m, P[:, ::-1] if flip else P, uv[:, ::-1] if flip else uv, col)
    def box(s, M, m, u0, u1, v0, v1, d0, d1, col=None, faces='ftblr'):       # 벽에 붙은 상자(d0 안 → d1 밖)
        u0, u1, v0, v1 = [np.atleast_1d(np.asarray(q, float)) for q in (u0, u1, v0, v1)]; u0, u1, v0, v1 = np.broadcast_arrays(u0, u1, v0, v1); p = s.p; Q_ = []
        if 'f' in faces: Q_.append(np.stack([p(u0, v0, d1), p(u1, v0, d1), p(u1, v1, d1), p(u0, v1, d1)], 1))
        if 't' in faces: Q_.append(np.stack([p(u0, v1, d1), p(u1, v1, d1), p(u1, v1, d0), p(u0, v1, d0)], 1))
        if 'b' in faces: Q_.append(np.stack([p(u0, v0, d0), p(u1, v0, d0), p(u1, v0, d1), p(u0, v0, d1)], 1))
        if 'l' in faces: Q_.append(np.stack([p(u0, v0, d0), p(u0, v0, d1), p(u0, v1, d1), p(u0, v1, d0)], 1))
        if 'r' in faces: Q_.append(np.stack([p(u1, v0, d1), p(u1, v0, d0), p(u1, v1, d0), p(u1, v1, d1)], 1))
        M.quads(m, np.concatenate(Q_), None, col)
    def holes(s, M, m, cols, rows, v0, v1, col=None, dep=.16, gl=('#54697a',), fr='#e8e8e4', fw=.05, mull=1, rail=0, sill=None, rv=None, seed=0, u=None):     # 창 구멍이 뚫린 벽
        ua, ub = u or (0, s.L); c = np.array(cols, float).reshape(-1, 2); r = np.array(rows, float).reshape(-1, 2)
        if not len(c) or not len(r): return s.rect(M, m, ua, ub, v0, v1, 0, col)
        e = np.r_[v0, r.ravel(), v1]; s.rect(M, m, ua, ub, e[::2], e[1::2], 0, col); f = np.r_[ua, c.ravel(), ub]; U0, V0 = np.meshgrid(f[::2], r[:, 0]); U1, V1 = np.meshgrid(f[1::2], r[:, 1]); s.rect(M, m, U0.ravel(), U1.ravel(), V0.ravel(), V1.ravel(), 0, col)
        a, v = [q.ravel() for q in np.meshgrid(c[:, 0], r[:, 0])]; b, w = [q.ravel() for q in np.meshgrid(c[:, 1], r[:, 1])]; p = s.p; z = -dep; rc = rv or col; rm = 'paint' if rv else m
        M.quads(rm, np.concatenate([np.stack([p(a, v, 0), p(b, v, 0), p(b, v, z), p(a, v, z)], 1), np.stack([p(a, w, z), p(b, w, z), p(b, w, 0), p(a, w, 0)], 1), np.stack([p(a, v, 0), p(a, v, z), p(a, w, z), p(a, w, 0)], 1), np.stack([p(b, v, z), p(b, v, 0), p(b, w, 0), p(b, w, z)], 1)]), None, rc)
        g = np.random.RandomState(seed + int(s.L * 97) % 997).randint(0, len(gl), len(a))
        for i, q in enumerate(gl): k = g == i; s.rect(M, 'glass', a[k], b[k], v[k], w[k], z, q)
        if fr:
            z2 = z + .035; s.rect(M, 'paint', a, b, v, v + fw, z2, fr); s.rect(M, 'paint', a, b, w - fw, w, z2, fr); s.rect(M, 'paint', a, a + fw, v, w, z2, fr); s.rect(M, 'paint', b - fw, b, v, w, z2, fr)
            for i in range(mull): x = a + (b - a) * (i + 1) / (mull + 1); s.rect(M, 'paint', x - fw / 2, x + fw / 2, v, w, z2, fr)
            if rail: x = v + (w - v) * rail; s.rect(M, 'paint', a, b, x - fw / 2, x + fw / 2, z2, fr)
        if sill: s.box(M, 'paint', a - .06, b + .06, v - .09, v, 0, .07, sill, 'ftb')
def ring_edges(P, y0): P = [tuple(q[:2]) for q in P]; P = P[:-1] if P[0] == P[-1] else P; return [Edge(a, b, y0) for a, b in zip(P, P[1:] + P[:1]) if hypot(a[0] - b[0], a[1] - b[1]) > .02]
def mring(g): p = shapely.geometry.polygon.orient(g, -1); return [(X(x), Z(z)) for x, z in list(p.exterior.coords)[:-1]]      # raw 다각형 → 모델 m, 바깥을 보는 순서
def mpoly(g): return Polygon([(X(x), Z(z)) for x, z in g.exterior.coords]).buffer(0)
def bays(L, w, gap, mn=.5):                               # 폭 L에 창을 고르게
    n = int((L - 2 * mn + gap) / (w + gap))
    if n < 1: return []
    o = (L - n * w - (n - 1) * gap) / 2; return [(o + i * (w + gap), o + i * (w + gap) + w) for i in range(n)]
def parapet(M, P, y, h, m, col, cop='#cfcdc6', t=.18, roof=('roofw', None)):        # 옥상 난간벽과 바닥(P: 모델 m 고리)
    g = Polygon(P).buffer(0); i = g.buffer(-t, join_style=2)
    for q in geoms(i, .5): r = list(shapely.geometry.polygon.orient(q, -1).exterior.coords)[:-1]; M.wall(m, r, y, y + h, col, closed=True, out=False)
    M.flat('paint', g.difference(i), y + h, cop, loc=True); M.flat(roof[0], i, y + .02, roof[1], loc=True)
def railing(M, pts_, y, h=1.1, col='#d8dadb', step=.16, glass=None):
    for a, b in zip(pts_, pts_[1:]):
        l = hypot(b[0] - a[0], b[1] - a[1]); M.bar('paint', (a[0], y + h, a[1]), (b[0], y + h, b[1]), .05, col)
        if glass: M.quads('glass', [[(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + h - .05, b[1]), (a[0], y + h - .05, a[1])]], None, glass); M.quads('glass', [[(b[0], y, b[1]), (a[0], y, a[1]), (a[0], y + h - .05, a[1]), (b[0], y + h - .05, b[1])]], None, glass); continue
        M.bar('paint', (a[0], y + .1, a[1]), (b[0], y + .1, b[1]), .035, col); n = max(1, int(l / step))
        for i in range(n + 1): t = i / n; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; M.cyl('paint', x, z, y, y + h, .012 if i % 8 else .025, n=3, col=col, cap=False)
def curtain(M, P, y0, nf, fh, gl=('#7fa2b4', '#8cb0c0', '#7396aa'), band='#d5dadb', bh=.5, bd=.14, fin='#c4cacc', fs=1.5, fd=.1, fw=.07, seed=1, wallm=None, every=1, top=0.):      # 유리 탑: 층 띠 + 세로 살
    r = np.random.RandomState(seed); H_ = nf * fh + top
    for e in ring_edges(P, y0):
        n = max(1, round(e.L / fs)); U = np.linspace(0, e.L, n + 1); F_ = np.arange(nf) * fh; u0, v0 = [q.ravel() for q in np.meshgrid(U[:-1], F_)]; u1 = np.tile(U[1:], nf); k = r.randint(0, len(gl), len(u0))
        for i, g in enumerate(gl): q = k == i; e.rect(M, 'glass', u0[q], u1[q], v0[q], v0[q] + fh, 0, g)
        if top: e.rect(M, 'glass', 0, e.L, nf * fh, H_, 0, gl[0])
        if band: w = np.arange(0, nf + 1, every) * fh; e.box(M, 'paint', -bd * .4, e.L + bd * .4, w - bh / 2 * (w > 0), w + bh / 2, 0, bd, band, 'ftb')
        if fin: e.box(M, 'paint', U - fw / 2, U + fw / 2, 0, H_, 0, fd, fin, 'flr')
# ── 간판 ──
FDIR = '/home/claude/nm/node_modules/@fontsource/'; FC = {}
def wf(name, kind='korean', wt=400):                      # 웹글꼴 → ttf
    from fontTools.ttLib import TTFont
    if name.endswith('-l'): name, kind = name[:-2], 'latin'
    f = f'/home/claude/w/font_{name}_{kind}_{wt}.ttf'
    if not os.path.exists(f):
        for k in (kind,):
            s = f'{FDIR}{name}/files/{name}-{k}-{wt}-normal.woff2'
            if os.path.exists(s): t = TTFont(s); t.flavor = None; t.save(f); break
    return f
FN = dict(sans=lambda: FB, black=lambda: FK, med=lambda: FM, serif=lambda: FS, jua=lambda: wf('jua'), dohyeon=lambda: wf('do-hyeon'), bhs=lambda: wf('black-han-sans'), pen=lambda: wf('nanum-pen-script'), gowun=lambda: wf('gowun-dodum'), hahm=lambda: wf('hahmlet'), gugi=lambda: wf('gugi'), mont=lambda: wf('montserrat', 'latin', 400), play=lambda: wf('playfair-display', 'latin', 400), osw=lambda: wf('oswald', 'latin', 400))
def has(f, t):
    from fontTools.ttLib import TTFont, TTCollection
    if f.endswith('.ttc'): return True
    if f not in FC: FC[f] = set(TTFont(f).getBestCmap())
    return all(ord(c) in FC[f] or c == ' ' for c in t)
def text(d, box, t, f, col, fit=.8, al='c', sp=0):        # 상자에 맞춰 글자(한글·영문 글꼴을 이어 쓴다)
    import re as _re; x0, y0, x1, y1 = box; W_, H_ = x1 - x0, y1 - y0; runs = [r for r in _re.split(r'([ -~]+)', t) if r]; P = []
    for r in runs:
        asc = all(c <= '~' for c in r); p = FN[f]() if f in FN else f
        if asc and f in LAT: p = wf(LAT[f], 'latin').replace('_400', '_400')
        if asc and f in LAT and not os.path.exists(p): p = FB
        P.append(p if has(p, r) else FB)
    def lay(s): o = [ImageFont.truetype(p, s, index=1 if p.endswith('.ttc') else 0) for p in P]; w = sum(q.getlength(r) for q, r in zip(o, runs)); b = [q.getbbox(r, anchor='ls') for q, r in zip(o, runs)]; return o, w, min(v[1] for v in b), max(v[3] for v in b)
    s = 100; o, w, a, b = lay(s); s = max(6, int(s * min(W_ * .92 / max(1, w), H_ * fit / max(1, b - a)))); o, w, a, b = lay(s); x = {'c': (x0 + x1 - w) / 2, 'l': x0 + W_ * .04, 'r': x1 - W_ * .04 - w}[al]; y = (y0 + y1 - a - b) / 2
    for q, r in zip(o, runs): d.text((x, y), r, font=q, fill=col, anchor='ls'); x += q.getlength(r)
LAT = dict(jua='jua-l', dohyeon='do-hyeon-l', bhs='black-han-sans-l', pen='nanum-pen-script-l', gowun='gowun-dodum-l', hahm='hahmlet-l', gugi='gugi-l')
class Signs:
    def __init__(s): s.slots = {}; s.im = {}; s.at = []
    def add(s, key, name, shop, im, w, h, e, u, v, d=.09, both=False):       # e 벽에 왼쪽 u, 아래 v
        k = key if key not in s.slots or s.im[key] is im else key + '_'
        while k in s.slots and s.im[k] is not im: k += '_'
        c = e.p(u + w / 2, v + h / 2, d)
        if k not in s.slots: s.slots[k] = dict(name=name, shop=shop, w=round(w, 2), h=round(h, 2), at=[]); s.im[k] = im
        s.slots[k]['at'].append([*[round(float(q), 2) for q in c], round(float(e.n[0]), 3), round(float(e.n[1]), 3)]); s.at.append((k, e.p(np.array([u, u + w, u + w, u]), np.array([v, v, v + h, v + h]), d)))
    def build(s, M, px=120):
        K = sorted(s.im, key=lambda k: -min(1000, s.slots[k]['h'] * px)); pages = [Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))]; x = y = 4; row = 0
        for k in K:
            o = s.slots[k]; w, h = o['w'] * px, o['h'] * px; q = min(1, 1012 / w, 1012 / h); w, h = max(8, round(w * q)), max(8, round(h * q))
            if x + w > 1020: x = 4; y += row + 6; row = 0
            if y + h > 1020: pages.append(Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))); x = y = 4; row = 0
            pages[-1].paste(s.im[k].convert('RGBA').resize((w, h), Image.LANCZOS), (x, y)); o['cell'] = [len(pages) - 1, x, y, w, h]; x += w + 6; row = max(row, h)
        for i, p in enumerate(pages): TEX[f'shopsign{i}'] = (p, (1, 1)); PROP[f'shopsign{i}'] = dict(alpha='MASK', rough=.7)
        for k, P in s.at: n, x, y, w, h = s.slots[k]['cell']; M.quads(f'shopsign{n}', [P], [[(x / 1024, (y + h) / 1024), ((x + w) / 1024, (y + h) / 1024), ((x + w) / 1024, y / 1024), (x / 1024, y / 1024)]])
        print('간판', len(s.slots), '장', len(pages))
def signim(w, h, bg, parts, rim=None, px=150):            # parts: (글자, 글꼴, 색, (x0,y0,x1,y1 비율), 정렬)
    W_, H_ = int(w * px), int(h * px); im = Image.new('RGBA', (W_, H_), hx(bg) + (255,) if bg else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rim: d.rectangle((0, 0, W_ - 1, H_ - 1), outline=hx(rim), width=max(2, int(px * .03)))
    for t, f, c, b, *al in parts: text(d, (b[0] * W_, b[1] * H_, b[2] * W_, b[3] * H_), t, f, hx(c), .86, al[0] if al else 'c')
    return im
