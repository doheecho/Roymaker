# 무늬와 간판. 상호·전화번호·바탕색·글자색은 거리뷰 사진대로, 글자는 비슷한 공개 글꼴로 쓴다.
# 상표 도안(로고 그림)은 넣지 않는다 — hyver_sign_editor.html에서 이미지로 바꾼다
import os, io, random, importlib.util
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bs_btex', os.path.join(H_, '../make_byeoksan/btex.py')); b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b)
G, W, noise, blocks, hx, TT = b.G, b.W, b.noise, b.blocks, b.hx, b.TT
N = lambda s, col, w=.8, f='g9', cx=.5, cy=.5, **k: TT(s, f, col, cx, cy, w, None, **k)      # 글꼴 제 비율대로
LG = 560, 133                                            # 1층 간판(4m × 0.95m)
NV = '#20356f'
b.SIGNS = {
 # 1층(서쪽 GS25 모퉁이 → 동쪽 주차장 입구)
 'sinsang': (*LG, '#d9d6e2', [N('신상미싱·부속', '#5a4f86', .66, 'g8', cx=.58, cy=.46), N('SHIN SANG', '#7c74a0', .14, 'g7', cx=.13, cy=.8)], [('e', '#8f86b8', .13, .42, .22)]),
 'hana1': (*LG, '#23262b', [N('하나부동산', '#e9d24a', .7, 'g9', cx=.54)], [('r', '#f3f4f2', .03, .2, .13, .8)]), 'dream': (*LG, '#1f4a2c', [N('드림공인중개사', '#f0d83c', .78, 'g9', cx=.55)], [('r', '#e9b93a', 0, .86, 1, 1)]), 'mind': (*LG, '#24272c', [N('TOO MUCH MIND', '#e8e9ea', .72, 'mo6')], []),
 'maum': (*LG, '#f4f3ef', [N('마음, 미술교습소', '#2a2826', .6, 'mjb', cy=.4), N('Maum, Art Studio', '#4a4642', .4, 'mjb', cy=.76)], [('e', '#2a2826', .09, .5, .16), ('e', '#2a2826', .91, .5, .16)]), 'pasta': (*LG, '#1d2147', [N('파스타입니다.', '#e6d9a4', .7, 'yeon', cy=.5)], []),
 'yeon': (*LG, '#3a3d43', [N('연인테리어디자인', '#d8452e', .8, 'g9', cy=.42)], [('r', '#7fb0a0', .02, .76, .98, .96)]), 'seojun': (*LG, '#e8ebee', [N('서준마크', '#33373d', .5, 'g8')], []), 'voice': (760, 180, '#f5f6f7', [N('보이스밸런스', '#1d1d20', .42, 'bhs', cx=.74, cy=.52), N('발성음성센터', '#3a3d44', .2, 'g8', cx=.22, cy=.62), N('vocal & voice company', '#6f7480', .26, 'g5', cx=.27, cy=.32)], [('e', '#e88fa8', .06, .4, .14), ('e', '#7fb4d8', .09, .4, .14)]), 'jjim': (*LG, '#a8125e', [N('다비로 찜닭', '#f7e6ee', .56, 'jua', cx=.56)], [('e', '#f7e6ee', .14, .5, .28)]),
 'voicew': (900, 300, '#d9678e', [N('호흡 및 발성장애', W, .5, 'g7', cx=.3, cy=.22), N('음 성 치 료', W, .4, 'g8', cx=.3, cy=.5), N('뮤지컬 · 성악 · 스피치', W, .32, 'g7', cx=.8, cy=.4)], [('p', '#4fa3b4', [(.62, 0), (1, 0), (1, 1), (.44, 1)])]),
 # 2층
 'gs25': (1300, 130, None, [N('GS25', '#f4f6f8', .2, 'fib', sh='#26343e')], [('r', '#5fb4e0', 0, .22, .36, .5), ('r', '#f2f5f7', 0, .5, .36, .6), ('r', '#3f86c4', 0, .6, .36, .74), ('r', '#5fb4e0', .64, .22, 1, .5), ('r', '#f2f5f7', .64, .5, 1, .6), ('r', '#3f86c4', .64, .6, 1, .74)]), 'gswin': (900, 250, '#8fd0dc', [N('FRESH  FRIENDLY  FUN', '#4f9fb4', .8, 'mo5', cy=.5)], [('r', '#2a2c30', .245, 0, .255, 1), ('r', '#2a2c30', .495, 0, .505, 1), ('r', '#2a2c30', .745, 0, .755, 1)]),
 'hana2': (420, 200, '#eef0f2', [N('하나', '#33408f', .3, 'g9', cx=.28, cy=.36), N('부동산', '#c9302c', .42, 'g9', cx=.7, cy=.36), N('매매·전세·월세', '#33408f', .7, 'g7', cy=.78)], []), 'hanav': (100, 420, '#e8d23a', [TT('하나부동산', 'g9', '#8a2f7a', .5, .5, .7, .88, v=1)], []),
 'susun': (420, 200, '#dfe9ee', [N('수선', '#33408f', .5, 'g9', cy=.5)], [('e', '#d83a5e', .5, .5, .3), ('e', '#dfe9ee', .5, .5, .22)]), 'emath': (420, 200, '#f1f2f4', [N('해법수학', '#2c2f6c', .62, 'g9', cx=.58, cy=.38), N('초·중 수학', '#2c2f6c', .5, 'g8', cy=.8)], [('e', '#d8307a', .16, .38, .16), ('r', '#2c2f6c', 0, .62, 1, .65)]), 'sherpa': (420, 200, '#f3f4f6', [N('셀파수학교실', '#26315f', .76, 'g8', cy=.4)], [('r', '#4a3f86', 0, .8, 1, 1)]), 'mirae': (640, 200, '#cfe6ea', [N('미래엔', '#2f5fae', .26, 'g8', cx=.2, cy=.36), N('영어', '#7fbf4a', .24, 'g9', cx=.48, cy=.36), N('초·중·고 영어전문', '#2f7a9a', .36, 'g7', cx=.8, cy=.36)], [('r', '#2c2f6c', 0, .8, 1, 1)]),
 'nail': (640, 150, '#f4f4f3', [N('네일 강서윤', '#1f1e1d', .74, 'mjb', bold=.03)], []), 'piano': (640, 120, None, [N('하이베르피아노', '#c9a65a', .8, 'yeon', sh='#1f1c18')], [('r', '#7fc4c0', .0, .86, 1, .98)]), 'pianow': (560, 160, '#5a4a40', [N('피 아 노', '#d85a9a', .3, 'jua', cy=.76)], [('r', '#efe9dc', .02, .08, .23, .5), ('r', '#efe9dc', .27, .08, .48, .5), ('r', '#efe9dc', .52, .08, .73, .5), ('r', '#efe9dc', .77, .08, .98, .5)]), 'design': (700, 150, '#b9a6c8', [N('DESIGN HOLIC', '#5a6a6a', .5, 'mo6', cx=.32)], []), 'hana3': (800, 130, '#1d1f23', [N('하나공인중개사', '#e9d24a', .72, 'g9', cx=.56, cy=.42)], [('r', '#e9d24a', 0, .8, 1, 1), ('r', '#dfe6ea', .03, .16, .13, .7)]),
 # 벽 간판
 'bella': (620, 150, '#f4eef2', [N('Bella English', '#a24a8a', .56, 'nu', cx=.42, cy=.42)], [('e', '#e2574c', .06, .4, .16), ('e', '#8cc45a', .1, .5, .14), ('r', '#e9dc4a', 0, .8, 1, 1)]), 'kim': (420, 130, '#f1f0f2', [N('김샘수학', '#33363f', .62, 'g9', cx=.6, cy=.44)], [('r', '#b8262c', .05, .14, .24, .72), ('r', '#2c2f6c', 0, .8, 1, 1)]), 'mumm': (420, 150, '#f0a878', [N('뮤엠영어', '#3a2f2a', .56, 'g9', cx=.42)], [('r', '#2a2624', .74, .24, .94, .76)]), 'dreamw': (420, 190, '#e8dc4a', [N('드림공인중개사', '#2f7a4a', .86, 'g9', cy=.34)], [('r', '#d83a5e', 0, .66, 1, 1)]), 'maumw': (420, 170, '#f4f3ef', [N('마음, 미술교습소', '#2a2826', .84, 'mjb', cy=.4)], [('r', '#2a3050', 0, .74, .62, 1)]),
 'dirh': (420, 170, '#e9dc4a', [N('하나부동산', '#1f1e1d', .72, 'g9', cx=.56, cy=.42)], [('r', '#1f1e1d', 0, .76, 1, 1)]), 'dirm': (420, 170, '#f4f0f2', [N('해법수학', '#1f2a66', .6, 'g9', cx=.62, cy=.46)], [('e', '#d8307a', .18, .46, .24), ('r', '#c9265e', 0, .8, 1, 1)]), 'dirp': (420, 170, '#f0a43a', [N('하이베르 피아노', '#7a2f2a', .82, 'jua', cy=.44)], []), 'dirl': (520, 190, '#4f8fd0', [N('삼성세탁소', '#f0dc3a', .84, 'g9', cy=.46)], []), 'dirg': (560, 190, '#eef2f4', [N('GS25', '#4fa8c0', .36, 'fib', cx=.32), N('Lifestyle Platform', '#5a8a9a', .3, 'mo5', cx=.74)], []), 'gsv': (150, 700, '#1f4f9c', [N('GS25', W, .8, 'fib', cy=.16), N('GS Pay.', W, .6, 'mo6', cy=.4), N('CAFE25', W, .6, 'mo6', cy=.52), N('WINE25', W, .6, 'mo6', cy=.64), N('CHICKEN25', W, .72, 'mo6', cy=.86)], []),
 # 안내 글씨(바꾸지 않음)
 'raemian': (900, 110, None, [N('R A E M I A N', '#e9ecee', .96, 'mjb', sh='#6a6d70')], []), 'p3': (760, 110, None, [N('OUT', '#eef0f0', .15, 'mo6', cx=.24, bold=.02), N('P3', '#eef0f0', .08, 'mo6', cx=.52, bold=.02), N('IN', '#eef0f0', .06, 'mo6', cx=.72, bold=.02), N('제한높이 2.3m', '#eef0f0', .14, 'g7', cx=.92)], [('e', '#e8e9ea', .1, .5, .34), ('e', '#c8302c', .1, .5, .3), ('r', '#e8e9ea', .08, .42, .12, .58), ('e', '#e8e9ea', .79, .5, .3), ('l', '#2f7a5a', .1, [(.79, .3), (.79, .7)])]), 'ptun': (760, 110, None, [N('OUT', '#eef0f0', .15, 'mo6', cx=.26, bold=.02), N('P', '#eef0f0', .045, 'mo6', cx=.5, bold=.02), N('IN', '#eef0f0', .06, 'mo6', cx=.68, bold=.02), N('제한높이 4.2m', '#eef0f0', .14, 'g7', cx=.91)], [('e', '#e8e9ea', .12, .5, .34), ('e', '#c8302c', .12, .5, .3), ('r', '#e8e9ea', .1, .42, .14, .58), ('e', '#e8e9ea', .77, .5, .3), ('l', '#2f7a5a', .1, [(.77, .3), (.77, .7)])]),
 'comm': (760, 80, None, [N('COMMUNITY  CENTER', '#e6e7ea', .96, 'mo5', bold=.01)], []), 'gym': (300, 120, '#c99a3a', [N('골프 · 헬스 · GX', '#4a2f1a', .84, 'g8')], []), 'only': (900, 150, '#eee7b8', [N('외부차량 출입금지 (상가 전용 주차장)', '#a03a7a', .92, 'g9', cy=.4)], [('r', '#5a4fa0', 0, .74, 1, 1)]), 'slow': (700, 200, '#f0dc3a', [N('단지내 20km/h 서행', '#24243a', .74, 'g9', cx=.57, cy=.46)], [('e', '#c8302c', .1, .48, .34), ('e', '#f4f4f0', .1, .48, .26), ('b', '#c8302c', 0, 0, .995, .99, .05, .01)]), 'slow2': (200, 200, '#f0d83a', [N('단지내', '#24243a', .6, 'g9', cy=.58), N('서행', '#b8265e', .44, 'g9', cy=.82)], [('p', '#c8302c', [(.5, .08), (.72, .42), (.28, .42)]), ('p', '#f4f4f0', [(.5, .17), (.64, .38), (.36, .38)])]),
 'secu': (560, 90, '#2a2c30', [N('경비실', '#e8e9ea', .3, 'g8', cx=.5)], []), 'height': (700, 60, '#f3f3ee', [G('차고높이제한 2.3M', '#c8372c', .8, .74)], []), 'board': (300, 200, '#2c4a7c', [], [('r', '#f0f2f4', .06, .1, .94, .9), ('r', '#c9d4e0', .12, .2, .46, .8), ('r', '#e6d8b8', .54, .2, .88, .5)]), 'recyc': (620, 110, '#2a6f4a', [N('재활용품 분리수거장', W, .84, 'g8')], []),
}
for i, (c_, col) in enumerate(zip('리틀포도나무', ('#3f9fc0', '#3f9fc0', '#8a3fa0', '#8a3fa0', '#8a3fa0', '#a03f8a'))): b.SIGNS[f'kid{i}'] = (120, 120, None, [N(c_, col, .5, 'yeon', cy=.52)], [('b', '#7fb4a8' if i > 1 else '#b8a070', .1, .1, .9, .9, .045, 0)])
for k_, t_ in dict(l101='4·3  101  2·1', l103='4·3  103  2·1', l111='1  111  2', l113='1·2  113  3·4').items(): b.SIGNS[k_] = (420, 70, '#4a494d', [N(t_, '#e9eaec', .74 if len(t_) > 10 else .5, 'mo6')], [])
b.SIGNS['opin'] = (760, 100, None, [N('OUT', '#eef0f0', .15, 'mo6', cx=.17, bold=.02), N('P', '#eef0f0', .06, 'mo6', cx=.5, bold=.02), N('IN', '#eef0f0', .08, 'mo6', cx=.8, bold=.02)], [('e', '#e8e9ea', .04, .22, .11, .78), ('e', '#c8302c', .045, .27, .105, .73)])
b.SIGN2 = {}; b.FIXED = {'raemian', 'opin', 'p3', 'ptun', 'comm', 'gym', 'only', 'slow', 'slow2', 'secu', 'height', 'board', 'recyc', 'l101', 'l103', 'l111', 'l113', *(f'kid{i}' for i in range(6))}; SHOPC = b.SHOPC; NAME = {}; sname = lambda k: NAME.get(k) or b.sname(k)
def glass(w=512, h=256, c=(120, 150, 152, 120), t=(170, 196, 198, 110)):
    im = Image.new('RGBA', (w, h), c); d = ImageDraw.Draw(im); d.polygon([(0, 0), (w * .5, 0), (w * .2, h), (0, h)], fill=t); d.rectangle((0, 0, w, 9), fill=(196, 200, 200, 255)); d.rectangle((0, 0, 7, h), fill=(110, 116, 118, 255)); d.rectangle((0, h - 12, w, h), fill=(96, 100, 102, 255)); return im
def shopf(s=1, fr='#1f2224', gl=('#39474c', '#43535a', '#2e3a3f'), warm=.4):      # 가게 유리문(안쪽 불빛·물건)
    q = random.Random(s); im = Image.new('RGB', (640, 448), hx(fr)); d = ImageDraw.Draw(im); w = 640 / 4
    for i in range(4):
        x = i * w; c = hx('#8a7448' if q.random() < warm else q.choice(gl)); d.rectangle((x + 6, 96, x + w - 6, 438), fill=c); d.rectangle((x + 6, 8, x + w - 6, 86), fill=tuple(int(v * .8) for v in c)); d.polygon([(x + 6, 96), (x + w * .7, 96), (x + 6, 340)], fill=tuple(min(255, v + 14) for v in c))
        for _ in range(4): a = q.uniform(x + 8, x + w - 50); e = q.uniform(150, 390); d.rectangle((a, e, a + q.uniform(14, 40), e + q.uniform(14, 44)), fill=hx(q.choice(['#d9c9a8', '#b8603a', '#c9d2d4', '#e6dfd0', '#7a8f5a', '#caa24a', '#5a6c74'])))
        for _ in range(2): a = q.uniform(x + 12, x + w - 24); d.ellipse((a, 104, a + 12, 112), fill=hx('#fff3cf'))
        if i == 1: d.rectangle((x + w - 20, 230, x + w - 14, 310), fill=hx('#c9cccd'))
    return noise(im, 3, s)
def win(n, fr='#b9bdbf', gl=('#9fb0bb', '#8ea3b0', '#aebcc4', '#93a6b2'), low=True, s=1):   # 상가 위층 창(칸막이 n)
    q = random.Random(s); im = Image.new('RGB', (n * 96, 224), hx(fr)); d = ImageDraw.Draw(im)
    for i in range(n):
        x = i * 96; c = hx(q.choice(gl)); d.rectangle((x + 4, 5, x + 91, 160 if low else 218), fill=c); d.polygon([(x + 4, 5), (x + 70, 5), (x + 4, 120)], fill=tuple(min(255, v + 16) for v in c)); [d.line((x + 4, y, x + 91, y), fill=tuple(int(v * .93) for v in c)) for y in range(12, 90 if q.random() < .5 else 14, 7)]
        if low: d.rectangle((x + 4, 168, x + 91, 218), fill=tuple(int(v * .88) for v in c))
    return noise(im, 3, s)
def cwall(w=512, h=512, s=3):                            # 곡면 유리벽
    q = random.Random(s); im = Image.new('RGB', (w, h), hx('#c3c8cc')); d = ImageDraw.Draw(im)
    for i in range(4):
        for j, (a, e) in enumerate(((0, .1), (.1, .72), (.72, 1))): c = hx(q.choice(['#4f7f9f', '#5a8aa8', '#46738f', '#6b98b2'] if j < 2 else ['#3f6780', '#4a7590'])); d.rectangle((i * w / 4 + 4, a * h + 4, (i + 1) * w / 4 - 4, e * h - 4), fill=c); d.polygon([(i * w / 4 + 4, a * h + 4), (i * w / 4 + w * .16, a * h + 4), (i * w / 4 + 4, a * h + (e - a) * h * .7)], fill=tuple(min(255, v + 22) for v in c))
    return noise(im, 3, 5)
def slats(c0, c1, n=8, s=13):
    q = Image.new('RGB', (128, 256), hx(c0)); d = ImageDraw.Draw(q); [d.rectangle((0, y * 256 / n, 128, y * 256 / n + 256 / n * .3), fill=hx(c1)) for y in range(n)]; return noise(q, 3, s)
def textures():
    o, cell = b.textures(); T = {}; f = lambda c: Image.new('RGB', (256, 256), hx(c)); R = random.Random
    T['gran'] = noise(noise(blocks(512, 512, 5, 3, '#6d6c6f', ['#97969a', '#918f94', '#9d9ca0', '#94939a'], 3, 0, 0), 7, 3), 4, 4, 4), [4.2, 3.9]; T['grand'] = noise(blocks(512, 512, 4, 2, '#37373b', ['#56555b', '#514f56', '#5b5a60'], 4, 1, 0), 7, 5), [1.8, 4]; T['lgran2'] = noise(blocks(512, 512, 5, 4, '#807e7c', ['#b3b1ae', '#aba9a6', '#bab8b4'], 4, 1, 0), 6, 6), [5.2, 3.6]
    T['louv2'] = slats('#3d4344', '#6d7473'), [1, 1.15]; T['inner'] = noise(noise(f('#6b5c50'), 6, 21), 8, 22, 6), [4, 3]; T['cwall'] = cwall(), [4.6, 3.5]; T['shutter'] = slats('#7f8688', '#9ea5a7', 14), [1, 2.8]
    for i in range(5): T[f'shop{i}'] = shopf(i + 3, warm=(.5, .2, .7, .3, 0)[i]), [1, 1]
    T['wina'], T['winb'], T['winc'] = [(win(n, s=n + 2), [1, 1]) for n in (4, 6, 2)]; T['fitg'] = shopf(9, '#2a2c2d', ('#4a5f68', '#546a72', '#3f525a'), .25), [1, 1]
    q = Image.new('RGB', (512, 512), hx('#4f4a42')); d = ImageDraw.Draw(q); r_ = R(5)      # 자연석 쌓기
    for j in range(5):
        x = -r_.uniform(0, 60)
        while x < 512: a = r_.uniform(80, 170); c = hx(r_.choice(['#a39a8b', '#958c7e', '#b1a898', '#8a8378', '#9c9489'])); y = j * 102; P = [(x + a * .08, y + 10 + r_.uniform(0, 14)), (x + a * .5, y + 4), (x + a * .95, y + 12 + r_.uniform(0, 12)), (x + a, y + 60), (x + a * .9, y + 94), (x + a * .4, y + 100), (x + a * .06, y + 92), (x, y + 50)]; [d.polygon([(u + k, v) for u, v in P], fill=c) for k in (0, -512, 512)]; [d.line([(u + k, v) for u, v in P[:4]], fill=tuple(min(255, t + 24) for t in c), width=5) for k in (0, -512, 512)]; x += a + 5
    T['nstone'] = noise(noise(q, 8, 31), 7, 32, 4), [6.4, 4.2]
    q = f('#3f8fb0'); d = ImageDraw.Draw(q); d.ellipse((30, 40, 170, 170), fill=hx('#7cc0cf')); d.ellipse((150, 140, 270, 250), fill=hx('#2f6fa0')); T['rubberb'] = noise(q, 6, 41), [9, 9]
    q = noise(noise(f('#3f7f8c'), 9, 11), 7, 12, 6); T['water'] = q, [5, 5]; q = f('#7a5f49'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 3), fill=hx('#4d3b2d')) for y in range(0, 256, 32)]; T['wood'] = noise(noise(q, 9, 9), 7, 10, 3), [1.6, 1.6]
    T['bfence'] = b.t.rail(col=(44, 42, 41), n=26), [2.6, 1.2]; T['signglass'] = glass(), [2.2, 1.05]; T['ramp'] = noise(slats('#7d7c78', '#8f8e89', 10, 6), 4, 7), [1.5, 1.5]
    q = Image.new('RGBA', (256, 256), (46, 110, 70, 0)); d = ImageDraw.Draw(q); [d.line((x, 0, x + 256, 256), fill=(60, 120, 84, 255), width=3) for x in range(-256, 256, 32)]; [d.line((x + 256, 0, x, 256), fill=(60, 120, 84, 255), width=3) for x in range(-256, 256, 32)]; T['wire'] = q, [2.2, 2.2]
    # 하이베르: 결무늬 콘크리트 옹벽(흰색), 짙은 남색·청록 칠, 세로 색 띠 벽, 자연석, 방음 유리판, 붉은 보도
    def ridg(bg, lo, hi, s=1):
        r_ = R(s); q = Image.new('RGB', (768, 512), hx(bg)); d = ImageDraw.Draw(q)
        for j in range(26):
            x = -r_.uniform(0, 200); y = j * 512 / 26
            while x < 768: a = r_.uniform(130, 300); [(d.line((x + k, y + a * .12, x + k + a, y - a * .1), fill=hx(lo), width=4), d.line((x + k, y + a * .12 - 4, x + k + a, y - a * .1 - 4), fill=hx(hi), width=3)) for k in (0, -768)]; x += a * .8
        return noise(noise(q, 4, s), 5, s + 1, 5)
    T['swall'] = ridg('#d9d5d2', '#a8a29d', '#ebe8e6', 3), [7.5, 5]; T['teal'] = noise(noise(f('#3f9a98'), 5, 61), 5, 62, 5), [5, 5]; T['navy'] = noise(noise(f('#33313c'), 5, 63), 5, 64, 5), [5, 5]; T['tealr'] = ridg('#4aa6a2', '#2f7f7d', '#6fc0bb', 5), [7.5, 5]
    q = Image.new('RGB', (1024, 256), hx('#8b8f99')); d = ImageDraw.Draw(q); x = 0
    for w_, c_ in ((150, '#e4e6ea'), (120, '#7b7670'), (190, '#8e95a4'), (40, '#3a2a30'), (90, '#5fb8a8'), (60, '#dfe3e8'), (110, '#84807b'), (150, '#969dab'), (114, '#e4e6ea')): d.rectangle((x, 0, x + w_, 256), fill=hx(c_)); [d.rectangle((x + g_, 26, x + g_ + 3, 240), fill=tuple(int(v * .74) for v in hx(c_))) for g_ in range(24, int(w_) - 10, 34)]; x += w_
    T['cstripe'] = noise(q, 3, 65), [17, 3.2]
    q = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.rectangle((0, 100, 256, 176), fill=(168, 196, 194, 255)); d.rectangle((0, 186, 256, 250), fill=(150, 182, 180, 255)); [d.rectangle((0, y, 256, y + 7), fill=(126, 116, 108, 255)) for y in (20, 94, 178, 249)]; d.rectangle((0, 0, 14, 256), fill=(138, 126, 118, 255)); T['snd'] = q, [2.2, 2.2]
    T['tpave'] = noise(blocks(256, 256, 8, 4, '#9a6a55', ['#b98a70', '#a87660', '#c49a80', '#a5705a']), 5, 66), [3, 3]; T['shopw'] = win(5, '#26272b', ('#a9c4cc', '#93b2bc', '#b9d0d4', '#7f9ca6'), True, 9), [1, 1]; T['dpan'] = noise(blocks(512, 256, 1, 3, '#2a292d', ['#48464c', '#4c4a50', '#454348'], 4, 0, 0), 4, 67), [6, 1.4]; T['gshade'] = noise(noise(f('#2f3a48'), 5, 68), 5, 69, 4), [4, 4]
    q = Image.new('RGB', (256, 256), hx('#33475a')); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 4), fill=hx('#7f95a6')) for y in range(0, 256, 64)]; [d.rectangle((x, 0, x + 4, 256), fill=hx('#5f7688')) for x in (0, 126)]; d.polygon([(8, 8), (120, 8), (8, 200)], fill=hx('#4d667c')); T['lift'] = noise(q, 3, 70), [2.4, 4.8]; T['mirror'] = noise(f('#c9ced3'), 4, 71), [2, 2]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
if __name__ == '__main__':                               # 간판 한눈에 보기: python3 btex.py 그림.jpg
    import sys; S_ = Image.new('RGB', (1900, 3000), (96, 98, 100)); x = y = 8; rh = 0
    for k, v in b.SIGNS.items():
        im = b.drawn(v, .62)
        if x + im.width > 1890: x = 8; y += rh + 8; rh = 0
        S_.paste(im, (x, y), im); x += im.width + 10; rh = max(rh, im.height)
    S_.crop((0, 0, 1900, y + rh + 8)).save(sys.argv[1], quality=88)
