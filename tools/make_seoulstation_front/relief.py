# 입면을 그림이 아니라 입체로: 창마다 유리·문선·창틀·층띠를 만든다 (무늬 규격은 btex.py의 fac 값 그대로 쓴다) — build.py에서 exec
import inspect, io as _io2
from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
_sv = inspect.getsource(save).replace("m in ('paint', 'leaf', 'canopyg'): at_", "m in ('paint', 'leaf', 'canopyg') or m.startswith('rv_'): at_").replace("if m == 'canopyg':", "if m == 'rv_gl': M['pbrMetallicRoughness']['roughnessFactor'] = .45\n        if m == 'canopyg':"); exec(_sv)
def _tx(k, im, size, q=92): u = _io2.BytesIO(); im.save(u, 'WEBP', quality=q); TX[k] = (u.getvalue(), size)
def _clouds(n, seed):                                     # 하늘 비침: 여러 굵기의 구름
    r = np.random.default_rng(seed); A = np.zeros((n, n))
    for o in range(6): s = n / (4 * 2 ** o); A += gaussian_filter(r.normal(0, 1, (n, n)), (s * .55, s), mode='wrap') * s * .5 ** (o * .15)
    A -= A.mean(); A /= A.std(); return A
def _relief_tex():
    n = 2048; c = np.clip(_clouds(n, 5) * .5 + .15, 0, 1)[..., None]; g = np.linspace(0, 1, n)[:, None, None]; g = .5 - .5 * np.cos(2 * pi * g); sky = np.array([150, 190, 232]) * (1 - g * .25) + np.array([10, 8, 0]) * g; im = sky * (1 - c * .75) + np.array([250, 252, 255]) * c * .75      # 세로로도 이어지게
    b = np.clip(_clouds(n, 9)[..., None] * .5, 0, 1) * .16; _tx('rv_gl', _I.fromarray(np.clip(im * (1 - b), 0, 255).astype(np.uint8)), (46, 46), 90)
    r = np.random.default_rng(3); A = 236 + gaussian_filter(r.normal(0, 1, (1024, 1024)), 1, mode='wrap') * 9 + gaussian_filter(r.normal(0, 1, (1024, 1024)), 40, mode='wrap') * 120; _tx('rv_pan', _I.fromarray(np.repeat(np.clip(A, 0, 255)[..., None], 3, 2).astype(np.uint8)), (6, 6), 88)
    q = _I.fromarray(np.repeat(np.clip(A, 0, 255)[..., None], 3, 2).astype(np.uint8)); d = _D.Draw(q); [d.line((0, y, 1024, y), fill=(150, 150, 150), width=4) for y in range(0, 1024, 128)]; [d.line((x + (64 if (y // 128) % 2 else 0), y, x + (64 if (y // 128) % 2 else 0), y + 128), fill=(160, 160, 160), width=3) for y in range(0, 1024, 128) for x in range(0, 1024, 256)]; _tx('rv_stone', q, (7.2, 4.8), 90)
    q = _I.fromarray(np.repeat(np.clip(A, 0, 255)[..., None], 3, 2).astype(np.uint8)); d = _D.Draw(q); [(d.rectangle((0, y + 26, 1024, y + 32), fill=(120, 120, 120)), d.line((0, y + 2, 1024, y + 2), fill=(255, 255, 255), width=2)) for y in range(0, 1024, 32)]; _tx('rv_side', q, (4, 6.4), 90)
    # 로비·가게 안(밤낮 모두 안이 비쳐 보이게)
    rr = random.Random(8); hx = btex.hx
    def inside(w, h, ceil, wall, floor, lights, seed):
        rr = random.Random(seed); im = _I.new('RGB', (w, h), hx(wall)); d = _D.Draw(im); hy = int(h * .3); fy = int(h * .8); [d.line((0, y, w, y), fill=tuple(int(a * (1 - y / hy * .35)) for a in hx(ceil))) for y in range(hy)]; [d.line((0, y, w, y), fill=tuple(int(a * (.7 + .3 * (y - fy) / (h - fy))) for a in hx(floor))) for y in range(fy, h)]
        for _ in range(lights): x = rr.uniform(0, w); y = rr.uniform(6, hy * .9); s = 6 + y / hy * 16; d.ellipse((x - s, y - s * .3, x + s, y + s * .3), fill=(255, 250, 230))
        return im, d, rr, hy, fy
    im, d, r_, hy, fy = inside(2048, 1024, '#e6e2d6', '#9a958a', '#c9c4b8', 90, 2)
    for x in range(0, 2048, 256): d.rectangle((x + 96, hy, x + 150, fy + 30), fill=hx('#8f8c86')); d.rectangle((x + 96, hy, x + 112, fy + 30), fill=hx('#a9a69f'))
    for x in (180, 900, 1500): d.rectangle((x, fy - 120, x + 300, fy + 20), fill=hx('#6a4f3a')); d.rectangle((x, fy - 128, x + 300, fy - 112), fill=hx('#d8d0c0'))
    im = im.filter(_F.GaussianBlur(3)); c = _I.fromarray(np.clip(np.asarray(_I.fromarray((np.clip(_clouds(1024, 12) * .5 + .3, 0, 1) * 255).astype(np.uint8)).resize((2048, 1024))).astype(np.float32)[..., None] * np.array([.62, .78, .95]), 0, 255).astype(np.uint8)); im = _I.blend(im, c, .2); _tx('rv_lob', im, (20, 10), 90)
    GOODS = ['#d8403a', '#f0c030', '#3a8ad0', '#4aa85a', '#f0f0ea', '#e8803a', '#8a4aa0', '#2f3a4a', '#e8a0b0']
    for k, (ce, wa, fl, kind) in enumerate([('#f4f2ea', '#e6e2d6', '#c9c4b8', 'mart'), ('#4a3a2c', '#7a5a3e', '#5a4636', 'cafe'), ('#e9eef0', '#f2f4f4', '#dfe3e4', 'clinic'), ('#3a2e28', '#8a3a2a', '#4a3a30', 'food'), ('#dcd6c8', '#b8a88e', '#8f7f6a', 'mart')]):
        W_, H_ = 1400, 840; im, d, r_, hy, fy = inside(W_, H_, ce, wa, fl, 34, 20 + k)
        if kind == 'mart':
            for x in range(30, W_, 230): d.rectangle((x, hy + 20, x + 200, fy + 20), fill=hx('#8d9094')); [[d.rectangle((x + 8 + i * 16, y + r_.uniform(4, 18), x + 20 + i * 16, y + 50), fill=hx(r_.choice(GOODS))) for i in range(12)] or d.rectangle((x, y + 50, x + 200, y + 56), fill=hx('#e9ebec')) for y in range(hy + 30, fy - 30, 62)]
        elif kind in ('cafe', 'food'):
            d.rectangle((W_ * .52, fy - 150, W_ * .96, fy + 20), fill=hx('#3a2a20' if kind == 'cafe' else '#c8a070')); [d.rectangle((W_ * .54 + i * 110, hy + 20, W_ * .54 + i * 110 + 96, hy + 110), fill=hx('#1f1f20'), outline=hx('#c8b890'), width=3) for i in range(5)]; [[d.line((W_ * .55 + i * 110, hy + 34 + j * 14, W_ * .55 + i * 110 + r_.uniform(40, 76), hy + 34 + j * 14), fill=hx('#e9e2d0'), width=4) for j in range(5)] for i in range(5)]
            for i in range(5): x = 70 + i * 130; d.ellipse((x, fy - 76, x + 96, fy - 56), fill=hx('#b88a5a')); d.line((x + 48, fy - 60, x + 48, fy + 10), fill=hx('#222222'), width=8); d.line((x + 48, 0, x + 48, hy + 40), fill=hx('#222222'), width=3); d.ellipse((x + 22, hy + 34, x + 74, hy + 76), fill=hx('#ffdf9a'))
        else: d.rectangle((W_ * .2, fy - 130, W_ * .75, fy + 20), fill=hx('#ffffff'), outline=hx('#9ac4b8'), width=6); [d.rectangle((60 + i * 180, hy + 30, 200 + i * 180, hy + 150), fill=hx(r_.choice(['#d4e8e4', '#e8eef4', '#f4e8dc']))) for i in range(7)]
        im = im.filter(_F.GaussianBlur(1.6)); d = _D.Draw(im); fr = ['#2b2d30', '#3a2a20', '#c9cccd', '#2a2220', '#55585b'][k]; c = _I.new('RGB', (W_, H_), (170, 196, 214)); im = _I.blend(im, c, .14); d = _D.Draw(im)
        d.polygon([(W_ * .05, 0), (W_ * .2, 0), (W_ * .02, H_), (0, H_), (0, H_ * .3)], fill=tuple(int(v * .5 + 120) for v in im.getpixel((int(W_ * .1), int(H_ * .5)))))
        xs = [0, W_ * .3, W_ * .38, W_ * .62, W_ * .7, W_ - 1] if k % 2 else [0, W_ * .5, W_ * .6, W_ * .72, W_ * .84, W_ - 1]; [d.rectangle((x - 11, 0, x + 11, H_), fill=hx(fr)) for x in (xs[0], xs[1], xs[-2], xs[-1])]; dx0, dx1 = (xs[1], xs[-2]); d.rectangle((0, 0, W_, 20), fill=hx(fr)); d.rectangle((dx0, 120, dx1, 136), fill=hx(fr)); m = (dx0 + dx1) / 2; d.rectangle((m - 8, 130, m + 8, H_), fill=hx(fr)); [d.rectangle((m + s * 34 - 5, H_ * .48, m + s * 34 + 5, H_ * .74), fill=hx('#d9dcde')) for s in (1, -1)]
        d.rectangle((0, H_ - 62, dx0, H_), fill=hx('#8b8d8c' if k != 2 else '#dfe2e2')); d.rectangle((dx1, H_ - 62, W_, H_), fill=hx('#8b8d8c' if k != 2 else '#dfe2e2'))
        for i in range(r_.randint(2, 4)): x = r_.choice([r_.uniform(20, dx0 - 130), r_.uniform(dx1 + 20, W_ - 130)]); y = r_.uniform(H_ * .32, H_ * .6); c1 = r_.choice(GOODS); d.rectangle((x, y, x + 100, y + 140), fill=hx('#f6f5f0')); d.rectangle((x + 8, y + 8, x + 92, y + 76), fill=hx(c1)); [d.line((x + 10, y + 90 + j * 14, x + r_.uniform(50, 90), y + 90 + j * 14), fill=hx('#4a4c50'), width=4) for j in range(3)]
        _tx(f'shop{k}', im, (1, 1), 90)
_relief_tex(); SPEC = btex.SPEC
SPEC['f_gc'][0].update(wall='#3f4247', line='#dfe2e3', lw=5); SPEC['f_sk'] = (dict(wall='#e6e9ec', glass=['#4f7ea8', '#5d8db8', '#44709a', '#6b9ac4'], nx=4, ny=4, win=(0, .34, 1, .8), line='#cfd5da', lw=1, s=7, w=256, h=256, hl=10, blind=.1, vline=None, band=None), [12.8, 15.6]); SPEC['f_pt'][0].update(blind=.1)
BRONZE = '#5f573c'
_face0 = Wall.face
def _gl(w, a, b_, ya, yb, o, c, k=1.25, j=0):
    t = TX['rv_gl'][1][0]; h = (w.a[0] * .37 + w.a[1] * .61) % 46; q = [v * k for v in lin(c)]; quad('rv_gl', w.P(a, o, ya), w.P(b_, o, ya), w.P(b_, o, yb), w.P(a, o, yb), (((a + h + j) / t, -ya / t), ((b_ + h + j) / t, -ya / t), ((b_ + h + j) / t, -yb / t), ((a + h + j) / t, -yb / t)), tuple(min(1, v) for v in q))
def _bar(w, a, b_, ya, yb, o0, o1, c, f='frl', m='paint'): w.box(m, a, b_, o0, o1, ya, yb, c, f)
def relief(w, m, s0, s1, o, y0, y1):
    sp, size = SPEC[m]; r = random.Random(hash((m, round(w.L * 10), round(y0 * 10), round(s0 * 10))) & 0xffff); cw, ch = size[0] / sp['nx'], size[1] / sp['ny']; L_ = s1 - s0; H = y1 - y0; n = max(1, round(L_ / cw)); k = max(1, round(H / ch)); cw, ch = L_ / n, H / k; a, t, b_, d = sp['win']; W_, G_2 = sp['wall'], sp['glass']; ln = sp['line'] or sp['vline'] or W_; wm_ = 'rv_side' if m == 'f_ora' else 'rv_stone' if m in ('f_se7', 'f_hub', 'f_cj', 'f_mt', 'f_wh5', 'f_tp') else 'rv_pan'
    if b_ - a > .93 and d - t > .93: k_ = .25 if m == 'f_svb' else .3; mc = np.mean([btex.hx(q) for q in G_2], 0); G_2 = ['#%02x%02x%02x' % tuple(int(v) for v in np.array(btex.hx(q)) * k_ + mc * (1 - k_)) for q in G_2] if m != 'f_grn' else G_2
    if b_ - a > .93 and d - t > .93:                       # 커튼월: 유리 + 멀리언 + 층 띠
        for j in range(k):
            for i in range(n): c = r.choice(G_2); _gl(w, s0 + i * cw, s0 + (i + 1) * cw, y0 + j * ch, y0 + (j + 1) * ch, o, c, 1.3, r.uniform(-.25, .25))
        thin = .035 if sp['lw'] <= 1 else .07; dp = .05 if sp['lw'] <= 1 else .12; c = sp['line'] or W_; [_bar(w, max(s0, s0 + i * cw - thin), min(s1, s0 + i * cw + thin), y0, y1, o, o + dp, c) for i in range(n + 1)]; [w.box('paint', s0, s1, o, o + dp * .8, y0 + j * ch - thin, y0 + j * ch + thin, c, 'ftb') for j in range(1, k + 1)]; return
    if b_ - a > .93:                                       # 가로띠 창
        for j in range(k):
            yt = y0 + (j + 1) * ch; ya, yb = yt - d * ch, yt - t * ch
            for i in range(n):
                c = r.choice(G_2); p, q = s0 + i * cw, s0 + (i + 1) * cw; _gl(w, p, q, ya, yb, o - .02, c, 1.2, r.uniform(-.3, .3))
                if r.random() < .3: h = (yb - ya) * r.choice([.25, .4, .6]); w.face('paint', p + .05, q - .05, o - .005, yb - h, yb, None, '#c9ccca')
                _bar(w, p - .03, p + .03, ya, yb, o - .02, o + .07, ln if ln != W_ else '#8f979c')
            w.box('paint', s0, s1, o - .02, o + .05, ya + (yb - ya) * .28, ya + (yb - ya) * .28 + .05, ln if ln != W_ else '#8f979c', 'f')
            for z0, z1 in ((yt - ch, ya), (yb, yt)):
                if z1 - z0 > .02: w.box(wm_, s0, s1, o - .02, o + .15, z0, z1, W_, 'frltb')
            if sp['band']: w.box('paint', s0, s1, o + .1, o + .3, yt - sp['band'][2] * ch, yt - sp['band'][1] * ch, sp['band'][0], 'frltb')
        return
    dep = .28; f = max(.05, sp['lw'] / (sp['w'] / sp['nx']) * cw)
    for j in range(k):                                     # 뚫린 창: 벽 + 안으로 들어간 유리 + 창틀 + 창대
        yt = y0 + (j + 1) * ch; ya, yb = yt - d * ch, yt - t * ch; w_ = lambda *q: _face0(w, wm_, *q, None, W_); w_(s0, s1, o, yt - ch, ya); w_(s0, s1, o, yb, yt)
        if sp['band']: w.box('paint', s0, s1, o, o + .12, yt - sp['band'][2] * ch, yt - sp['band'][1] * ch, sp['band'][0], 'frltb')
        for i in range(n + 1): p = s0 + (i - 1) * cw + b_ * cw if i else s0; q = s0 + i * cw + a * cw if i < n else s1; w_(p, q, o, ya, yb)
        for i in range(n):
            p, q = s0 + (i + a) * cw, s0 + (i + b_) * cw; c = r.choice(G_2); oi = o - dep; _gl(w, p, q, ya, yb, oi, c, 1.2, r.uniform(-.3, .3)); rc = tuple(v * .8 for v in lin(W_)); w.lt('paint', q, oi, o, ya, yb, rc); w.rt('paint', p, oi, o, ya, yb, rc); w.top('paint', p, q, oi, o, ya, rc); w.bot('paint', p, q, oi, o, yb, rc)
            if r.random() < max(.16, sp['blind']): w.face('paint', p + .04, q - .04, oi + .015, yb - (yb - ya) * r.uniform(.2, .7), yb, None, r.choice(['#d9dad6', '#cfc6b4', '#e6e6e2']))
            if sp['lw'] >= 4: [w.box('paint', *z, 'frltb') for z in ((p - f * .4, p + f, o - .02, o + .07, ya - f * .4, yb + f * .4, ln), (q - f, q + f * .4, o - .02, o + .07, ya - f * .4, yb + f * .4, ln), (p, q, o - .02, o + .07, yb - f, yb + f * .4, ln), (p, q, o - .02, o + .07, ya - f * .4, ya + f, ln))]
            else:
                e = .06; z = (oi, oi + .08); [w.box('paint', u0, u1, *z, v0, v1, ln, 'f') for u0, u1, v0, v1 in ((p, p + e, ya, yb), (q - e, q, ya, yb), (p, q, ya, ya + e), (p, q, yb - e, yb))]; m_ = max(1, round((q - p) / 1.25)); [w.box('paint', p + (q - p) * u / m_ - .03, p + (q - p) * u / m_ + .03, *z, ya, yb, ln, 'frl') for u in range(1, m_)]; w.box('paint', p - .06, q + .06, o - .02, o + .08, ya - .09, ya, ln, 'frltb')
def lobby(w, s0, s1, o, y0, y1):                           # 1층 유리벽: 안이 비치는 그림 + 굵은 멀리언·가로대·문틀
    L_ = s1 - s0; n = max(1, round(L_ / 2.6)); st = L_ / n; h = (w.a[0] * .7 + w.a[1] * .3) % 20; T_ = lambda s, y: ((s + h) / 20, (y1 - y) / max(7, y1 - y0 - 3) if y1 - y0 > 7 else (y1 - y) / (y1 - y0)); quad('rv_lob', w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), (T_(s0, y0), T_(s1, y0), T_(s1, y1), T_(s0, y1)), (1, 1, 1))
    for i in range(n + 1): s = s0 + i * st; w.box('paint', max(s0, s - .05), min(s1, s + .05), o, o + .16, y0, y1, '#7d858b', 'frl')
    for y in (y1 - .12, y1 - 1.5): y > y0 + 2 and w.box('paint', s0, s1, o, o + .13, y, y + .12, '#7d858b', 'ftb')
def _face(w, m, s0, s1, o, y0, y1, uv=None, col=None):
    if m == 'f_blk' and uv is None: return _face0(w, 'rv_stone', s0, s1, o, y0, y1, None, '#e0dfda')
    if uv is None and m in SPEC and m.startswith('f_') and s1 - s0 > .25 and y1 - y0 > .6:
        if m == 'f_lob': return lobby(w, s0, s1, o, y0, y1)
        if SPEC[m][0]['hl'] or m == 'f_sk': return relief(w, m, s0, s1, o, y0, y1)
    return _face0(w, m, s0, s1, o, y0, y1, uv, col)
LITE = bool(os.environ.get('LITE'))                       # LITE=1: 편집기 배경용 가벼운 모델(게임에는 쓰지 않는다)
if not LITE: Wall.face = _face
_wins0 = wins
FRM = dict(dwin='#3a3c40', nwin='#4a3428', swin='#e9ebeb', bwin='#e8e9ea', gwin='#dfe2e2')
def wins(w, y, tex='nwin', ww=1.6, hh=1.4, gap=1.7, sill=1.0, s0=.7, s1=None, o=.05, n=None):
    s1 = w.L - .7 if s1 is None else s1; L = s1 - s0
    if L < ww * .8: return
    n = n or max(1, int((L + gap) / (ww + gap))); st = L / n; r = random.Random(int(w.L * 100 + y * 10)); c = FRM.get(tex)
    for i in range(n):
        p = s0 + st * (i + .5) - ww / 2; q = p + ww; ya, yb = y + sill, y + sill + hh
        if c is None: w.pic(tex, p, q, o, ya, yb); continue
        _gl(w, p, q, ya, yb, .03, r.choice(['#4c6068', '#5a7078', '#3f525a', '#6a808a']), 1.15, r.uniform(-.4, .4))
        if r.random() < .34: u = r.choice([0, .5]); w.face('paint', p + ww * u + .03, p + ww * (u + .5) - .03, .04, yb - hh * r.uniform(.35, 1), yb, None, r.choice(['#d9d6cc', '#c9c2b0', '#e4e4e0', '#b8c4c8']))
        for u0, u1, v0, v1 in ((p - .05, p + .04, ya, yb), (q - .04, q + .05, ya, yb), (p - .05, q + .05, yb - .04, yb + .05), ((p + q) / 2 - .035, (p + q) / 2 + .035, ya, yb)): w.box('paint', u0, u1, .02, .11, v0, v1, c, 'frltb')
        w.box('paint', p - .1, q + .1, 0, .17, ya - .1, ya, '#c6c5bf' if tex != 'nwin' else '#8d8478', 'frltb')
        if r.random() < .09: w.box('paint', p + .2, p + 1.0, .1, .45, ya - .85, ya - .25, '#d9dbda', 'frltb'); w.face('louv' if 'louv' in TX else 'paint', p + .28, p + .8, .455, ya - .78, ya - .32)
if LITE: wins = _wins0
