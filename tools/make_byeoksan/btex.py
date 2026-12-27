# 무늬와 간판 그림. 도안(로고)과 전화번호는 넣지 않는다 — 글자만
import sys, os, io, random, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(H_, '../make_xi'))
import importlib.util
_s = importlib.util.spec_from_file_location('ctex', os.path.join(H_, '../make_cheonggye/tex.py')); t = importlib.util.module_from_spec(_s); _s.loader.exec_module(t)
from signs import T as TT, put, shape
Image, ImageDraw, hx, noise, blocks = t.Image, t.ImageDraw, t.hx, t.noise, t.blocks
def vblock(w=512, h=512, rows=10, cols=5):              # 301동 밑·상가 뒷길: 엇갈려 쌓은 베이지 블록
    im = Image.new('RGB', (w, h), hx('#5d5445')); d = ImageDraw.Draw(im); q = random.Random(3); bh, bw = h / rows, w / cols
    for j in range(rows):
        for i in range(-1, cols + 1):
            q2 = random.Random((i % cols) * 31 + j); c = hx(q2.choice(['#b7a88d', '#ad9e84', '#c0b196', '#a4967d', '#b3a68f'])); x = i * bw + (j % 2) * bw / 2; y = j * bh
            d.rectangle((x + 1, y + bh * .1, x + bw - 2, y + bh * .86), fill=c); d.rectangle((x + 1, y + bh * .1, x + bw - 2, y + bh * .24), fill=tuple(min(255, v + 22) for v in c)); d.rectangle((x + bw * .82, y + bh * .1, x + bw - 2, y + bh * .86), fill=tuple(int(v * .8) for v in c))
    return noise(im, 7, 4)
def pstone(w=512, h=512):                               # 무늬 거푸집 콘크리트 옹벽(둥근 돌 무늬 + 가로 이음)
    im = Image.new('RGB', (w, h), hx('#b0a896')); d = ImageDraw.Draw(im); q = random.Random(8); k = hx('#6f6858')
    for j in range(4):
        for i in range(4):
            x, y = i * 128, j * 128; a, b = q.uniform(40, 80), q.uniform(44, 84); L = lambda p, w_=6: (d.line(p, fill=hx('#c9c2b0'), width=w_ + 4, joint='curve'), d.line(p, fill=k, width=w_, joint='curve'))
            L([(x + a, y), (x + a + q.uniform(-10, 10), y + 50), (x + a - 14, y + 90), (x + a, y + 128)]); L([(x, y + b), (x + a * .5, y + b - 12), (x + a - 4, y + b)]); L([(x + a, y + b + 20), (x + 100, y + b + 34), (x + 128, y + b + 16)]); d.arc((x + a + 4, y + 6, x + 122, y + 74), 150, 380, fill=k, width=6)
    for y in (0, 256): d.rectangle((0, y, w, y + 7), fill=hx('#8a8271')); d.rectangle((0, y + 8, w, y + 10), fill=hx('#5f5949'))
    return noise(noise(im, 6, 6), 5, 7, 5)
def picket(w=512, h=128):                               # 흰 말뚝 울타리 + 청록 기둥
    im = Image.new('RGBA', (w, h), (225, 226, 220, 0)); d = ImageDraw.Draw(im)
    for y in (34, 98): d.rectangle((0, y, w, y + 8), fill=(214, 216, 210, 255))
    for i in range(24): x = i * w / 24 + 5; d.rounded_rectangle((x, 6, x + 11, h), 5, fill=(236, 237, 231, 255))
    d.rectangle((0, 0, 11, h), fill=(104, 158, 152, 255)); return im
def tile(cs, base, r=6, c=4, w=512, h=512, s=11): return noise(noise(blocks(w, h, r, c, base, cs, 3, 0), 4, s), 3, s + 1, 5)
def twin(fr='#2f5d57', gl=('#6fa39d', '#5b8f8b', '#86b3ab', '#4c7f7d', '#9cc0b6'), n=4, w=512, h=192, s=1):   # 청록 창틀 띠창
    im = Image.new('RGB', (w, h), hx(fr)); d = ImageDraw.Draw(im); q = random.Random(s)
    for i in range(n):
        for a, b in ((8, .68), (.72, None)):
            x = i * w / n; y0 = 8 if b else h * .72; y1 = h * .68 if b else h - 8; c = hx(q.choice(gl)); d.rectangle((x + 6, y0, x + w / n - 6, y1), fill=c); d.polygon([(x + 6, y0), (x + w / n * .6, y0), (x + 6, y1)], fill=tuple(min(255, v + 16) for v in c))
            if q.random() < .3: d.rectangle((x + 6, y0, x + w / n - 6, y0 + (y1 - y0) * q.uniform(.3, .9)), fill=hx('#cfd6d2'))
    return noise(im, 2, s)
def arch(w=768, h=768):                                 # 정문 반원 유리 아치
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = (46, 74, 70, 255); d.pieslice((0, 0, w, w), 180, 360, fill=f); d.rectangle((0, w // 2, w, h), fill=f)
    M = Image.new('L', (w, h), 0); D = ImageDraw.Draw(M); D.pieslice((14, 14, w - 14, w - 14), 180, 360, fill=255); D.rectangle((14, w // 2, w - 14, h), fill=255); g = Image.new('RGBA', (w, h), (62, 104, 99, 255)); gd = ImageDraw.Draw(g); gd.polygon([(0, 0), (w * .7, 0), (0, h * .8)], fill=(92, 138, 130, 255)); im.paste(g, (0, 0), M); d = ImageDraw.Draw(im)
    c = w / 2
    for a in range(0, 181, 30): r = np.radians(a); d.line((c + np.cos(r) * 90, c - np.sin(r) * 90, c + np.cos(r) * c, c - np.sin(r) * c), fill=(150, 172, 166, 255), width=9)
    d.arc((c - 90, c - 90, c + 90, c + 90), 180, 360, fill=(150, 172, 166, 255), width=9); d.arc((c - 235, c - 235, c + 235, c + 235), 180, 360, fill=(150, 172, 166, 255), width=8)
    for y in (c, c + 130): d.rectangle((0, y - 6, w, y + 6), fill=(150, 172, 166, 255))
    for i in range(1, 6): d.rectangle((i * w / 6 - 5, c, i * w / 6 + 5, h), fill=(150, 172, 166, 255))
    return im
W = '#ffffff'
G = lambda s, col, w=.86, h=.6, f='g9', cx=.5, cy=.5, **k: TT(s, f, col, cx, cy, w, h, **k)
SIGNS = {  # 이름: (폭, 높이, 바탕(None = 뚫림), 글자들, 도형들)
 'archname': (900, 100, None, [G('벽산하이피아프라자', '#c99a3a', .96, .8, 'g8', sh='#5a4520')], []),
 'hana': (520, 84, '#c11f26', [G('하나부동산', W, .8)], []), 'smile': (520, 84, '#d3222a', [G('스마일공인중개사', '#ffe14a', .9)], []), 'park': (520, 84, '#f3c51b', [G('파크힐스벽산부동산', '#22408f', .92)], []), 'hyun': (520, 84, '#1f4fa8', [G('현대공인중개사', W, .86)], []),
 'smile2': (420, 150, '#e4312c', [G('스마일부동산', '#ffe94f', .9, .52)], []), 'hana2': (420, 150, '#7d1626', [G('하나공인중개사', W, .88, .42)], []), 'smilev': (90, 420, '#f3c51b', [TT('스마일부동산', 'g9', '#c11f26', .5, .5, .66, .9, v=1)], []), 'hanav': (90, 420, '#b3181f', [TT('하나부동산', 'g9', W, .5, .5, .66, .84, v=1)], []),
 'ban': (900, 130, '#1e2126', [G('블랙태닝', W, .3, .5, cx=.24), G('식스팀골프', W, .36, .55, cx=.7)], []), 'golf': (460, 70, None, [G('식스팀 골프', '#c7912e', .9, .8, sh='#4c3a1a')], []), 'tkd': (760, 120, '#e9ecef', [G('벽산태권도', '#b8323c', .6, .62, cx=.4)], []), 'church': (760, 110, '#e4ebf2', [G('예수향복교회', '#3b6db0', .82, .6)], []),
 'store': (1000, 84, None, [G('스토어허브 프리미엄라커', '#e8ebee', .96, .74, 'g8', sh='#3e4347')], []), 'storew': (900, 130, '#eef3f8', [G('스토어허브 24시 짐보관', '#3a4aa0', .8, .5)], [('e', '#e2574c', .05, .5, .2), ('e', '#7ec3e6', .95, .4, .16)]), 'rent': (460, 70, None, [G('블이렌트카', '#3a78c8', .9, .8, sh='#20304a')], []), 'cafe': (420, 84, '#17181a', [G('카페 만월경', '#e7c33c', .8, .54, 'g8')], []), 'cvs': (420, 84, '#2f8f5a', [G('편의점', W, .5, .62)], []),
 'safe': (1000, 170, '#26407f', [G('24시', W, .16, .5, cx=.12), G('짐보관창고', W, .34, .55, cx=.78)], [('r', '#d9432f', .25, 0, .58, 1)]), 'study': (420, 170, '#d5342c', [G('공부방', '#ffffff', .7, .5)], []), 'math': (560, 170, '#eceff0', [G('칸토어 수학전문학원', '#23262b', .9, .4)], []), 'read': (420, 170, '#cf2f2b', [G('한우리 독서논술', W, .88, .36)], []), 'nori': (420, 170, '#f1d04b', [G('노리노리', '#c4442e', .74, .5, 'jua')], []), 'moon': (520, 170, '#2d5b50', [G('파란달 화실', '#e9b7c4', .84, .46)], []),
 'pin': (1200, 260, None, [G('출구', '#2f62ae', .2, .42, cx=.16, cy=.62), G('P', '#2f62ae', .06, .34, cx=.5, cy=.4), G('입구', '#2f62ae', .16, .34, cx=.86, cy=.62)], [('e', '#2f62ae', .5, .4, .33), ('e', '#d9d5cc', .5, .4, .28)]), 'pv': (100, 240, '#25388a', [TT('상가주차장', 'g9', '#f2c9cf', .5, .5, .66, .88, v=1)], []), 'booth': (400, 200, '#f1f1ee', [G('유료주차장 입구', '#c02c3c', .88, .3, cy=.62), G('하이피아상가 별관', '#34569c', .8, .18, cy=.28)], []),
 'bsapt': (620, 190, '#23493f', [G('금호동', '#c7b45a', .3, .24, cx=.34, cy=.26), G('벽산아파트', '#d0bd5e', .84, .44, cy=.66)], []), 'rock': (420, 150, None, [G('금호동 벽산아파트', '#2b2a28', .9, .34, 'mjb')], []),
 'edison': (600, 220, '#f4f3ee', [G('꼬마에디슨어린이집', '#2f8f78', .74, .3, 'jua', cy=.56)], [('r', '#d8432f', 0, 0, .1, .5), ('r', '#f0b23c', 0, .5, .1, 1), ('r', '#3f9f9a', .9, .5, 1, 1), ('r', '#d8436b', .9, 0, 1, .5)]), 'golfc': (640, 150, '#1f5a48', [G('벽산 GOLF 클럽', W, .88, .5)], []), 'office': (520, 90, None, [G('벽산아파트 관리사무소', '#6b5a50', .94, .6)], []), 'hanaapt': (900, 130, None, [G('하 나 아 파 트', '#cda54a', .94, .74, sh='#54401c')], []), 'kg': (700, 150, '#f6e27a', [G('경동유치원', '#c4442e', .8, .62, 'jua')], []),
}
for n in ('111', '110', '109', '108', '107', '106', '105', '103', '102', '101', '207', '206', '205', '203', '202', '302'): SIGNS['n' + n] = (220, 110, None, [G(n + '동', '#7d776c', .86, .7)], [])
SIGN2 = {
 'gh': (420, 110, None, [G('금호힐', '#5d6064', .8, .84, 'g8', sh='#d9dadb')], []), 'ghe': (420, 70, None, [G('officetel', '#6a6d71', .7, .8, 'mo5')], []), 'ghp': (520, 80, '#2a2c2f', [G('금 호 힐', '#c9cbcc', .5, .56, 'g7')], []), 'mir': (900, 90, None, [G('미래연세내과의원', '#2d6fb0', .92, .84, sh='#c9d2da')], []), 'mirw': (560, 120, '#1f3a36', [G('미래연세내과의원', W, .86, .46)], []), 'mirv': (90, 420, '#e9ecef', [TT('미래연세내과', 'g8', '#3a62a8', .5, .5, .6, .86, v=1)], []), 'han': (90, 480, '#e6e2ee', [TT('무이한복', 'mjb', '#5d4f86', .5, .4, .62, .56, v=1)], [('e', '#3f8f63', .5, .9, .05)]), 'rentp': (420, 130, '#f7eef3', [G('임대문의', '#c0306e', .84, .6)], []), 'chorok': (620, 90, '#2f8a4c', [G('초록마을', W, .5, .66, 'g8')], []), 'c947': (520, 90, '#f0ede4', [G('Cafe 947', '#33302c', .5, .6, 'mo6')], []), 'meat': (420, 140, '#7a3a30', [G('정육', '#f3d9b8', .4, .6)], []), 'psign': (120, 120, None, [G('P', '#4b4d50', .6, .84)], []),
 'mg': (760, 110, '#26282b', [G('MG새마을금고', W, .84, .62, 'g8')], []), 'mgb': (1100, 90, '#1c1e20', [G('MG새마을금고', W, .42, .62, 'g8')], []), 'mgv': (150, 900, None, [TT('새마을금고', 'g9', '#f3f5f6', .5, .5, .84, .94, v=1)], []), 'led': (1100, 34, '#120d0c', [G('365일 자동화코너 운영합니다', '#e8432f', .7, .74)], []), 'study2': (520, 70, None, [G('스터디카페', '#7fd08a', .8, .8)], []), 'pila': (620, 76, None, [G('온리포유 필라테스', '#d96ab0', .9, .8)], []), 'dog': (760, 110, '#22407c', [G('반려견 유치원', W, .8, .6, 'jua')], []), 'atm': (260, 300, '#3a78c0', [G('365', W, .7, .28, cy=.34), G('자동화코너', W, .8, .16, cy=.68)], []),
 'yp': (900, 110, None, [G('금호연풍교회', '#d8d2c2', .94, .84, 'mjb', sh='#2c241d')], []), 'ypv': (110, 640, '#2f56a4', [TT('금호연풍교회', 'g9', W, .5, .54, .66, .82, v=1)], []), 'ypd': (520, 80, '#33251f', [G('금호연풍교회', '#cdb98f', .7, .56, 'mjb')], []), 'eng': (760, 90, None, [G('삼성영어셀레나', W, .74, .8, cx=.42, sh='#2b2320'), G('2F', '#23201c', .06, .5, cx=.93)], [('r', '#e9b83a', .88, .12, .98, .88)]), 'soon': (620, 150, '#c84a9a', [G('COMING SOON', '#ffe67a', .7, .4, cy=.42), G('삼성영어셀레나', W, .5, .22, cy=.8)], []), 'some': (560, 100, None, [G('썸7080', '#e0483a', .56, .84, cx=.34, sh='#2a1a14'), G('주점', '#f0d9a0', .24, .6, cx=.8, sh='#2a1a14')], []), 'somev': (90, 480, '#f1e6ec', [TT('썸라이브', 'g9', '#b0408c', .5, .5, .7, .8, v=1)], []),
 'clean': (420, 84, '#2468b8', [G('크린토피아', W, .8, .62)], []), 'jyd': (420, 84, '#6d2a1f', [G('정육당', '#f0c24a', .7, .72, 'mjb')], []), 'elin': (640, 100, '#d8d2c4', [G('ELIN HAIR', '#3f3a33', .74, .5, 'mjb')], []), 'nissi': (420, 100, '#efece2', [G('NISSI', '#26241f', .62, .5, 'mo6')], []), 'sunine': (420, 84, '#efe6bc', [G('sunine kitchen', '#5b4a2c', .8, .4, 'nu')], []), 'phone': (520, 90, '#e8792e', [G('휴대폰', W, .5, .66)], []), 'bsb': (420, 90, '#f2c32c', [G('벽산부동산', '#23201c', .84, .66)], []), 'bsbv': (90, 260, '#f2b52c', [TT('부동산', 'g9', '#c0301f', .5, .5, .7, .84, v=1)], []), 'ssal': (380, 84, '#2c4f36', [G('삼덕쌀상회', '#f0e6d0', .82, .6)], []),
 'pc': (900, 130, '#2c2a2b', [G('1%', W, .09, .5, cx=.4), G('PC', '#e6c62e', .09, .5, cx=.51), G('ARENA', W, .24, .5, cx=.69), G('PREMIUM PC CAFE', '#a9a7a6', .24, .18, 'mo5', cx=.15)], []), 'bru': (900, 170, '#e4e2dc', [G('BRUNCH CAFE', '#7a7266', .5, .26, 'g8', cx=.38), G('37.5', '#7a7266', .16, .36, 'g8', cx=.76)], [('b', '#b9b5ab', .02, .1, .98, .9, .03, .1)]), 'tk': (360, 80, None, [G('태광빌딩', '#5f8a86', .84, .7)], []), 'sumi': (130, 480, '#eeedf0', [TT('수미', 'mjb', '#3a3550', .5, .5, .6, .3, v=1)], []),
 'tri': (900, 260, '#26282b', [G('triniel', W, .42, .52, 'nu', cx=.36), G('트리니엘어학원', '#e8e6e2', .16, .1, cx=.86, cy=.84)], [('r', '#b9a49c', .015 + i * .0285, .05, .031 + i * .0285, .95) for i in range(34)]), 'triv': (130, 560, '#4a322c', [TT('triniel', 'nu', '#e6dfe8', .5, .5, .66, .84, v=1)], [('r', '#6b4a41', 0, i / 24, 1, i / 24 + .02) for i in range(24)]), 'art': (560, 300, '#2b3a30', [G('Creativity', '#e8a13a', .6, .2, 'nu', cx=.62, cy=.24), G('stARTs', '#5fb0c8', .4, .2, 'nu', cx=.66, cy=.5), G('here', '#e0588a', .3, .2, 'nu', cx=.7, cy=.77)], [('e', '#e9e9e4', .2, .6, .3), ('e', '#d9542f', .14, .5, .06), ('e', '#2f6fc0', .24, .48, .06), ('e', '#3f9f5a', .16, .72, .06), ('e', '#f0c23c', .28, .66, .06)]), 'face': (420, 300, '#1c1d20', [G('MY FACE', '#ef7fae', .5, .2, 'nu')], [('e', ('#f0d8c0', '#e9c8a8', '#f4e2cc')[i % 3], .08 + (i * 37 % 84) / 100, .12 + (i * 23 % 76) / 100, .055) for i in range(34)]),
}
def stain(w=512, h=640):                                # 교회 아치 색유리
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); M = Image.new('L', (w, h), 0); D = ImageDraw.Draw(M); D.pieslice((0, 0, w, w), 180, 360, fill=255); D.rectangle((0, w // 2, w, h), fill=255); g = Image.new('RGBA', (w, h), (40, 34, 38, 255)); d = ImageDraw.Draw(g); q = random.Random(4)
    for i in range(6):
        for j in range(8): c = hx(q.choice(['#4a4650', '#574a58', '#3f4650', '#6a3f52', '#45555a', '#53434a'])); d.rectangle((i * w / 6 + 5, j * h / 8 + 5, (i + 1) * w / 6 - 5, (j + 1) * h / 8 - 5), fill=(*c, 255))
    d.arc((w * .22, w * .22, w * .78, w * .78), 180, 360, fill=(30, 26, 28, 255), width=10); im.paste(g, (0, 0), M); return im
def textures():
    T = {}; f = lambda c: Image.new('RGB', (256, 256), hx(c))
    T['asphalt'] = noise(noise(f('#66666a'), 9, 1), 3, 2, 3), [7, 7]; T['park'] = t.park(), [2.45, 5]; T['grass'] = noise(noise(f('#5a7440'), 13, 4), 4, 5, 3), [7, 7]; T['paver'] = noise(blocks(256, 256, 8, 4, '#8f8d88', ['#b0ada6', '#a6a39c', '#b8b5ad', '#a09d96']), 4, 7), [3, 3]; T['conc'] = noise(noise(blocks(256, 256, 2, 2, '#a29f97', ['#c3c0b8', '#bebbb3'], 3, 0), 4, 3), 4, 4, 6), [8, 8]
    q = f('#c06f4c'); d = ImageDraw.Draw(q); d.ellipse((40, 60, 200, 190), fill=hx('#d8a04a')); d.ellipse((150, 10, 250, 90), fill=hx('#7fae6a')); T['rubber'] = noise(q, 7, 44), [9, 9]; T['court'] = noise(f('#4d7f5c'), 6, 45), [9, 9]; T['curb'] = noise(Image.new('RGB', (64, 64), hx('#b5b3ad')), 5, 13), [2, 2]
    T['vblock'] = vblock(), [3.2, 3.2]; T['pstone'] = pstone(), [5, 5]; T['picket'] = picket(), [3.6, 1.25]; T['rail'] = t.rail(col=(150, 152, 152), n=20), [4, 1.1]; T['mtile'] = tile(['#c9c8c6', '#c2c1bf', '#cfcecc', '#bdbcba'], '#8f8e8b'), [4.2, 4.2]; T['twin'] = twin(), [6, 1.9]; T['twin1'] = twin(n=1, w=128, s=4), [1.2, 1.9]; T['shopf'] = twin('#3a3d40', ('#3d5054', '#4a5f61', '#33454a', '#5b6f70'), 4, 512, 224, 7), [6, 3]
    T['pink'] = tile(['#c79e8b', '#c29784', '#cda593'], '#8d6a5b', 12, 8, s=21), [2.4, 2.4]; T['maroon'] = tile(['#5b2f2c', '#54302b', '#633531'], '#a0786a', 3, 3, s=31), [4.5, 3]; T['wall'] = noise(f('#d5cfc3'), 5, 9), [5, 5]
    q = Image.new('RGB', (512, 256), hx('#e6e6e2')); d = ImageDraw.Draw(q); t.win(d, 30, 60, 210, 190, 3, '#f3f3f0'); t.win(d, 270, 90, 330, 160, 1); t.win(d, 390, 60, 480, 190, 2); [d.rectangle((x, 140, x + 2, 206), fill=hx('#7d7c78')) for x in range(22, 222, 9)]; d.rectangle((20, 138, 222, 142), fill=hx('#6b6a66')); T['aptw'] = noise(q, 3, 12), [9, 2.8]
    q = Image.new('RGB', (128, 128), (150, 150, 150)); d = ImageDraw.Draw(q); R = random.Random(6); [d.ellipse((x, y, x + R.uniform(4, 9), y + R.uniform(3, 7)), fill=(v, v, v)) for x, y, v in [(R.uniform(-5, 128), R.uniform(-5, 128), R.choice([255, 225, 190, 120, 105])) for _ in range(420)]]; T['leaf'] = q, [2, 2]; T['signarch'] = arch(), [1, 1]; T['signstain'] = stain(), [1, 1]
    T['siding'] = noise(noise(Image.fromarray(np.tile(np.where((np.arange(256) % 32 < 5)[:, None, None], np.array([58, 50, 42]), np.array([108, 97, 82])), (1, 256, 1)).astype(np.uint8)), 7, 14), 6, 15, 4), [3, 2.4]; T['white'] = noise(noise(f('#dfe1e6'), 4, 16), 4, 17, 9), [8, 8]; T['bstone'] = tile(['#b9b1a6', '#b2aa9f', '#c0b8ad'], '#857d73', 4, 4, s=41), [4.8, 3.0]; T['lgran'] = tile(['#c4c3c6', '#bebdc0', '#cac9cc'], '#96959a', 5, 3, s=51), [4.5, 3.6]; T['gbrick'] = tile(['#b9c0a8', '#b2b9a1', '#c1c8b1'], '#8a917c', 14, 6, s=61), [2.4, 1.6]
    T['rough'] = noise(noise(blocks(512, 512, 5, 5, '#6d6a66', ['#a9a6a1', '#9a9792', '#b6b3ae', '#8f8c87'], 6, .5, 0), 16, 71), 14, 72, 5), [3.4, 2.4]; T['blueg'] = twin('#1f4a86', ('#2f6db4', '#2a62a6', '#3a7cc4', '#245894'), 4, 512, 224, 9), [5.2, 3.3]
    q = Image.new('RGB', (256, 192), hx('#eceeee')); d = ImageDraw.Draw(q); t.win(d, 12, 12, 244, 180, 2, '#eceeee'); T['gwin'] = noise(q, 2, 5), [1, 1]; q = Image.new('RGB', (256, 192), hx('#232427')); d = ImageDraw.Draw(q); t.win(d, 12, 12, 244, 180, 3, '#232427'); T['kwin'] = noise(q, 2, 6), [1, 1]
    q = f('#2b2a29'); d = ImageDraw.Draw(q); [d.rectangle((8, y, 248, y + 6), fill=hx('#6b6763')) for y in range(6, 250, 16)]; T['louv'] = q, [1, 1]
    o = {}
    for k, (im, s) in T.items(): b = io.BytesIO(); im.save(b, 'WEBP', quality=86, method=4, exact=True); o[k] = (b.getvalue(), s)
    cell = {'arch': ('signarch', 0, 0, 1, 1), 'stain': ('signstain', 0, 0, 1, 1)}
    for name, SG in (('sign', SIGNS), ('sign2', SIGN2)): atlas(name, SG, o, cell)
    return o, cell
def atlas(name, SG, o, cell):
    A = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); x = y = 4; rh = 0
    for k, (w, h, bg, tx, sp) in sorted(SG.items(), key=lambda q: -q[1][1]):
        w, h = round(w * .86), round(h * .86)
        im = Image.new('RGBA', (w, h), (*hx(bg), 255) if bg else (0, 0, 0, 0)); [shape(im, q) for q in sp]; [put(im, q) for q in tx]
        if x + w > 2044: x = 4; y += rh + 6; rh = 0
        A.paste(im, (x, y)); cell[k] = (name, x / 2048, y / 2048, (x + w) / 2048, (y + h) / 2048); x += w + 6; rh = max(rh, h)
    assert y + rh < 2048, y + rh; b = io.BytesIO(); A.save(b, 'WEBP', quality=90, exact=True); o[name] = (b.getvalue(), [1, 1])
