# 무늬와 안내 글자(왕십리풍림아이원). 텐즈힐 btex.py의 무늬에 담쟁이·통나무 방음벽·흰 말뚝 등을 더한다. 상표 도안은 넣지 않고 글자만 쓴다
import os, io, random, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('th_btex', os.path.join(H_, '../make_tenshill/btex.py')); th = importlib.util.module_from_spec(_s); _s.loader.exec_module(th)
b, N, G, W, noise, blocks, hx, Image, ImageDraw = th.b, th.N, th.G, th.W, th.noise, th.blocks, th.hx, th.Image, th.ImageDraw; TT = b.TT
K = '#1b1c1f'; PU = '#5b2a6e'; OR = '#d9742c'
keep = {k: b.SIGNS[k] for k in ('height', 'board', 'recyc') if k in b.SIGNS}
b.SIGNS = {**keep,
 'name': (760, 150, K, [N('왕십리', W, .16, 'g8', cx=.18, cy=.5), N('풍림아이원', '#f3f3f0', .58, 'g9', cx=.64, cy=.52)], []), 'rock': (420, 260, K, [N('왕십리', '#e9e9e4', .3, 'g8', cx=.3, cy=.24), N('풍림아이원', '#f3f3f0', .78, 'g9', cy=.66)], [('b', '#8d8c88', .01, .02, .99, .98, .015, .02)]),
 'pboard': (260, 380, PU, [N('풍림아이원', W, .6, 'g8', cy=.09), N('안내', '#e8cdb2', .2, 'g7', cy=.93)], [('r', OR, .08, .17, .92, .84), ('r', '#3b6a64', .16, .23, .84, .78), ('r', '#e9e9e2', .54, .28, .76, .6), ('r', '#c9d4d0', .2, .3, .48, .5)]),
 'ecc': (150, 900, '#eef0f1', [N('풍림', '#b3282d', .6, 'g8', cy=.07), *[N(t, '#8f2a2c', .36 if i < 3 else .56, 'g8', cy=.19 + .118 * i) for i, t in enumerate('ECC어학원')], N('2282-0073', '#33353a', .8, 'g8', cy=.955)], [('r', '#c5c8ca', 0, .905, 1, .912)]),
 'eccb': (300, 170, None, [N('어학원', '#d8c9a8', .9, 'g8', sh='#1f1512')], []), 'eccs': (260, 100, None, [N('ECC', '#d9743a', .8, 'mjb', sh='#1f1512', bold=.03)], []), 'eccw': (420, 90, '#f3efe6', [N('ECC 풍림 어학원', '#8f2a2c', .84, 'g8')], []),
 'kid': (760, 120, None, [N('아이원어린이집', '#c8332f', .92, 'jua', sh='#f3ead8')], []), 'kidb': (300, 200, '#f6e9c4', [N('아이원', '#d8662f', .5, 'jua', cy=.3), N('어린이집', '#3a7a4a', .8, 'jua', cy=.68)], [('b', '#d9a24a', .01, .02, .99, .98, .02, .03)]),
 'fit': (900, 120, '#2c3036', [N('풍림휘트니스센터', W, .7, 'g9', cx=.5)], []), 'fitw': (420, 260, '#4a5a62', [N('FITNESS', '#eef0f0', .7, 'mo6', cy=.4, bold=.03), N('헬스 · 골프 · 샤워', '#d9dedf', .66, 'g7', cy=.72)], []),
 'pin': (760, 110, None, [N('지하주차장', '#f1f2f0', .5, 'g8', cx=.4), N('입구', '#e9b92e', .2, 'g9', cx=.8)], []), 'gw': (420, 90, '#eceded', [N('관리사무소 · 경비실', '#3a3d42', .84, 'g8')], []), 'main': (900, 150, None, [N('왕십리 풍림아이원', '#f2efe6', .9, 'g9', sh='#4a2c22')], []),
}
b.SIGNS.update({'blank1': (600, 160, None, [], []), 'blank2': (300, 200, None, [], []), 'blank3': (600, 160, None, [], [])})   # 비어 있는(투명한) 간판 자리
b.SIGN2 = {}; b.FIXED = {'height', 'board', 'recyc', 'pin', 'gw'}; SHOPC = b.SHOPC      # 나머지는 pungnim_sign_editor.html에서 이미지로 바꾼다
NAME = {'name': '서문 이름판', 'rock': '북문·정문 이름돌', 'main': '정문 벽 이름', 'pboard': '안내판', 'ecc': 'ECC 세로 간판', 'eccb': '어학원 큰 글자', 'eccs': 'ECC 앞면 글자', 'eccw': 'ECC 창문 위', 'kid': '어린이집 이름', 'kidb': '어린이집 문 옆', 'fit': '휘트니스 이름', 'fitw': '휘트니스 벽', 'blank1': '빈 자리(CU 쪽 벽)', 'blank2': '빈 자리(앞면 기둥)', 'blank3': '빈 자리(창문 위)'}; sname = lambda k: NAME.get(k) or b.sname(k)
def ivy(w=512, h=512, s=4, red=.34):                    # 담쟁이: 초록과 단풍 든 잎이 겹겹이
    q = random.Random(s); im = Image.new('RGB', (w, h), hx('#26301d')); d = ImageDraw.Draw(im)
    for i in range(2600):
        x, y, r = q.uniform(0, w), q.uniform(0, h), q.uniform(9, 19); t = q.random(); c = hx(q.choice(['#8a3a26', '#9c4a2c', '#74301f', '#a8603a']) if t < red * (1.3 - y / h) else q.choice(['#4f6b2c', '#5d7a34', '#40592a', '#6c8a3c', '#385024'])); k = .55 + .45 * i / 2600; c = tuple(int(v * k) for v in c)
        for dx in (-w, 0, w):
            for dy in (-h, 0, h):
                if -20 < x + dx < w + 20 and -20 < y + dy < h + 20: d.polygon([(x + dx, y + dy + r), (x + dx - r * .8, y + dy + r * .1), (x + dx - r * .6, y + dy - r * .7), (x + dx, y + dy - r * .35), (x + dx + r * .6, y + dy - r * .7), (x + dx + r * .8, y + dy + r * .1)], fill=c)
    return noise(im, 6, s)
def log(w=768, h=512):                                  # 통나무 무늬 방음벽(세로 골 + 가로 문양), 은회색 기둥
    im = Image.new('RGB', (w, h), hx('#3c352d')); d = ImageDraw.Draw(im); q = random.Random(7)
    for i in range(32): x = i * w / 32; v = q.uniform(.86, 1.1); d.rectangle((x + 3, 0, x + w / 32 - 5, h), fill=tuple(int(t * v) for t in hx('#75695c'))); d.rectangle((x + 5, 0, x + 9, h), fill=tuple(int(t * v) for t in hx('#94877a')))
    for x0 in (90, 460):
        for y, a, e in ((120, 0, 150), (155, 0, 150), (190, 60, 210), (225, 60, 210)): d.rectangle((x0 + a, y, x0 + e, y + 14), fill=hx('#9a8d7f')); d.rectangle((x0 + a, y + 14, x0 + e, y + 20), fill=hx('#2c2620'))
        cx, cy = x0 + 195, 135; d.line([(cx, cy - 46), (cx + 46, cy), (cx, cy + 46), (cx - 46, cy), (cx, cy - 46)], fill=hx('#9a8d7f'), width=13)
    im = noise(noise(im, 8, 3), 7, 5, 4); d = ImageDraw.Draw(im); d.rectangle((0, 0, 20, h), fill=hx('#9aa0a4')); d.rectangle((w // 2 - 10, 0, w // 2 + 10, h), fill=hx('#9aa0a4')); return im
def pane(c, fr, w=512, h=256):
    im = Image.new('RGBA', (w, h), c); d = ImageDraw.Draw(im); d.polygon([(0, 0), (w * .4, 0), (w * .15, h), (0, h)], fill=tuple(min(255, v + 26) for v in c[:3]) + (c[3],)); d.rectangle((0, 0, 22, h), fill=fr); d.rectangle((0, 0, w, 10), fill=fr); d.rectangle((0, h - 10, w, h), fill=fr); return im
def kfence(w=768, h=384):                               # 검은 철제 울타리: 세로살 + 가운데 잎사귀 무늬
    im = Image.new('RGBA', (w, h), (24, 25, 27, 0)); d = ImageDraw.Draw(im); c = (30, 31, 33, 255); d.rectangle((0, 0, 26, h), fill=c)
    for y in (26, 60, h - 60): d.rectangle((0, y, w, y + 11), fill=c)
    for i in range(1, 20):
        x = 26 + i * (w - 26) / 20
        if not 8 <= i <= 12: d.rectangle((x - 4, 26, x + 4, h - 50), fill=c)
    cx = 26 + 10 * (w - 26) / 20; d.rectangle((cx - 5, 60, cx + 5, h - 50), fill=c)
    for y in range(110, h - 60, 34): d.line((cx, y + 30, cx - 58, y - 14), fill=c, width=9); d.line((cx, y + 30, cx + 58, y - 14), fill=c, width=9)
    return im
def pick(w=768, h=192):                                 # 흰 말뚝 울타리: 끝이 뾰족한 살, 사이사이 분홍 살
    im = Image.new('RGBA', (w, h), (238, 238, 234, 0)); d = ImageDraw.Draw(im)
    for y in (64, 140): d.rectangle((0, y, w, y + 12), fill=(216, 217, 212, 255))
    for i in range(16):
        x = i * w / 16 + 10; c = (240, 240, 236, 255); d.polygon([(x, h), (x, 34), (x + 13, 10), (x + 26, 34), (x + 26, h)], fill=c)
        if i % 2: d.rectangle((x + 8, 56, x + 18, h - 30), fill=(214, 128, 122, 255))
    d.rectangle((0, 4, 22, h), fill=(246, 246, 243, 255)); return im
def slat3(c0, c1): return th.slats(c0, c1, 8, 5)
def textures():
    o, cell = th.textures(); T = {}; f = lambda c: Image.new('RGB', (256, 256), hx(c)); no = noise
    T['ivy'] = ivy(), [4.2, 4.2]; T['ivyg'] = ivy(s=8, red=.05), [4.2, 4.2]; T['logw'] = log(), [4.0, 2.4]; T['kfence'] = kfence(), [2.9, 1.5]; T['pick'] = pick(), [3.0, 1.0]
    T['signpan'] = pane((196, 206, 208, 90), (150, 156, 160, 255)), [2.2, 1.1]; T['signblue'] = pane((104, 138, 176, 120), (120, 126, 134, 255)), [2.2, 1.1]
    T['srail'] = _srail(), [2.0, 1.0]; T['grail'] = _grail(), [4, .9]; T['gwire'] = _gwire(), [2, 2]
    q = no(no(blocks(512, 512, 6, 4, '#8d8b86', ['#c6c4bd', '#c0beb7', '#cbc9c2', '#bbb9b2'], 5, 1, 0), 7, 3), 6, 4, 6); T['kwall'] = q, [4.8, 3.6]
    T['dwall'] = no(no(blocks(512, 512, 5, 6, '#33353a', ['#4a4c52', '#46484e', '#4f5157'], 3, 0, 0), 5, 3), 4, 9, 5), [4.8, 4]
    T['rbrickp'] = no(blocks(256, 256, 8, 4, '#7d5a4c', ['#a8614a', '#b36e54', '#9a5542', '#b87a60'], 3, .5), 7, 8), [1.6, 1.6]; T['vpave'] = no(blocks(256, 256, 8, 8, '#8f867a', ['#b3a898', '#a89d8e', '#bdb2a2', '#9f8f80'], 3, 0), 6, 9), [3.2, 3.2]
    q = f('#4f9a5a'); d = ImageDraw.Draw(q); d.ellipse((20, 30, 150, 160), fill=hx('#e08a3a')); d.ellipse((140, 130, 250, 240), fill=hx('#e9b63c')); d.ellipse((50, 60, 120, 130), fill=hx('#4f9a5a')); T['rubberg'] = no(q, 7, 41), [9, 9]; T['courtg'] = no(f('#4f8f84'), 5, 42), [8, 8]
    q = f('#2f66b0'); d = ImageDraw.Draw(q); [d.rectangle(r, fill=hx('#f1f3f4')) for r in ((0, 0, 8, 256), (248, 0, 256, 256), (0, 246, 256, 256))]; d.ellipse((84, 100, 172, 144), outline=hx('#f1f3f4'), width=11); d.rectangle((116, 62, 140, 110), fill=hx('#f1f3f4')); T['pblue'] = q, [1, 1]
    T['board'] = no(no(slat3('#4b2c24', '#5f392e').rotate(90, expand=True), 5, 4), 5, 6, 3), [1.6, 1.6]; T['zinc'] = no(slat3('#3d3f43', '#55585d').rotate(90, expand=True), 3, 6), [2.6, 2.6]; T['cream'] = no(no(f('#c9bda4'), 5, 3), 5, 5, 7), [5, 5]; T['yel'] = no(f('#d9c767'), 4, 3), [4, 4]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
def _srail(w=384, h=192):                               # 보도 끝 은색 난간(둥근 모서리)
    im = Image.new('RGBA', (w, h), (190, 193, 195, 0)); d = ImageDraw.Draw(im); c = (188, 191, 193, 255); d.rounded_rectangle((14, 8, w - 14, h + 60), 34, outline=c, width=15); d.rectangle((20, 84, w - 20, 94), fill=(170, 174, 177, 255)); d.rectangle((20, 140, w - 20, 150), fill=(170, 174, 177, 255)); return im
def _grail(w=512, h=128):                               # 연두 가드레일
    im = Image.new('RGBA', (w, h), (140, 160, 110, 0)); d = ImageDraw.Draw(im); [d.rectangle((0, y, w, y + 22), fill=(150, 172, 118, 255)) or d.rectangle((0, y + 15, w, y + 22), fill=(96, 116, 74, 255)) for y in (6, 44)]; d.rectangle((0, 0, 14, h), fill=(150, 156, 150, 255)); d.rectangle((w // 2, 0, w // 2 + 14, h), fill=(150, 156, 150, 255)); return im
def _gwire(w=256, h=256):
    im = Image.new('RGBA', (w, h), (50, 130, 70, 0)); d = ImageDraw.Draw(im); c = (54, 134, 74, 255); [d.rectangle((x, 0, x + 3, h), fill=c) for x in range(0, w, 16)]; [d.rectangle((0, y, w, y + 4), fill=c) for y in range(0, h, 51)]; d.rectangle((0, 0, 12, h), fill=(40, 116, 60, 255)); return im
MASKS = ('bfence', 'wire', 'kfence', 'pick', 'srail', 'grail', 'gwire')
if __name__ == '__main__':
    import sys; S_ = Image.new('RGB', (1500, 1900), (96, 98, 100)); x = y = 8; rh = 0; P = [b.drawn(v, .5) for v in b.SIGNS.values()] + [q.convert('RGBA').resize((300, 200)) for q in (ivy(), log(), kfence(), pick(), pane((104, 138, 176, 120), (120, 126, 134, 255)), _srail(), _grail(), _gwire())]
    for im in P:
        if x + im.width > 1490: x = 8; y += rh + 8; rh = 0
        S_.paste(im, (x, y), im); x += im.width + 10; rh = max(rh, im.height)
    S_.crop((0, 0, 1500, y + rh + 8)).save(sys.argv[1], quality=88)
