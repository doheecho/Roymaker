# 아파트 외벽 무늬(공개된 단지 사진의 회백색 도색 기준). 한 장 = 한 칸 폭 × 네 층. 이름 f+칸(끝에 b = 짙은 회색 저층부). 창·난간 그리기는 make_hillstate/skin.py 것을 쓴다
import os, random, importlib.util
from PIL import Image, ImageDraw
_s = importlib.util.spec_from_file_location('hs_skin', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_hillstate/skin.py')); H = importlib.util.module_from_spec(_s); _s.loader.exec_module(H)
H.FH = FH = 2.8; RW = H.RW; S_, hx, mul, mix = H.S_, H.hx, H.mul, H.mix
H.TEAL = ['#7fb0a6', '#8fbcb0', '#719f97', '#a3c8be', '#86b3ab', '#6b9590']; H.MID = ['#5f7f7c', '#6b8c88', '#7a9a95', '#557370']; H.DARK = ['#33403f', '#3f4d4c', '#2b3636', '#4b5a58']
WHT, LGR, MGR, DGR = '#edeff1', '#cfd2d6', '#a3a7ae', '#70757e'      # 흰 벽, 밝은 회색, 계단실 띠, 저층부·옆벽 짙은 회색
def wall(w, c, q): return H.siding(w, c, q, .7, FH * RW)
def slabline(d, w, y, b, c): d.rectangle((0, S_(y + FH) - S_(.2), S_(w), S_(y + FH)), fill=mul(c, 1.03)); d.line((0, S_(y + FH) - S_(.2), S_(w), S_(y + FH) - S_(.2)), fill=mul(c, .7), width=2)
def c_A(d, w, y, q, b):                                   # 거실 발코니: 창호 네 짝(위) + 아래 낮은 창, 흰 난간
    f = '#e9ebec' if not b else '#c9ccd0'; H.window(d, .14, y + .22, w - .14, y + 2.52, q, 4, f, .05, [q.choice('ttm'), 't', q.choice('ttd'), q.choice('tmt')], '#4c5354'); d.rectangle((S_(.18), S_(y + 1.5), S_(w - .18), S_(y + 1.55)), fill=hx(f)); H.rail(d, .12, w - .12, y + 1.55, y + 2.52, '#e3e6e8' if not b else '#b9bdc2')
def c_B(d, w, y, q, b):                                   # 작은 방 발코니: 짙은 안쪽 벽 + 두세 짝 창
    bg = '#7b8087' if not b else '#555a62'; d.rectangle((S_(.1), S_(y + .18), S_(w - .1), S_(y + 2.55)), fill=hx(bg)); H.window(d, .3, y + .34, w - .3, y + 2.2, q, 3 if w > 3 else 2, '#e6e8ea' if not b else '#c2c5ca', .05); H.rail(d, .12, w - .12, y + 1.5, y + 2.52, '#dfe2e5' if not b else '#b3b7bc')
def c_W(d, w, y, q, b): H.window(d, w * .5 - .62, y + .7, w * .5 + .62, y + 1.9, q, 2, '#eef0f1', .05); q.random() < .35 and (d.rectangle((S_(w * .5 + .74), S_(y + 1.35), S_(w * .5 + 1.2), S_(y + 1.85)), fill=hx('#dfe1e2')), d.ellipse((S_(w * .5 + .8), S_(y + 1.42), S_(w * .5 + 1.14), S_(y + 1.78)), fill=hx('#8d9194')))
def c_w(d, w, y, q, b): H.window(d, w * .5 - .32, y + .8, w * .5 + .32, y + 1.6, q, 1, '#eef0f1', .05)
def c_G(d, w, y, q, b):                                   # 다용도실: 회색 홈 안 초록 유리
    d.rectangle((0, S_(y), S_(w), S_(y + FH)), fill=hx('#82878f' if not b else '#5c616a')); H.window(d, .16, y + .5, w - .16, y + 2.1, q, 2, '#d9dcdf', .05, [q.choice('tm'), q.choice('tt')]); d.rectangle((S_(.1), S_(y + 2.16), S_(w - .1), S_(y + 2.66)), fill=hx('#9ca1a8' if not b else '#6d727b'))
def c_K(d, w, y, q, b):                                   # 계단실: 가운데 좁은 창이 사다리처럼 이어진다
    x0, x1 = w * .5 - .42, w * .5 + .42; d.rectangle((S_(x0) - 4, S_(y), S_(x1) + 4, S_(y + FH)), fill=hx('#6b7078'))
    for j in range(4): a = y + .08 + j * .7; d.rectangle((S_(x0), S_(a), S_(x1), S_(a + .5)), fill=hx(q.choice(['#3a4447', '#46535a', '#56656b', '#7f9297', '#323b3e']))); d.line((S_(w * .5), S_(a), S_(w * .5), S_(a + .5)), fill=hx('#c9ccd0'), width=2)
    for x in (.03, w - .03): d.line((S_(x), S_(y), S_(x), S_(y + FH)), fill=mul(MGR, .78), width=3)
def c_k(d, w, y, q, b): H.window(d, w * .5 - .3, y + .9, w * .5 + .3, y + 1.5, q, 1, '#c9ccd0', .05, ['d'])
def c_C(d, w, y, q, b):                                   # 임대동 복도: 안쪽 벽의 현관문·창이 난간벽 너머로 보인다
    d.rectangle((0, S_(y + .16), S_(w), S_(y + 1.55)), fill=hx('#5b5f63')); d.rectangle((0, S_(y + .5), S_(w), S_(y + 1.55)), fill=hx('#8f9395')); a = q.choice((.35, .6)); d.rectangle((S_(a), S_(y + .55), S_(a + .9), S_(y + 1.55)), fill=hx(q.choice(['#4f6a72', '#5a4f48', '#56707a']))); H.pane(d, S_(a + 1.3), S_(y + .7), S_(min(w - .2, a + 2.5)), S_(y + 1.4), q, 'd')
    d.rectangle((0, S_(y + 1.55), S_(w), S_(y + FH)), fill=hx('#e6e8ea' if not b else '#8b9098')); d.line((0, S_(y + 1.56), S_(w), S_(y + 1.56)), fill=hx('#bfc3c7'), width=5); d.line((0, S_(y + FH) - 2, S_(w), S_(y + FH) - 2), fill=hx('#9a9ea3'), width=3)
W_ = {'A': (4.3, c_A, WHT), 'B': (3.2, c_B, WHT), 'W': (2.9, c_W, WHT), 'w': (1.9, c_w, WHT), 'G': (2.4, c_G, '#82878f'), 'K': (2.7, c_K, MGR), 'k': (2.7, c_k, LGR), 'C': (3.4, c_C, WHT)}
WD = {k: v[0] for k, v in W_.items()}
def skins():
    T = {}
    for k, (w, fn, bg) in W_.items():
        for base in (False, True):
            q = random.Random(k + str(base)); im, d = wall(w, (DGR if k != 'K' else '#868b93') if base else bg, q)
            for j in range(RW):
                if k in 'AB': slabline(d, w, j * FH, base, DGR if base else WHT)
                fn(d, w, j * FH, q, base)
            T['f' + k + ('b' if base else '')] = im, [w, FH * RW]
    for k, c in (('pw', WHT), ('pl', LGR), ('pm', MGR), ('pd', DGR)): T[k] = wall(4.2, c, random.Random(k))[0], [4.2, FH * RW]
    q = random.Random(3); n = Image.new('RGB', (512, 512), hx('#b4553f')); d = ImageDraw.Draw(n)
    for _ in range(160): x, y, r = q.randrange(512), q.randrange(512), q.randrange(8, 60); d.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=mul('#b4553f', q.uniform(.95, 1.05)))
    for v in range(0, 513, 128): d.line((v, 0, v, 512), fill=mul('#b4553f', .9), width=2); d.line((0, v, 512, v), fill=mul('#b4553f', .9), width=2)
    T['rroof'] = n, [12, 12]
    im = Image.new('RGB', (512, 256), hx('#1f2f4a')); d = ImageDraw.Draw(im); [d.line((x, 0, x, 256), fill=hx('#9fb0c4'), width=3) for x in range(0, 513, 128)]; [d.line((0, y, 512, y), fill=hx('#9fb0c4'), width=3) for y in (0, 128, 255)]; [d.line((x, 0, x, 256), fill=hx('#2f4466'), width=1) for x in range(0, 513, 32)]; T['solar'] = im, [4, 2]
    im = Image.new('RGB', (256, 256), hx('#3b4f49')); d = ImageDraw.Draw(im); [d.rectangle((x + 8, 14, x + 120, 244), fill=hx('#557a70')) for x in (0, 128)]; [d.polygon([(x + 8, 14), (x + 70, 14), (x + 8, 150)], fill=hx('#6b9186')) for x in (0, 128)]; [d.rectangle((x, 110, x + 6, 150), fill=hx('#dfe3e3')) for x in (110, 142)]; T['door'] = im, [1, 1]
    return T
if __name__ == '__main__':
    T = skins(); P = Image.new('RGB', (1900, 1500)); x = 0
    for i, (k, (im, s)) in enumerate(T.items()): im = im.copy(); im.thumbnail((180, 720)); P.paste(im, (10 + (i % 10) * 188, (i // 10) * 740)); ImageDraw.Draw(P).text((12 + (i % 10) * 188, (i // 10) * 740), k, fill=(255, 0, 0))
    P.save('/home/claude/w/skins.png')
