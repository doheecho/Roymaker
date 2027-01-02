# 무늬와 간판 그림. 모두 코드로 그린다(사진을 쓰지 않음)
import numpy as np, os
from math import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from kit import TEX, COLS
HERE = os.path.dirname(os.path.abspath(__file__)); FD = '/usr/share/fonts/opentype/noto/'; FN = lambda n, s: ImageFont.truetype(FD + n, s, index=1)      # Noto CJK(OFL) 한국어 글꼴
R = np.random.default_rng(7); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def noise(n, c, a):                                     # 이음매 없는 얼룩
    o = np.zeros((n, n))
    for k, w in zip(c, a):
        g = R.normal(size=(k, k)); t = np.linspace(0, k, n, endpoint=False); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % k; X = g[:, i] * (1 - f) + g[:, j] * f; o += w * (X[i] * (1 - f)[:, None] + X[j] * f[:, None])
    return o
def img(A): return Image.fromarray(np.uint8(np.clip(A, 0, 255)))
def flat(c, n=256, k=(6, 24, 90), a=(5, 5, 7)): return rgb(c)[None, None] + noise(n, k, a)[..., None]
def put(n, A, w, h=None, ro=.92, **op): TEX[n] = (A if isinstance(A, Image.Image) else img(A), w, h or w, ro, op)
def blocks(c, n, rows, cols, gap, gc, var=9, shift=.5, seedcol=None):
    A = flat(c, n); rh, cw = n / rows, n / cols
    for r in range(rows):
        for k in range(cols):
            x0 = int((k + (shift if r % 2 else 0)) * cw); t = R.normal() * var; col = np.array(seedcol[R.integers(len(seedcol))]) if seedcol else np.zeros(3); xs = (np.arange(x0, x0 + int(round(cw)))) % n; A[int(r * rh):int((r + 1) * rh)][:, xs] += t + col
            A[int(r * rh):int((r + 1) * rh)][:, [(x0 + g) % n for g in range(gap)]] = rgb(gc)
        A[int(r * rh):int(r * rh) + gap] = rgb(gc)
    return A
def rubble(c, n=512, k=46, gc='#4d463c', tone=18):       # 막돌·성돌 쌓기
    rows = 9; A = flat(c, n, a=(5, 7, 11)); y = 0; rh = n / rows; D = ImageDraw.Draw(M := Image.new('L', (n, n), 0)); T = np.zeros((n, n, 3))
    for r in range(rows):
        x = -R.uniform(0, 60); 
        while x < n:
            w = R.uniform(.9, 1.9) * rh; q = [(x + 3 + R.uniform(0, 5), y + 3 + R.uniform(0, 5)), (x + w - 3 - R.uniform(0, 5), y + 3 + R.uniform(0, 5)), (x + w - 3 - R.uniform(0, 4), y + rh - 2 - R.uniform(0, 4)), (x + 3 + R.uniform(0, 4), y + rh - 2 - R.uniform(0, 4))]
            for dx in (0, -n, n): D.polygon([(a + dx, b) for a, b in q], 255)
            m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m); [d.polygon([(a + dx, b) for a, b in q], 255) for dx in (0, -n, n)]; T[np.array(m) > 0] = R.normal() * tone + np.array((R.normal() * 5, R.normal() * 2, -R.normal() * 5)); x += w
            if x > n - rh * .6: break
        y += rh
    m = np.array(M.filter(ImageFilter.GaussianBlur(1.2)), float)[..., None] / 255; return (A + T) * m + rgb(gc) * (1 - m)
put('gran', blocks('#b9b4aa', 512, 6, 4, 2, '#8d887e', 6), 3.6, 3.6); put('paver', blocks('#a9a7a1', 512, 12, 6, 2, '#85827b', 7), 3.2, 3.2); put('brick', blocks('#b98f78', 512, 24, 12, 2, '#8d6a58', 9, seedcol=[(0, 0, 0), (12, -4, -8), (-14, -8, -4)]), 2.4, 2.4)
put('pave', flat('#a49a8b', a=(5, 6, 11)), 3.4); put('asph', flat('#56575a', a=(3, 3, 9)), 5); put('dirt', flat('#b59c78', a=(7, 8, 11)), 4); put('sand', flat('#cdb994', a=(5, 6, 8)), 4); put('earth', flat('#a88a63', a=(9, 9, 12)), 4); put('gravel', flat('#8f8d88', k=(40, 90, 128), a=(8, 10, 12)), 2)
put('grass', flat('#73844c', a=(6, 7, 10)), 6); put('lawn', flat('#9b9a68', a=(7, 7, 9)), 7); put('dry', flat('#a59866', a=(7, 7, 10)), 7)
F = flat('#4c5436', a=(8, 8, 11)); g = noise(256, (7, 17, 40), (1, .8, .6)); F += np.where(g > .35, 1, 0)[..., None] * np.array((-9, 3, -3)); put('forest', F, 8)
put('conc', flat('#c2beb4', a=(4, 4, 5)), 5); put('wallst', rubble('#8b8577'), 6.4, 6.4); put('fort', rubble('#c0aa86', gc='#6b5a42', tone=14), 5.2, 5.2); put('fortnew', blocks('#cfc6b4', 512, 8, 5, 3, '#9a907d', 8), 4.8, 4.8)
W_ = blocks('#8d6b4c', 256, 1, 8, 2, '#4f3a28', 9, 0); put('deck', W_, 1.28, 2.56); put('deckg', blocks('#9c9a94', 256, 1, 8, 2, '#66645f', 6, 0), 1.28, 2.56); put('wood', flat('#8a6446', a=(7, 7, 8)), 2)
put('stepg', flat('#b3ada1', a=(5, 6, 9)), 3); put('rock', flat('#8d887d', a=(12, 12, 13)), 5)
def giwa():
    n = 256; A = np.zeros((n, n, 3)) + rgb('#4b4e52'); x = np.arange(n); p = (x % 32) / 32; A += (np.cos(p * 2 * pi) * 26)[None, :, None]; A[::32] -= 20; A += noise(n, (20, 64), (4, 5))[..., None]; return A
put('stone', flat('#c4ae8c', k=(3, 9, 40), a=(13, 11, 10)), 2.6)
put('giwa', giwa(), 2.6, 2.6, .8); put('dan', flat('#8c3b2c', a=(4, 4, 5)), 2); put('plas', flat('#ece6d8', a=(2, 3, 3)), 3)
# 안중근의사기념관: 세로 골 유리(U글라스)
def uglass(c, k):
    n = 256; A = np.zeros((n, n, 3)) + rgb(c); p = (np.arange(n) % 16) / 16; A += (np.sin(p * 2 * pi) * 9 + np.where(p < .1, -16, 0))[None, :, None]; A += (np.linspace(10, -12, n))[:, None, None]; A += noise(n, (4, 9), (k, k))[..., None]
    for y in (84, 168): A[y:y + 3] += rgb('#f2f6f4') * .12
    return A
put('ugl', uglass('#a9cbc4', 4), 4.2, 9.6, .35); put('uclear', uglass('#5f8a8c', 7), 4.2, 9.6, .2)
# 유적전시관 지붕: 골진 반투명 판
n = 256; A = np.zeros((n, n, 3)) + rgb('#eef1f1'); A += (np.cos(np.arange(n) / n * 2 * pi * 12) * 7)[None, :, None]; A[:, ::64] -= 18; put('roofc', A, 4.8, 4.8, .5, double=True)
# 남산도서관 유리띠(초록 유리 + 흰 창틀)·벽돌·세로살
def glassband():
    im = Image.new('RGB', (512, 128), '#3f6f66'); d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(2): v = R.integers(-14, 16); c = tuple(int(q + v) for q in (70, 118, 108)) if j else tuple(int(q + v) for q in (52, 92, 86)); d.rectangle((i * 64 + 2, j * 44 + (0 if j == 0 else -2), i * 64 + 61, 42 if j == 0 else 127), fill=c)
        d.rectangle((i * 64, 0, i * 64 + 2, 127), fill='#dfe3e0'); 
    d.rectangle((0, 41, 511, 43), fill='#dfe3e0'); d.rectangle((0, 0, 511, 2), fill='#c7ccc8'); d.rectangle((0, 124, 511, 127), fill='#c7ccc8'); return im
put('lglass', glassband(), 9.6, 2.5, .25); put('bbrick', blocks('#8a4f3c', 512, 32, 12, 2, '#a08c7c', 9, seedcol=[(0, 0, 0), (10, 2, 0), (-12, -6, -4)]), 2.6, 2.4); put('groof', flat('#6f9b78', a=(4, 5, 5)), 6); put('troof', flat('#4fa39a', a=(3, 3, 4)), 6)
def books():
    im = Image.new('RGB', (1024, 192), '#3a3530'); d = ImageDraw.Draw(im); x = 2; P = ['#8c3f33', '#c9b27c', '#e6ddc8', '#5b6d78', '#a8593c', '#d8c9a4', '#6f4a3a', '#b9a58a', '#394a55', '#cf9a5a', '#efe8d8', '#7c8a6b']
    while x < 1020: w = int(R.integers(16, 38)); h = int(R.integers(0, 22)); c = P[R.integers(len(P))]; d.rectangle((x, 6 + h, x + w - 3, 186), fill=c); d.rectangle((x, 30 + h, x + w - 3, 34 + h), fill='#2f2a26'); x += w
    return im
put('books', books(), 12, 2.3, .8)
# ── 간판 ── 이름: (글줄, 바탕, 글자색, 크기…)
def sign(n, w, h, draw, bg=None, px=110, ro=.7):
    im = Image.new('RGBA' if bg is None else 'RGB', (int(w * px), int(h * px)), (0, 0, 0, 0) if bg is None else bg); draw(ImageDraw.Draw(im), *im.size); op = dict(clamp=True); 
    if bg is None: op['mask'] = True
    TEX[n] = (im, w, h, ro, op)
def ct(d, x, y, t, f, c, a='mm', mw=None):
    while mw and f.getlength(t) > mw: f = f.font_variant(size=f.size - 1)
    d.text((x, y), t, font=f, fill=c, anchor=a)
NB, NM, N7 = 'NotoSansCJK-Black.ttc', 'NotoSerifCJK-Bold.ttc', 'NotoSansCJK-Bold.ttc'
sign('s_lib', 15, 1.5, lambda d, w, h: (ct(d, w * .2, h * .5, '서울특별시교육청', FN(N7, int(h * .5)), '#f4f2ea', mw=w * .36), ct(d, w * .68, h * .5, '남 산 도 서 관', FN(NB, int(h * .82)), '#f8f6ee', mw=w * .56)), '#a29a74', 70)
sign('s_lib2', 7.5, 1.1, lambda d, w, h: (ct(d, w * .22, h * .5, '서울특별시교육청', FN(N7, int(h * .34)), '#2b6cb0', mw=w * .4), ct(d, w * .7, h * .5, '남산도서관', FN(NB, int(h * .8)), '#2c4a7c', mw=w * .54)), None, 90)
sign('s_ahn', 5.2, .9, lambda d, w, h: ct(d, w / 2, h / 2, '안중근의사기념관', FN(NM, int(h * .68)), '#2b2b2b', mw=w * .95), None, 110)
def board(n, ti, L, w=2.2, h=1.5, bg='#3d4a43', en=''):
    def f(d, W, H):
        d.rectangle((6, 6, W - 7, H - 7), outline='#cfd6cf', width=2); ct(d, W / 2, H * .17, ti, FN(NB, int(H * .15)), '#ffffff', mw=W * .9); en and ct(d, W / 2, H * .29, en, FN(N7, int(H * .065)), '#c9d8cc')
        for i, t in enumerate(L): ct(d, W * .07, H * (.42 + i * .115), t, FN(N7, int(H * .078)), '#eef2ec', 'lm', W * .88)
    sign(n, w, h, f, bg, 150)
board('b_bb', '백범광장', ['↑ 안중근의사기념관 250m', '↑ 한양도성 유적전시관 350m', '↑ N서울타워 1.1km', '← 회현역 · 숭례문'], en='Baekbeom Square'); board('b_top', '남산공원', ['→ 한양도성 유적전시관', '→ N서울타워 (계단길)', '← 안중근의사기념관', '↓ 남산도서관 · 소월로'], en='Namsan Park'); board('b_climb', '한양도성 순성길', ['↑ 잠두봉 전망대 120m', '↑ N서울타워 550m', '계단이 이어지는 길이에요', '성곽을 따라 올라가세요'], en='Seoul City Wall Trail', bg='#5a4632')
board('b_exh', '한양도성 유적전시관', ['땅속에 묻혀 있던 한양도성 성벽을', '발굴한 모습 그대로 보여 주는 곳', '태조 · 세종 · 숙종 때 쌓은 돌이', '어떻게 다른지 살펴보세요'], 2.4, 1.5, '#4a4640', 'Hanyangdoseong Archaeological Site'); board('b_jam', '잠두봉 전망대', ['누에 머리를 닮은 봉우리라서', '잠두봉(蠶頭峰)이라고 불러요', '서울 도심이 한눈에 보입니다'], en='Jamdubong Peak', bg='#5a4632'); board('b_fount', '남산 분수대 터', ['옛 남산식물원 앞 분수대 자리'], 1.5, 1, '#4a4640'); board('b_jos', '조선신궁 배전 터', ['일제강점기 건물의 기초가', '발굴된 자리'], 1.5, 1, '#4a4640')
sign('s_info', 4.4, .6, lambda d, w, h: ct(d, w / 2, h / 2, '한양도성유적전시관 안내센터', FN(NB, int(h * .62)), '#ffffff', mw=w * .94), '#3f4a52', 120); sign('s_ho', 1.9, .75, lambda d, w, h: ct(d, w / 2, h / 2, '好 賢 堂', FN(NM, int(h * .62)), '#f2ead6'), '#2c2620', 140)
for k, t in dict(k_kim='백범 김구 선생 상', k_lee='성재 이시영 선생 상', k_yu='김유신 장군 상').items(): sign(k, 2.2, .5, lambda d, w, h, t=t: ct(d, w / 2, h / 2, t, FN(NM, int(h * .6)), '#2e2a24', mw=w * .92), '#c9c4b8', 130)
COLS.update(white=(.6, 0, 1), paint=(.8, 0, 1), metal=(.4, .5, 1), bronze=(.5, .35, 1), glass=(.1, .1, .38), dglass=(.15, .2, 1), leaf=(.95, 0, 1), line=(.9, 0, 1))
if __name__ == '__main__':
    K = list(TEX); W = Image.new('RGB', (8 * 210, (len(K) + 7) // 8 * 210), 'white')
    for i, k in enumerate(K): im = TEX[k][0].convert('RGBA'); im.thumbnail((200, 200)); W.paste(im, (i % 8 * 210, i // 8 * 210), im)
    W.save('/home/claude/work/tex.png')
