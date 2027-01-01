# 무늬와 간판. 상호는 거리뷰 사진대로 일반 글꼴로 쓴다. 힐스테이트 로고는 저장소 주인이 올린 그림 파일(make_xi/img/hillstate_*.png)을 그대로 넣는다. 공공건물 글씨는 성동고딕(sd)
import os, io, sys, random, importlib.util
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('sb_btex', os.path.join(H_, '../make_sambu/btex.py')); SB = importlib.util.module_from_spec(_s); _s.loader.exec_module(SB)
b, N, TT, noise, blocks, hx, W, slats, vt = SB.b, SB.N, SB.TT, SB.noise, SB.blocks, SB.hx, SB.W, SB.slats, SB.vt
GOLD = '#c9a865'; DK = '#3a3d40'
def led(s, col, w=.9, f='g9', **k): return (760, 110, None, [N(s, col, w, f, sh='#2b2d2f', **k)], [])
b.SIGNS = {
 # 단지 이름(로고 이미지로 바꿀 수 있는 자리)
 'hstower': (620, 490, None, [], [('i', 'hillstate_v.png', .01, .01, .99, .99)]),
 'hsgate': (1100, 192, None, [], [('i', 'hillstate_hs.png', .005, .01, .995, .99)]), 'hsclock': (520, 180, None, [], [('i', 'hillstate_word_red.png', .01, .02, .99, .58), ('i', 'hillstate_river_gray.png', .24, .66, .76, .98)]), 'hsmark': (400, 316, None, [], [('i', 'hillstate_v_red.png', .01, .01, .99, .99)]),
 # 금호로 상가(남 → 북)
 'down': (760, 200, '#1a1b1d', [N('DOWN ORDINARY', '#e9e6dc', .86, 'mo6')], []), 'ban10': (900, 280, '#f6d9e4', [N('10주년 이벤트', '#c22f6a', .62, 'g9', cx=.38, cy=.34), N('1:1 레슨 · 기구 필라테스', '#5a3a4a', .56, 'g8', cx=.36, cy=.74), N('EVENT', '#e0668f', .22, 'mo6', cx=.85, cy=.5)], []),
 'pinout2': (900, 100, None, [N('OUT', '#a8884a', .1, 'mo6', cx=.1), N('P', '#a8884a', .05, 'mo6', cx=.42), N('제한높이 2.3m', '#d0342c', .26, 'g9', cx=.61), N('IN', '#a8884a', .06, 'mo6', cx=.92)], []),
 'napil': led('THE 나은 필라테스', '#7fc9a8'), 'soop': led('숲길 앞 커피', '#e6cf8a'), 'raon': (760, 190, '#5c6f78', [N('라온 에스테틱', W, .78, 'g8', cy=.46)], [('b', '#a9b6bb', .02, .07, .98, .93, .05, .01)]), 'crown': (760, 130, '#2b2d2f', [N('CROWN DESIGN', '#b9b2a2', .74, 'mjb')], []),
 'tous': led('TOUS les JOURS', '#2f3f38', .86, 'mjb'), 'lepus': (760, 130, None, [N('레푸스', '#e0524e', .36, 'g9', cx=.24, sh='#5a2a2a'), N('독일식발관리', '#3d4043', .46, 'g8', cx=.7)], []), 'mago': led('마고미용실', '#6a6d70', .6, 'g7'), 'art': (900, 120, '#1f4f8f', [N('ART 집테리어', W, .6, 'g9')], []), 'bliss': (620, 130, '#e9e7e1', [N('BLISS AESTHETIC', '#8c8578', .8, 'mjb')], []),
 'choi': (900, 120, None, [N('초이스온', '#f4f4f0', .34, 'g9', cx=.24, sh='#2b2d2f'), N('치과', '#f0c23a', .16, 'g9', cx=.52, sh='#2b2d2f'), N('보철과 전문의', '#f0c23a', .36, 'g8', cx=.8, sh='#2b2d2f')], []), 'hanb': (760, 130, '#f0c83a', [N('한양부동산', '#1f2a5a', .74, 'g9')], []), 'hanbv': vt('한양부동산', '#1f2a5a', '#f0c83a', 130, 620), 'conv': (760, 130, '#3a2a6a', [N('coffee & snack', '#efe9ff', .74, 'nu')], []),
 'jfloor': (620, 260, '#f4f2ec', [N('J THE FLOOR', '#8a8272', .74, 'mo5')], []), 'irum': led('이룸 수학', '#3f9a6a', .6), 'geumb': led('금빛부동산', '#f1efe6', .7), 'book': led('BOOK BUDS', '#454b52', .7, 'mo6'), 'soo': led('수플래너', '#9fbf6a', .6), 'wel': led('웰스파이브', '#5a6a86', .7, 'g8'),
 'yeol': (760, 130, '#1f2022', [N('열린부동산', '#f0c83a', .56, 'g9', cx=.34), N('2295-4949', W, .3, 'g8', cx=.8)], []), 'nail': led('NAIL SALON', '#54494f', .7, 'mo5'), 'daeh': led('대한한의원', '#5fb08a', .7), 'cookv': vt('신세계부동산', '#b3261f', '#f4e9c8', 130, 620),
 # 둘레 건물
 'academy': (1000, 190, None, [N('독서당', W, .26, 'sd', cx=.15), N('인문아카데미센터', '#8fe0c8', .68, 'sd', cx=.64)], []), 'acad2': (1000, 90, None, [N('성동구평생학습관', '#f0b94a', .44, 'sd', cx=.24), N('금호글로벌체험센터', '#f1f1ec', .44, 'sd', cx=.76)], []), 'sports': (900, 170, None, [N('금호스포츠센터', '#1f3f8f', .84, 'sd')], []), 'sportsd': (900, 170, None, [N('금호스포츠센터', '#f4f4f0', .84, 'sd')], []),
 'simmons': (760, 120, None, [N('SIMMONS', '#f1f1ec', .8, 'mjb')], []), 'junghy': (620, 130, None, [N('정형외과', '#f1f1ec', .8, 'g8')], []), 'norae': (620, 120, '#b3261f', [N('노래연습장', W, .8, 'g9')], []), 'kpark': (760, 130, '#e3b52e', [N('KUMHO STAR PARKING', '#3a2f14', .86, 'mo6')], []), 'midas': led('리버마이다스빌', '#c0392f', .8, 'g8'),
 'church': (760, 130, None, [N('금호제일감리교회', '#f6f1e6', .94, 'g8')], []), 'churchv': (150, 760, None, [TT('금호제일감리교회', 'g8', '#5a3a26', .5, .5, .8, .96, v=1)], []), 'vet': (620, 110, None, [N('성동구보훈회관', '#f1f1ec', .9, 'sd')], []), 'pumpn': (700, 120, None, [N('금호빗물펌프장', '#3a4a5c', .9, 'sd')], []), 'pumpp': (300, 420, '#2f4a68', [TT('금호', 'sd', W, .5, .24, .5, .2), TT('빗물펌프장', 'sd', W, .5, .5, .84, .18), TT('성동구', 'sd', '#cfe0ee', .5, .78, .5, .12)], []), 'vetdoor': (620, 110, None, [N('보훈회관', '#f1f1ec', .6, 'sd')], []), 'gscar': (620, 120, '#1f6f8f', [N('주유소', W, .5, 'g9')], []), 'yoyang': (760, 120, None, [N('금호노인요양원', '#2f5f9a', .9, 'g8')], []), 'samsan': (420, 120, None, [N('삼산아파트', '#3a3d40', .9, 'g8')], []),
 # 안내(바꾸지 않음)
 'info': (420, 90, None, [N('INFORMATION', '#dfe2e3', .86, 'mo5')], []), 'pinout': (900, 100, None, [N('OUT', '#c9a865', .12, 'mo5', cx=.12), N('P', '#c9a865', .06, 'mo6', cx=.42), N('제한높이 2.3m', '#d8453c', .28, 'g8', cx=.62), N('IN', '#c9a865', .07, 'mo5', cx=.9)], []), 'd344': (420, 90, None, [N('독서당로 344', '#e9ebec', .9, 'g8')], []),
 'eung': (300, 420, '#8d877c', [TT('응봉산', 'mjb', '#2e2b27', .5, .5, .6, .84, v=1)], []), 'climb': (900, 140, '#2f6f52', [N('응봉산 인공암벽공원', W, .84, 'g9')], []), 'gaenari': (700, 200, '#f0cf3f', [N('응봉신개나리공원', '#4a3a12', .86, 'jua')], []), 'palg': (420, 170, '#2a2420', [N('응봉산정', '#e9d9a8', .8, 'mjb')], []), 'yongbi': (620, 130, '#1f7a4a', [N('용비교', W, .5, 'g9')], []),
 **{'t' + str(n): (300, 130, None, [N(str(n), '#d9c9a0' if n in (103, 113, 114, 102) else '#8f9499', .84, 'mo5')], []) for n in range(101, 116)}}
b.SIGN2 = {}; b.FIXED = {'info', 'pinout', 'pinout2', 'd344', 'eung', 'climb', 'gaenari', 'palg', 'yongbi'} | {f't{n}' for n in range(101, 116)}; SHOPC = b.SHOPC
NAME = {'hstower': '아파트 동 로고', 'hsgate': '주차장 입구 이름', 'hsclock': '시계탑 이름', 'hsmark': '상가 벽 로고'}; sname = lambda k: NAME.get(k) or b.sname(k)
# ── 아파트 벽: 한 층(2.85m) × 한 칸 ──
GL = ['#7fb3b8', '#8cbcc0', '#72a6ad', '#9ac4c6', '#5f8f98', '#86aeb4']
def panel(w, h, c, seed, lines=(), jc=.9): im = Image.new('RGB', (w, h), hx(c)); d = ImageDraw.Draw(im); [d.line(l, fill=tuple(int(v * jc) for v in hx(c)), width=2) for l in lines]; return im, d
def win(d, x0, y0, x1, y1, q, n=2, fr='#eef0f0', rail=False):
    d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), fill=hx('#9a9d9f')); d.rectangle((x0, y0, x1, y1), fill=hx(fr)); w = (x1 - x0) / n
    for i in range(n): c = hx(q.choice(GL)); a, e = x0 + i * w + 4, x0 + (i + 1) * w - 3; d.rectangle((a, y0 + 5, e, y1 - 5), fill=c); d.polygon([(a, y0 + 5), (a + (e - a) * .6, y0 + 5), (a, y0 + (y1 - y0) * .6)], fill=tuple(min(255, v + 22) for v in c)); q.random() < .35 and d.rectangle((a, y0 + 5, e, y0 + q.randint(14, 50)), fill=tuple(min(255, int(v * .5 + 120)) for v in c))
    if rail:
        ry = y1 - (y1 - y0) * .34; d.rectangle((x0 - 3, ry, x1 + 3, ry + 4), fill=hx('#c9cdcf')); [d.line((x, ry, x, y1 + 2), fill=hx('#d5d8da'), width=2) for x in range(int(x0), int(x1), 9)]; d.rectangle((x0 - 3, y1 - 1, x1 + 3, y1 + 4), fill=hx('#b9bdbf'))
def hs():
    T = {}; R = random.Random; F = 2.85; k = 72; H = int(F * k)
    def multi(nm, w, fn, rows=3, cols=1):               # 세 층을 한 장에(똑같은 창이 되풀이되지 않게)
        Wd = int(w * k); im = Image.new('RGB', (Wd * cols, H * rows))
        for j in range(rows):
            for i in range(cols): im.paste(fn(Wd, H, R(nm + str(j * 7 + i))), (i * Wd, j * H))
        T[nm] = noise(im, 3, 5), [w * cols, F * rows]
    hl = lambda w, h, n=4: [(0, int(h * i / n), w, int(h * i / n)) for i in range(n)]
    def A(c):
        def f(w, h, q): im, d = panel(w, h, c, 0, hl(w, h)); win(d, w * .07, h * .22, w * .30, h * .72, q, 2, rail=True); win(d, w * .39, h * .17, w * .93, h * .76, q, 3, rail=True); return im
        return f
    def Bb(c, dk):
        def f(w, h, q): im, d = panel(w, h, c, 0, hl(w, h)); win(d, w * .14, h * .24, w * .62, h * .70, q, 2, rail=True); d.rectangle((w * .72, h * .2, w * .98, h * .5), fill=hx('#7fa9ad')); d.rectangle((w * .72, h * .5, w * .98, h * .84), fill=hx(dk)); return im
        return f
    def Cc(c):
        def f(w, h, q): im, d = panel(w, h, c, 0, hl(w, h) + [(w - 1, 0, w - 1, h)]); win(d, w * .24, h * .24, w * .72, h * .66, q, 2); return im
        return f
    def Nn(c):
        def f(w, h, q): im, d = panel(w, h, c, 0, hl(w, h, 5), .78); win(d, w * .34, h * .28, w * .66, h * .66, q, 2); return im
        return f
    def Kk(c):
        def f(w, h, q):
            im, d = panel(w, h, c, 0, hl(w, h)); x0, x1 = w * .3, w * .7; d.rectangle((x0, 0, x1, h), fill=hx('#5d6a72'))
            for i in range(4):
                for j in range(4): d.rectangle((x0 + (x1 - x0) * i / 4 + 2, h * j / 4 + 2, x0 + (x1 - x0) * (i + 1) / 4 - 2, h * (j + 1) / 4 - 2), fill=hx(q.choice(['#7f99a6', '#8aa5b2', '#748e9b', '#93adb8'])))
            return im
        return f
    pl = lambda c, j=.9: (lambda w, h, q: panel(w, h, c, 0, hl(w, h) + [(w - 1, 0, w - 1, h)], j)[0])
    WH, GY, NV, DG, ST = '#e9eaec', '#aaaaa6', '#262a5c', '#77797e', '#b4aeab'
    multi('hsA', 6, A(WH)); multi('hsB', 3.4, Bb(GY, '#6a6d72')); multi('hsC', 2.9, Cc(WH)); multi('hsCg', 2.9, Cc(GY)); multi('hsN', 2.4, Nn(NV)); multi('hsNp', 2.4, pl(NV, .76), 1); multi('hsW', 3, pl(WH), 1); multi('hsG', 3, pl(GY), 1); multi('hsK', 3.2, Kk(DG)); multi('hsD', 3, pl(DG, .86), 1)
    multi('hsAb', 6, A(ST)); multi('hsBb', 3.4, Bb('#a39e9b', '#6a6d72')); multi('hsCb', 2.9, Cc(ST)); multi('hsS', 3, pl(ST, .84), 1)
    g = lambda cs, n, m, mo, s, w, h: (noise(noise(blocks(512, 512, n, m, mo, cs, 2, 0, 0), 5, s), 4, s + 1, 5), [w, h])
    T['gwall'] = g(['#b6b6ba', '#bcbcbf', '#b0b0b4', '#b9b8ba'], 6, 4, '#96969a', 70, 4.8, 3.6); T['gwalld'] = g(['#55575a', '#5d5f62', '#4e5053', '#595b5f'], 6, 4, '#434548', 71, 4.8, 3.6); T['hsroof'] = g(['#9b9b98', '#a2a29f', '#959592'], 3, 3, '#8b8b88', 72, 9, 9)
    T['orng'] = g(['#b8713f', '#c07a48', '#b06a3a', '#bb7543'], 5, 5, '#8f5630', 73, 5, 5); T['brkg'] = noise(blocks(512, 512, 10, 24, '#7d776c', ['#6d6355', '#776c5d', '#645a4d', '#80756a'], 3, 1, 0), 6, 74), [2.2, 2.2]; T['bgst'] = g(['#cdbfa4', '#d3c6ac', '#c7b99d'], 6, 3, '#aa9d84', 75, 4.8, 4.8)
    im = Image.new('RGB', (512, 512), hx('#57585c')); d = ImageDraw.Draw(im); q = R(7); x = 0
    while x < 512: w = q.choice([16, 24, 30]); d.rectangle((x, 0, x + 11, 511), fill=hx('#2f333b')); x += w + 24
    [d.line((0, y, 511, y), fill=hx('#4b4c50'), width=2) for y in range(0, 512, 128)]; T['dstrip'] = noise(im, 6, 8), [8, 8]
    im = Image.new('RGB', (512, 256), hx('#20425e')); d = ImageDraw.Draw(im); q = R(9); [d.rectangle((x + 3, y + 3, x + 61, y + 125), fill=hx(q.choice(['#2f6488', '#3a7396', '#28587a', '#4a86a6']))) for x in range(0, 512, 64) for y in (0, 128)]; T['bglass'] = im, [8, 4]
    im = Image.new('RGB', (512, 256), hx('#4f8f8c')); d = ImageDraw.Draw(im); [d.rectangle((x + 3, y + 3, x + 61, y + 83), fill=hx(q.choice(['#7cc0b8', '#8ccac2', '#6ab2ac', '#a2d6cf']))) for x in range(0, 512, 64) for y in range(0, 256, 86)]; T['gglass'] = im, [10, 5]
    T['mwall'] = noise(slats('#dfe0df', '#e9eae9', 20, 11).rotate(90, expand=True), 3, 12), [6, 6]; T['sand'] = noise(noise(Image.new('RGB', (256, 256), hx('#d3c6a8')), 8, 13), 6, 14, 6), [7, 7]; T['path'] = noise(noise(Image.new('RGB', (256, 256), hx('#a89878')), 10, 15), 7, 16, 6), [5, 5]
    im = noise(noise(Image.new('RGB', (512, 512), hx('#a39684')), 18, 17), 12, 18, 9); d = ImageDraw.Draw(im); q = R(19)
    for _ in range(46): x, y = q.uniform(0, 512), q.uniform(0, 512); p = [(x, y)]; [p.append((p[-1][0] + q.uniform(-16, 26), p[-1][1] + q.uniform(10, 40))) for _ in range(5)]; d.line(p, fill=hx(q.choice(['#7d7264', '#8a7d6c', '#b9ae9c'])), width=q.choice([2, 3, 5]))
    T['rocks'] = im, [11, 11]
    im = Image.new('RGB', (256, 512), hx('#4a4e55')); d = ImageDraw.Draw(im); [d.arc((x - 16, y - 8, x + 16, y + 20), 180, 360, fill=hx('#34373d'), width=5) for y in range(0, 512, 24) for x in range(0, 270, 32)]; [d.line((x + 16, 0, x + 16, 512), fill=hx('#3d4147'), width=5) for x in range(0, 256, 32)]; T['ktile'] = im, [3, 6]
    im = Image.new('RGB', (512, 512), hx('#d9d3c4')); d = ImageDraw.Draw(im)
    for _ in range(150): x, y = q.uniform(0, 500), q.uniform(0, 500); r = q.uniform(4, 11); d.ellipse((x, y, x + r, y + r), fill=hx(q.choice(['#d8453c', '#3f7fc4', '#f0c23a', '#3f9a5a', '#8a5ac0'])))
    for _ in range(9): x, y = q.uniform(0, 460), q.uniform(0, 460); d.polygon([(x, y), (x + q.uniform(40, 120), y + q.uniform(-20, 40)), (x + q.uniform(20, 90), y + q.uniform(60, 130))], fill=hx(q.choice(['#c9c0ac', '#bfb6a2', '#e3ddcf'])))
    T['holds'] = im, [9, 9]
    for nm, c, f in (('villa1', '#9a5a46', '#e2ded6'), ('villa2', '#b59a78', '#8a7a64'), ('villa3', '#c9c6bf', '#8f9294'), ('villa4', '#7d4a3a', '#d9d4ca')):
        def v(w, h, q, c=c, f=f): im = blocks(w, h, 14, 9, '#a89c90', [c, c, tuple(int(v * .93) for v in hx(c))], 3, 1, 0) if nm != 'villa3' else panel(w, h, c, 0, hl(w, h))[0]; d = ImageDraw.Draw(im); win(d, w * .2, h * .28, w * .76, h * .7, q, 2, f); return im
        try: multi(nm, 3.2, v)
        except Exception: multi(nm, 3.2, Cc(c))
    return T
def textures():
    o, cell = SB.textures()
    for k, (im, s) in hs().items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=82, method=4); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = SB.MASKS
if __name__ == '__main__':
    T = hs(); P = Image.new('RGB', (1500, 1100), (70, 70, 70)); x = y = 0
    for k, (im, s) in T.items():
        im = im.copy(); im.thumbnail((210, 210)); P.paste(im, (x, y)); ImageDraw.Draw(P).text((x + 3, y + 3), k, fill='red'); x += 214
        if x > 1300: x, y = 0, y + 214
    P.save('/home/claude/w/tex.jpg')
