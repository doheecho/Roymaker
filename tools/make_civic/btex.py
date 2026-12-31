# 무늬와 간판(성동구청·경찰서 블록). 글자는 거리뷰 사진대로, 비슷한 공개 글꼴. 상징 그림(로고)은 빈 자리로 두고 civic_sign_editor.html에서 넣는다
import os, io, sys, random, importlib.util
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('ts_btex', os.path.join(H_, '../make_sambu/btex.py')); T1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T1)
b, N, TT, noise, blocks, hx, W, slats = T1.b, T1.N, T1.TT, T1.noise, T1.blocks, T1.hx, T1.W, T1.slats
v_ = lambda s, col, bg, w=150, h=640, wd=.74, ht=.94, sp=(): (w, h, bg, [TT(s, 'g9', col, .5, .5, wd, ht, v=1)], list(sp))
LG = lambda w=300, h=300: (w, h, None, [], [])          # 로고 넣는 자리(처음에는 투명)
INK = '#26282c'
b.SIGNS = {
 # 성동구청 본관
 'gu_s': (620, 130, None, [N('성동구청', '#f4f5f3', .94, 'g8', sh='#6d7478')], []), 'gu_n': (620, 130, None, [N('성동구청', '#f7f8f6', .94, 'g8', sh='#56646a')], []), 'gu_w': (620, 130, None, [N('성동구청', '#f7f6f2', .94, 'g8', sh='#8d8680')], []),
 'live': (520, 180, None, [N('#성동에', '#fbfaf6', .6, 'jua', cx=.34, cy=.28, sh='#8d8680'), N('살아요', '#fbfaf6', .5, 'jua', cx=.62, cy=.72, sh='#8d8680')], []), 'book': (680, 170, None, [N('성동', '#2353a4', .25, 'pen', cx=.14), N('책마루', '#2353a4', .6, 'pen', cx=.62)], []),
 'edu9': (900, 130, None, [N('교육특구', '#49b9c9', .46, 'jua', cx=.3), N('성동', '#5cc0a0', .22, 'jua', cx=.86)], []), 'bill': (1000, 340, '#e9f1ee', [N('더불어 행복한 스마트 포용도시', '#3a6f5c', .8, 'g8', cy=.4), N('성동', '#2f8a63', .2, 'g9', cy=.7)], [('r', '#bfe0cf', 0, .86, 1, 1)]), 'ban1': (900, 240, '#f6f2ee', [N('구민과 함께하는 성동', '#c4576d', .8, 'jua')], []),
 'bank': (720, 90, '#2a2f38', [N('신한은행 성동구청지점', W, .84, 'g8')], []), 'bankv': v_('신한은행', W, '#1f3f94', 170, 700, .7, .6), 'pyl': (260, 760, '#8f959b', [TT('성동구', 'g9', W, .5, .2, .5, .3, v=1), N('성동구청', W, .7, 'g8', cy=.5), N('성동구의회', W, .8, 'g8', cy=.58), N('성동광진교육지원청', W, .92, 'g8', cy=.66), N('성동청소년센터', W, .9, 'g8', cy=.74), N('성동책마루', W, .75, 'g8', cy=.82)], []),
 # 구의회·도서관
 'cou': (620, 130, None, [N('성동구의회', '#6a6fa8', .94, 'g9')], []), 'coue': (420, 80, None, [N('구의회', '#77736e', .9, 'g9')], []), 'lib': (720, 110, '#e8edf0', [N('성동구립 무지개도서관', '#3b5f9c', .9, 'g8')], []),
 # 교육지원청
 'ed_s': (1100, 130, None, [N('성동광진교육지원청', '#3a3f8c', .96, 'g9', sh='#a7a19b')], []), 'ed_w': (1500, 120, None, [N('서울특별시성동광진교육지원청', '#5a5d68', .97, 'g9')], []), 'ed_led': (640, 300, '#10141c', [N('꿈을 키우는 교육', '#8fd0ff', .84, 'g9', cy=.35), N('성동광진', '#f3d35a', .5, 'g9', cy=.7)], []), 'ed_v': v_('성동광진교육지원청', W, '#4f9fc8', 150, 900, .66, .84),
 # 청소년센터
 'yo_w': (980, 200, None, [N('시립성동청소년센터', '#32479c', .97, 'g9', cy=.36), N('Seongdong Youth Center', '#32479c', .74, 'g7', cy=.8)], []), 'yo_s': (980, 200, None, [N('시립성동청소년센터', '#32479c', .97, 'g9', cy=.36), N('Seongdong Youth Center', '#32479c', .74, 'g7', cy=.8)], []), 'yo_v': v_('시립성동청소년센터', W, '#cf2f38', 130, 900, .66, .84), 'yo_p': (620, 330, '#f5f7f2', [N('문화예술동아리', '#3f7fc4', .8, 'jua', cy=.3), N('회원 모집', '#d8553a', .5, 'jua', cy=.66)], []),
 # 경찰서
 'po_s': (760, 110, None, [N('서울성동경찰서', '#4f7fae', .97, 'g9', sh='#dfe2e4')], []), 'po_w': (900, 180, None, [N('서울성동경찰서', '#3f4652', .97, 'g9', cy=.36), N('SEOUL SEONGDONG POLICE STATION', '#3f4652', .8, 'g7', cy=.8)], []), 'po_g': v_('서울성동경찰서', '#e9ecf2', '#2c3a6b', 120, 560, .6, .86),
 'p112': (340, 380, '#33363c', [N('범죄신고', '#f3d9c9', .78, 'g9', cy=.2), N('112', '#f3d9c9', .84, 'g9', cy=.62)], []), 'p110': (340, 380, '#33363c', [N('상담안내', '#f3d9c9', .78, 'g9', cy=.2), N('110', '#f3d9c9', .84, 'g9', cy=.62)], []), 'po_n': (640, 230, '#1f3f86', [N('서울성동경찰서 게시판', W, .84, 'g8', cy=.16)], [('r', '#5f87c4', .04, .32, .48, .92), ('r', '#5f87c4', .52, .32, .96, .92)]), 'po_b': (1200, 170, '#d9ecf7', [N('서울성동경찰서가 함께합니다', '#2456a6', .8, 'g9')], []),
 # 로고 자리
 'lg_gs': LG(), 'lg_gn': LG(), 'lg_gw': LG(), 'lg_book': LG(), 'lg_bank': LG(), 'lg_cou': LG(), 'lg_ed': LG(), 'lg_yow': LG(), 'lg_yos': LG(), 'lg_pos': LG(400, 260), 'lg_wc': LG(), 'lg_pyl': LG(), 'lg_edu9': LG(),
 # 안내판(바꾸지 않음)
 'pin': (620, 130, None, [N('입구', '#2a2c2e', .4, 'g9')], []), 'h23': (420, 70, '#f3c62f', [N('높이제한 2.3m', '#1c1c1c', .84, 'g9')], []), 'park': (300, 90, '#2f7fc0', [N('P 주차장', W, .88, 'g9')], []), 'wc': (300, 200, None, [N('화장실', '#eef3f0', .8, 'g9', cy=.35), N('Toilet', '#eef3f0', .6, 'g7', cy=.72)], []), 'phone': (300, 90, '#2f6f62', [N('무더위 그늘', W, .84, 'g8')], []), 'slow': (300, 130, None, [N('천천히', '#f0c62c', .9, 'g9')], [])}
b.SIGN2 = {}; b.FIXED = {'pin', 'h23', 'park', 'wc', 'phone', 'slow'}; SHOPC = b.SHOPC
NAME = {'gu_s': '구청 남쪽 글씨', 'gu_n': '구청 북쪽 글씨', 'gu_w': '구청 서쪽 글씨', 'live': '#성동에 살아요', 'bill': '구청 서쪽 큰 현수막', 'ban1': '구청 남쪽 현수막', 'pyl': '구청 입구 안내 기둥', 'bankv': '신한은행 세로 간판', 'ed_led': '교육지원청 전광판', 'lg_gs': '로고 자리: 구청 남쪽 꼭대기', 'lg_gn': '로고 자리: 구청 북쪽 꼭대기', 'lg_gw': '로고 자리: 구청 서쪽 벽', 'lg_book': '로고 자리: 책마루', 'lg_bank': '로고 자리: 신한은행', 'lg_cou': '로고 자리: 구의회', 'lg_ed': '로고 자리: 교육지원청', 'lg_yow': '로고 자리: 청소년센터 서쪽', 'lg_yos': '로고 자리: 청소년센터 남쪽', 'lg_pos': '로고 자리: 경찰서 남쪽', 'lg_wc': '로고 자리: 공중화장실', 'lg_pyl': '로고 자리: 안내 기둥', 'lg_edu9': '로고 자리: 교육특구 옆', 'po_n': '경찰서 게시판', 'po_b': '경찰서 정문 현수막'}
sname = lambda k: NAME.get(k) or b.sname(k)
def curtain(gl, sp, fr, n=4, w=512, h=334, low=.2, seed=1):      # 유리벽 한 층: 위 큰 유리 + 아래 띠, 세로 창살 n칸
    q = random.Random(seed); im = Image.new('RGB', (w, h), hx(fr)); d = ImageDraw.Draw(im); c = w // n; y1 = int(h * (1 - low))
    for i in range(n):
        g = hx(q.choice(gl)); d.rectangle((i * c + 3, 3, i * c + c - 3, y1 - 3), fill=g); d.polygon([(i * c + 3, 3), (i * c + c * .7, 3), (i * c + 3, y1 * .8)], fill=tuple(min(255, v + 10) for v in g)); d.rectangle((i * c + 3, y1 + 3, i * c + c - 3, h - 4), fill=hx(sp))
    return noise(im, 2, seed)
def gridg(gl, fr, n, m, w=512, h=512, seed=2, lw=4):    # 잔 격자 유리
    q = random.Random(seed); im = Image.new('RGB', (w, h), hx(fr)); d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(m): d.rectangle((i * w / n + lw, j * h / m + lw, (i + 1) * w / n - lw, (j + 1) * h / m - lw), fill=hx(q.choice(gl)))
    return noise(im, 2, seed)
def window(fr, gl, n=1, split=.72, w=256, h=200, bars=False, seed=3):
    q = random.Random(seed); im = Image.new('RGB', (w * n, h), hx(fr)); d = ImageDraw.Draw(im)
    for i in range(n):
        g = hx(q.choice(gl)); x = i * w; d.rectangle((x + 8, 8, x + w - 8, h * split), fill=g); d.polygon([(x + 8, 8), (x + w * .6, 8), (x + 8, h * .5)], fill=tuple(min(255, v + 14) for v in g)); split < .9 and [d.rectangle((x + 8 + k * (w - 8) / 2, h * split + 7, x + (k + 1) * (w - 8) / 2, h - 8), fill=tuple(int(v * .86) for v in g)) for k in (0, 1)]
        if bars: [d.line((x + t, 8, x + t, h - 8), fill=hx('#8f9496'), width=4) for t in range(24, w, 26)]
    return noise(im, 3, seed)
def textures():
    o, cell = T1.textures(); T = {}; f = lambda c, s=256: Image.new('RGB', (s, s), hx(c)); R = random.Random
    def slab(cs, n, m, mort, s, w=512, h=512, g=2, k=5, off=0): return noise(noise(blocks(w, h, n, m, mort, cs, g, off, 0), k, s), 3, s + 1, 5)
    T['gst'] = slab(['#cfc6c0', '#cbc2bc', '#d3cac4', '#c8bfb9'], 8, 4, '#93897f', 3, k=3), [4.8, 4.8]; T['gstl'] = slab(['#d5cfcb', '#d0cac6', '#dad4d0'], 8, 4, '#a39c97', 4), [4.8, 4.8]
    TG = ['#7fc0bb', '#8ac8c2', '#77b8b4', '#84c4bd', '#92cdc6']; T['cw'] = curtain(TG, '#6d9c9b', '#c3ccca', 4, seed=5), [6.4, 3.95]; T['cwd'] = curtain(['#4f8583', '#5a918d', '#477a79', '#639a95'], '#3f6a6a', '#aab4b2', 4, low=.12, seed=6), [6, 3.2]
    T['cwg'] = gridg(['#3f7f78', '#48897f', '#397269', '#52938a', '#35695f'], '#b9c1bd', 8, 10, seed=7), [9.6, 9.5]; T['cwb'] = curtain(['#4f86ad', '#5b93b8', '#467aa0'], '#3d6a8b', '#8ea0ab', 4, seed=8), [6, 3.4]
    T['wtile'] = slab(['#e2e1dd', '#dbdad6', '#e8e7e3', '#d5d4cf'], 16, 10, '#a5a39d', 9, k=4, off=.5), [4, 3.6]; T['gtile2'] = slab(['#9b9c9b', '#a5a6a5', '#919291'], 16, 8, '#7e7f7e', 10, off=.5), [3.2, 3.6]
    T['creamw'] = noise(noise(f('#e7dfc6'), 6, 11), 7, 12, 8), [6, 6]; q = slats('#cfc5a4', '#ebe2c4', 20, 13).rotate(90, expand=True); T['corrw'] = noise(q, 3, 13), [3, 3]; T['rubble'] = noise(blocks(512, 512, 10, 7, '#3f4042', ['#6b6d70', '#5c5f63', '#7a7a78', '#55585c', '#847b70'], 5, .5, 14), 9, 14), [4.4, 3.4]
    q = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(q)
    for k in range(-256, 512, 43): d.line((k, 0, k + 256, 256), fill=(122, 80, 50, 255), width=13); d.line((k + 256, 0, k, 256), fill=(108, 70, 44, 255), width=13)
    [d.rectangle(t, fill=(98, 62, 38, 255)) for t in ((0, 0, 255, 18), (0, 237, 255, 255), (0, 0, 16, 255))]; T['latt'] = q, [2.2, 1.15]
    q = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(q); [d.line((x, 0, x, 255), fill=(150, 205, 110, 255), width=5) for x in range(8, 256, 24)]; [d.rectangle((0, y, 255, y + 9), fill=(134, 196, 92, 255)) for y in (2, 120, 244)]; T['gmesh'] = q, [2, 1.6]
    q = Image.new('RGBA', (256, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, 255, y + 11), fill=(92, 66, 46, 255)) for y in (10, 52, 94)]; d.rectangle((0, 0, 13, 127), fill=(80, 56, 38, 255)); T['wrail'] = q, [2.4, 1.0]
    q = Image.new('RGBA', (256, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(q); [d.rectangle((x, 6, x + 9, 127), fill=(238, 240, 240, 255)) for x in range(0, 256, 26)]; [d.rectangle((0, y, 255, y + 9), fill=(228, 231, 231, 255)) for y in (4, 104)]; T['wpick'] = q, [2.4, 1.1]
    q = Image.new('RGBA', (256, 128), (160, 214, 214, 120)); d = ImageDraw.Draw(q); d.rectangle((0, 0, 255, 7), fill=(214, 220, 220, 255)); d.rectangle((0, 0, 7, 127), fill=(200, 206, 206, 255)); T['signgr'] = q, [1.8, 1.2]
    q = Image.new('RGB', (512, 512), hx('#b98a72')); d = ImageDraw.Draw(q); r = R(5)      # 구청 광장: 주황 벽돌 + 회갈색 격자띠
    for i in range(16):
        for j in range(16): d.rectangle((i * 32 + 1, j * 32 + 1, i * 32 + 30, j * 32 + 30), fill=hx(r.choice(['#c98f73', '#cf977b', '#c2866a', '#d29d82'])))
    [(d.rectangle((k, 0, k + 46, 511), fill=hx('#9c7d6c')), d.rectangle((0, k, 511, k + 46), fill=hx('#9c7d6c'))) for k in (0, 256)]; T['btile'] = noise(q, 5, 15), [7.4, 7.4]
    T['brickg'] = slab(['#b9705a', '#c17a63', '#ad6550', '#c98670', '#8a7a72'], 16, 8, '#93695a', 16, off=.5), [3.2, 3.2]; T['lpave'] = slab(['#cfcac3', '#c6c1ba', '#d6d1ca', '#b5b0aa'], 6, 6, '#aaa59f', 17), [4.8, 4.8]
    T['redp'] = noise(noise(f('#b0524c'), 8, 18), 6, 19, 6), [6, 6]; T['greenp'] = noise(noise(f('#4f8a6e'), 8, 20), 6, 21, 6), [6, 6]; T['court'] = noise(f('#3f8f68'), 5, 22), [6, 6]; T['ruborg'] = noise(noise(f('#c4835c'), 7, 23), 8, 24, 10), [7, 7]; T['rubteal'] = noise(noise(f('#5fae9f'), 7, 25), 8, 26, 10), [7, 7]; T['rubgrey'] = noise(noise(f('#8f8078'), 8, 27), 6, 28, 5), [6, 6]
    T['water'] = noise(noise(f('#33473f'), 6, 29), 10, 30, 14), [9, 9]; T['soil'] = noise(noise(f('#6f5744'), 13, 31), 9, 32, 6), [5, 5]; T['greenrf'] = noise(noise(noise(f('#7d8450'), 10, 33), 12, 34, 7), 6, 35, 14), [8, 8]; T['whtrf'] = noise(noise(f('#d9dcdd'), 4, 36), 6, 37, 10), [8, 8]; T['grnrf'] = noise(noise(f('#6fb193'), 4, 38), 6, 39, 8), [8, 8]; T['louvg'] = noise(slats('#5d6265', '#9aa0a3', 9, 40), 3, 40), [1.6, 1.5]
    q = Image.new('RGB', (256, 256), hx('#c5ccd2')); d = ImageDraw.Draw(q); [d.rectangle((i * 64 + 3, j * 128 + 4, i * 64 + 60, j * 128 + 123), fill=hx('#27406e')) for i in range(4) for j in range(2)]; [d.line((0, y, 255, y), fill=hx('#5573a6'), width=1) for y in range(0, 256, 16)]; T['solar'] = q, [4, 3.2]
    G1 = ['#8cc4c0', '#7ab4b1', '#9bcfca']; T['w_rib'] = window('#dfe3e2', G1, 1, .66, seed=41), [1, 1]; T['w_sq'] = window('#cfd4d3', G1, 1, .78, 240, 220, seed=42), [1, 1]; T['w_pol'] = window('#c9ccca', ['#3f4544', '#4a504e', '#565b58'], 1, .95, 200, 150, seed=43), [1, 1]; T['w_polb'] = window('#c9ccca', ['#4a504e'], 1, .95, 200, 200, True, 44), [1, 1]; T['w_teal'] = window('#eef1f0', ['#6fb5b2'], 1, .62, 160, 200, seed=45), [1, 1]; T['w_slot'] = gridg(['#5fa39c', '#6aada5', '#549890'], '#b8bfbc', 1, 6, 96, 512, 46, 6), [1, 1]
    T['w_store'] = curtain(['#3d5f63', '#4a6e70', '#375659', '#567a7a'], '#2c4245', '#b5bcba', 4, 512, 256, .16, 47), [1, 1]; T['w_ledb'] = window('#2f3133', ['#33383b', '#3c4246', '#2b3033'], 1, .8, 200, 180, seed=48), [1, 1]
    q = Image.new('RGB', (512, 512), hx('#3f8f68')); d = ImageDraw.Draw(q); L = dict(outline=hx('#d9e6b0'), width=6); d.rectangle((6, 6, 505, 505), **L); d.ellipse((60, 150, 260, 350), **L); d.rectangle((6, 170, 190, 330), **L); d.arc((-190, 20, 330, 492), -90, 90, fill=hx('#d9e6b0'), width=6); T['courtp'] = q, [1, 1]
    T['pstall'] = o['park'][0], o['park'][1]
    for k, (im, s) in T.items():
        if isinstance(im, bytes): o[k] = (im, s); continue
        u = io.BytesIO(); im.save(u, 'WEBP', quality=84, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
MASKS = ('latt', 'gmesh', 'wrail', 'wpick', 'prail')
