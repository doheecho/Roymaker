# 아파트 외벽 무늬(2026년 6월 거리뷰의 남색 도색 기준). 한 장 = 한 칸 폭 × 네 층. 이름: 칸 종류 + (b = 화강석 저층부)
import random
from PIL import Image, ImageDraw, ImageFilter
K, FH, RW = 64, 2.85, 4
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
mul = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in (hx(c) if isinstance(c, str) else c))
mix = lambda a, b, t: tuple(int(p * (1 - t) + q * t) for p, q in zip(hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b))
WHT, BEI, TAU, NAV, DRK, SPD = '#f1f4fa', '#bdbec3', '#918f8d', '#4a4e78', '#787c86', '#666b75'
GRN = ['#abadb4', '#a4a6ad', '#b2b4ba', '#9fa1a9', '#a8aab1']; GRL = ['#c3c6cc', '#cccfd4', '#babdc4', '#c7cacf']
TEAL = ['#8ab4ba', '#98c0c3', '#7ea8b0', '#a8c9ca', '#8fb2b8']; MID = ['#6f8d95', '#7b979c', '#8fa9ab', '#62808a']; DARK = ['#39464d', '#48565c', '#2f3b42', '#566469']
S_ = lambda v: int(round(v * K))
def siding(w, c, q, pitch=.57, h=FH * RW):                # 가로 줄눈 사이딩: 판마다 밝기가 조금 다르다
    im = Image.new('RGB', (S_(w), S_(h)), hx(c)); d = ImageDraw.Draw(im); n = round(h / pitch)
    for j in range(n):
        y0, y1 = im.height * j / n, im.height * (j + 1) / n; x = 0
        d.rectangle((0, y0, im.width, y1), fill=mul(c, q.uniform(.975, 1.015))); d.line((0, y1 - 1, im.width, y1 - 1), fill=mul(c, .80 if c != NAV else .62), width=2); d.line((0, y0 + 1, im.width, y0 + 1), fill=mul(c, 1.05 if c != NAV else 1.22))
    for j in range(RW): y = im.height * (j + 1) / RW - 1; d.line((0, y, im.width, y), fill=mul(c, .74 if c != NAV else .55), width=3)
    return im, d
def granite(w, q, pal=GRN, tw=.9, th=.57, h=FH * RW):     # 화강석 판
    im = Image.new('RGB', (S_(w), S_(h)), hx(pal[0])); d = ImageDraw.Draw(im); n, m = max(1, round(w / tw)), round(h / th)
    for j in range(m):
        for i in range(n): x0, x1, y0, y1 = im.width * i / n, im.width * (i + 1) / n, im.height * j / m, im.height * (j + 1) / m; d.rectangle((x0, y0, x1, y1), fill=mul(q.choice(pal), q.uniform(.985, 1.015))); d.line((x0, y1 - 1, x1, y1 - 1), fill=mul(pal[0], .82), width=2); d.line((x1 - 1, y0, x1 - 1, y1), fill=mul(pal[0], .84), width=2)
    return im, d
def pane(d, x0, y0, x1, y1, q, kind=None):                # 유리 한 짝: 어두운 실내·커튼·하늘빛 반사
    k = kind or q.choices('tmd', [5, 2.4, 2.2])[0]; c = hx(q.choice({'g': ['#93a5aa', '#a3b3b6', '#86989e', '#b0bdbf', '#9aabaf'], 't': TEAL, 'm': MID, 'd': DARK}[k])); H = y1 - y0
    for i in range(6): d.rectangle((x0, y0 + H * i / 6, x1, y0 + H * (i + 1) / 6), fill=mul(c, 1.08 - i * .03))
    if k in 'tg' and q.random() < .4: d.rectangle((x0, y0, x1, y0 + H * q.uniform(.15, .5)), fill=mix(c, '#eef2f0', .45))      # 블라인드
    if k == 'm': [d.line((x0, y, x1, y), fill=mul(c, .92)) for y in range(int(y0), int(y1), 3)]                                  # 방충망
    d.line((x0, y0, x1, y0), fill=mul(c, .6), width=2); d.line((x0, y0, x0, y1), fill=mul(c, .72))
def window(d, x0, y0, x1, y1, q, n=2, fr='#e9ebec', f=.045, kinds=None, edge='#85888c', w=None):      # m 단위. 창틀·짝·그늘
    X0, Y0, X1, Y1 = S_(x0), S_(y0), S_(x1), S_(y1); t = max(2, S_(f)); d.rectangle((X0 - 3, Y0 - 3, X1 + 3, Y1 + 4), fill=hx(edge)); d.rectangle((X0, Y0, X1, Y1), fill=hx(fr)); w = w or [1 / n] * n; a = X0
    for i, r in enumerate(w): b = a + (X1 - X0) * r; pane(d, a + t, Y0 + t, b - t + (1 if i < len(w) - 1 else 0), Y1 - t, q, kinds[i] if kinds else None); a = b
    d.line((X0 - 3, Y0 - 4, X1 + 3, Y0 - 4), fill=hx('#6d7074'), width=2); d.rectangle((X0 - 4, Y1 + 3, X1 + 4, Y1 + 7), fill=hx('#dadcde')); d.line((X0 - 4, Y1 + 8, X1 + 4, Y1 + 8), fill=hx('#8b8e92'), width=2)
def rail(d, x0, x1, y0, y1, c='#b4b9bd'):                  # 평난간
    X0, X1, Y0, Y1 = S_(x0), S_(x1), S_(y0), S_(y1); [d.line((x, Y0, x, Y1), fill=hx(c), width=2) for x in range(X0, X1 + 1, max(5, S_(.11)))]; d.rectangle((X0 - 2, Y0 - 2, X1 + 2, Y0 + 2), fill=mul(c, 1.14)); d.rectangle((X0 - 2, Y1 - 2, X1 + 2, Y1 + 2), fill=mul(c, .9)); d.line((X0 - 2, Y0 + 3, X1 + 2, Y0 + 3), fill=mul(c, .6))
def louver(d, x0, y0, x1, y1, c='#c9ccd0'): X0, Y0, X1, Y1 = S_(x0), S_(y0), S_(x1), S_(y1); d.rectangle((X0 - 2, Y0 - 2, X1 + 2, Y1 + 2), fill=mul(c, .7)); [(d.rectangle((X0, y, X1, y + 3), fill=hx(c)), d.line((X0, y + 4, X1, y + 4), fill=mul(c, .55))) for y in range(Y0, Y1 - 3, 6)]
def cells(fn, w, bg):                                     # 네 층을 한 장에
    def f(nm, base=False):
        q = random.Random(nm + str(base)); im, d = granite(w, q) if base else siding(w, bg, q)
        for j in range(RW): fn(d, w, j * FH, q, base)
        return im, [w, FH * RW]
    return f
def c_N(d, w, y, q, b): window(d, w * .5 - .52, y + .72, w * .5 + .52, y + 1.9, q, 2, '#f4f5f6', .06, edge='#c9ccd6', kinds=[q.choice('dm'), q.choice('dmt')])
def c_A(d, w, y, q, b):                                   # 흰 발코니 칸: 가운데 창 + 넓은 거실 창
    window(d, .45, y + .55, 2.35, y + 2.28, q, 2, kinds=[q.choice('dm'), q.choice('tt m'.replace(' ', ''))]); rail(d, .42, 2.38, y + 1.45, y + 2.3)
    window(d, 2.95, y + .42, 7.0, y + 2.34, q, 3, kinds=[q.choice('tmd'), 't', q.choice('tmd')], w=[.27, .46, .27]); rail(d, 2.92, 7.03, y + 1.45, y + 2.36)
def c_Am(d, w, y, q, b):
    window(d, w - 2.35, y + .55, w - .45, y + 2.28, q, 2, kinds=[q.choice('ttm'), q.choice('dm')]); rail(d, w - 2.38, w - .42, y + 1.45, y + 2.3)
    window(d, w - 7.0, y + .42, w - 2.95, y + 2.34, q, 3, kinds=[q.choice('tmd'), 't', q.choice('tmd')], w=[.27, .46, .27]); rail(d, w - 7.03, w - 2.92, y + 1.45, y + 2.36)
def c_E(d, w, y, q, b):                                   # 베이지 창 + 아래 진회색 판
    d.rectangle((S_(.3), S_(y + 1.95), S_(w - .25), S_(y + FH) - 3), fill=hx(SPD)); [d.line((S_(.3), S_(y + v), S_(w - .25), S_(y + v)), fill=mul(SPD, .78), width=2) for v in (2.25, 2.55)]
    window(d, .36, y + .5, w - .3, y + 1.92, q, 2); rail(d, .34, w - .28, y + 1.45, y + 1.94)
def c_G(d, w, y, q, b): window(d, w * .5 - .98, y + .62, w * .5 + .98, y + 1.95, q, 2); rail(d, w * .5 - 1.0, w * .5 + 1.0, y + 1.62, y + 1.97)
def c_W(d, w, y, q, b): window(d, w * .5 - .8, y + .66, w * .5 + .8, y + 1.9, q, 2)
def c_T(d, w, y, q, b):                                   # 흰 칸의 작은 창 둘과 홈통
    window(d, w * .5 - 1.05, y + .62, w * .5 - .3, y + 1.95, q, 2, kinds=[q.choice('dm'), q.choice('tm')]); window(d, w * .5 + .25, y + .74, w * .5 + .9, y + 1.62, q, 1); X_ = S_(w * .5 - .03); d.rectangle((X_ - 3, S_(y), X_ + 3, S_(y + FH)), fill=hx('#d3d6da' if not b else '#a09fa4')); d.line((X_ + 4, S_(y), X_ + 4, S_(y + FH)), fill=hx('#9a9da2')); d.rectangle((S_(w * .5 + 1.05), S_(y + .5), S_(w * .5 + 1.2), S_(y + .58)), fill=hx('#7c7f84'))
def c_L(d, w, y, q, b):                                   # 남색 실외기 칸: 창 또는 갤러리
    louver(d, w * .5 - .62, y + .55, w * .5 + .62, y + 1.95, q.choice(['#cfd2d8', '#dfe2e6', '#aeb2ba'])) if q.random() < .5 else (window(d, w * .5 - .66, y + .55, w * .5 + .66, y + 1.3, q, 2, kinds=['d', 'd']), louver(d, w * .5 - .62, y + 1.45, w * .5 + .62, y + 2.0, '#8c90a0'))
def c_V(d, w, y, q, b): window(d, .5, y + .66, 1.95, y + 1.95, q, 2, '#f4f5f6'); window(d, 2.75, y + .95, 3.3, y + 1.65, q, 1, '#f4f5f6')      # 남색 넓은 칸: 창 + 아주 작은 창
def c_H(d, w, y, q, b):                                   # 흰 칸 실외기 갤러리
    window(d, .5, y + .62, w - .5, y + 1.9, q, 2) if int(y / FH) % 2 else louver(d, .55, y + .7, w - .55, y + 1.95, '#dadde1')
def c_K(d, w, y, q, b):                                   # 계단실: 두 칸 세 줄 격자창이 아래위로 이어진다
    x0, x1 = w * .5 - .62, w * .5 + .62; d.rectangle((S_(x0) - 5, S_(y + .12), S_(x1) + 5, S_(y + 2.28)), fill=hx('#43474f')); d.line((S_(x0) - 6, S_(y + 2.3), S_(x1) + 6, S_(y + 2.3)), fill=hx('#8f939b'), width=3)
    for i in range(2):
        for j in range(3):
            a, b_ = x0 + (x1 - x0) * i / 2, y + .16 + j * .7; c = q.choice(['#9fb2c4', '#8ea5b8', '#afc1ce', '#7f97aa', '#bccbd5']); d.rectangle((S_(a) + 3, S_(b_) + 3, S_(a + (x1 - x0) / 2) - 3, S_(b_ + .7) - 3), fill=hx(c)); d.polygon([(S_(a) + 3, S_(b_) + 3), (S_(a) + 24, S_(b_) + 3), (S_(a) + 3, S_(b_) + 30)], fill=mul(c, 1.14)); d.line((S_(a) + 3, S_(b_) + 4, S_(a + (x1 - x0) / 2) - 3, S_(b_) + 4), fill=mul(c, .68), width=2)
    for x in (.02, w - .02): d.line((S_(x), S_(y), S_(x), S_(y + FH)), fill=mul(DRK, .72), width=3)
def c_S(d, w, y, q, b): window(d, w * .5 - .5, y + .7, w * .5 + .5, y + 1.55, q, 2, '#f4f5f6', kinds=['t', 'd'])
def ribbon(wall, band, n):                                # 금호로 쪽 띠창: 진회색 창틀, 창 사이 밝은 기둥
    def fn(d, w, y, q, b):
        bc = band if not b else None
        if bc: d.rectangle((0, S_(y), S_(w), S_(y + FH)), fill=hx(bc)); [d.line((0, S_(y + v), S_(w), S_(y + v)), fill=mul(bc, .86), width=2) for v in (.14, 2.12, 2.5, FH - .02)]
        cw = .55; d.rectangle((0, S_(y), S_(cw), S_(y + FH)), fill=hx(wall) if not b else hx(GRL[1])); [d.line((0, S_(y + v), S_(cw), S_(y + v)), fill=mul(wall, .84), width=2) for v in (.95, 1.9, FH - .02)]
        ks = [q.choices('gmd', [6, 2, 1])[0] for _ in range(n)]; q.random() < .8 and ks.__setitem__(q.randrange(n), 'd'); window(d, cw + .16, y + .5, w - .16, y + 1.92, q, n, '#4a4d52', .035, ks, '#3b3e43'); d.rectangle((S_(cw + .12), S_(y + 1.96), S_(w - .12), S_(y + 2.03)), fill=hx('#55585c'))
    return fn
W_ = {'N': (2.4, c_N, NAV), 'A': (7.45, c_A, WHT), 'Am': (7.45, c_Am, WHT), 'E': (2.75, c_E, BEI), 'G': (3.0, c_G, BEI), 'W': (2.7, c_W, BEI), 'Ww': (2.9, c_W, WHT), 'T': (3.2, c_T, WHT), 'L': (2.4, c_L, NAV), 'V': (4.3, c_V, NAV), 'H': (2.9, c_H, WHT), 'K': (4.6, c_K, DRK), 'Sb': (2.6, c_S, BEI), 'R3': (4.2, ribbon(BEI, TAU, 3), TAU), 'R5': (6.6, ribbon(BEI, TAU, 5), TAU), 'Q3': (4.6, ribbon(WHT, WHT, 3), WHT), 'Q5': (6.6, ribbon(WHT, WHT, 5), WHT)}
WD = {k: v[0] for k, v in W_.items()}
def soft(im, s): q = random.Random(s); n = Image.effect_noise(im.size, 9).convert('L'); return Image.blend(im, Image.merge('RGB', (n, n, n)), .03)
def skins():
    T = {}
    for k, (w, fn, bg) in W_.items(): f = cells(fn, w, bg); T['f' + k] = f(k); T['f' + k + 'b'] = f(k, True)
    for k, c in (('w', WHT), ('g', BEI), ('n', NAV), ('d', DRK), ('t', TAU)): q = random.Random(k); T['p' + k] = siding(4.0, c, q)[0], [4.0, FH * RW]
    q = random.Random(3); T['pb'] = granite(7.2, q)[0], [7.2, FH * RW]; T['pbl'] = granite(7.2, q, GRL, 1.2, .57)[0], [7.2, FH * RW]; T['pbd'] = granite(4.8, q, ['#8d8d92', '#86868b', '#949499'])[0], [4.8, FH * RW]
    # 상가 벽: 큰 화강석 판, 문주: 버너구이 진회색 화강석과 세로 골 안감
    T['tile'] = granite(9.6, q, ['#bfc1c7', '#b9bbc1', '#c5c7cc', '#b4b6bd'], 1.2, .6, 4.8)[0], [9.6, 4.8]
    im = Image.new('RGB', (512, 512), hx('#77777b')); p = im.load(); r = random.Random(8)
    for _ in range(90000): x, y = r.randrange(512), r.randrange(512); p[x, y] = mul('#77777b', r.choice([.55, .68, .82, 1.15, 1.35, 1.6]))
    im = im.filter(ImageFilter.GaussianBlur(.6)); d = ImageDraw.Draw(im); [d.line((x, 0, x, 512), fill=hx('#4e4e52'), width=2) for x in (0, 256)]; [d.line((0, y, 512, y), fill=hx('#4e4e52'), width=2) for y in (0, 170, 341)]; T['flame'] = im, [2.4, 1.8]
    im = Image.new('RGB', (256, 256), hx('#a9a1a1')); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 9, 256), fill=hx('#7f7878')), d.rectangle((x + 10, 0, x + 14, 256), fill=hx('#bdb6b6'))) for x in range(0, 256, 32)]; T['rib'] = im, [2.0, 1.2]
    return {k: (soft(im, 1), s) for k, (im, s) in T.items()}
if __name__ == '__main__':
    T = skins(); P = Image.new('RGB', (2000, 1500), (70, 70, 70)); x = y = 0
    for k, (im, s) in T.items():
        im = im.resize((int(im.width * .5), int(im.height * .5))); 
        if x + im.width > 2000: x, y = 0, y + 375
        P.paste(im, (x, y)); ImageDraw.Draw(P).text((x + 3, y + 3), k, fill='red'); x += im.width + 4
    P.save('/home/claude/w/tex.jpg', quality=90)
