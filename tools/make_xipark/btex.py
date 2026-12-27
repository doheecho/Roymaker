# 무늬와 간판. 상호·전화번호만 일반 글꼴로 쓴다(로고 도안은 넣지 않는다 — xipark_sign_editor.html에서 이미지로 바꾼다)
import os, io, importlib.util
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bs_btex', os.path.join(H_, '../make_byeoksan/btex.py')); b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b)
G, W, noise, blocks, hx = b.G, b.W, b.noise, b.blocks, b.hx
b.SIGNS = {
 'gate': (900, 110, None, [G('신금호파크자이', '#e9e6df', .74, .7, 'g7', cx=.6), G('Xi', '#e9e6df', .1, .6, 'mo6', cx=.1)], []),
 'xiA': (760, 100, None, [G('신금호파크자이', '#e0a52c', .56, .84, cx=.3, sh='#5a4215'), G('2236-4565', '#e0a52c', .36, .6, cx=.8, sh='#5a4215')], []), 'first': (640, 100, None, [G('퍼스트부동산', '#f3f1ea', .58, .74, cx=.32, sh='#444444'), G('2281-5900', '#c23a2e', .32, .5, cx=.8)], []),
 'isaac': (620, 160, '#fbfaf7', [G('isaac toast', '#d4292f', .8, .5, 'nu')], [('r', '#d4292f', 0, 0, 1, .045), ('r', '#d4292f', 0, .955, 1, 1)]), 'jab': (640, 100, None, [G('신금호자이 부동산', '#1f6b3f', .9, .78, sh='#cfd6cf')], []),
 'ones': (560, 90, None, [G("One'S Hair", '#e9e7e0', .7, .8, 'mo6', cx=.38, sh='#55585a'), G('미용실', '#d6d3ca', .18, .4, cx=.88)], []), 'ace': (620, 110, None, [G('에이스', '#ee7d22', .38, .86, cx=.21, sh='#6b3a12'), G('2256-0011', '#f7efe4', .52, .56, cx=.71)], [('r', '#e07a26', .42, .18, 1, .86)]),
 'cu': (900, 110, '#8bc53f', [G('CU', '#5b2d86', .14, .74, cx=.3), G('편의점', W, .1, .4, cx=.12)], []), 'myung': (560, 100, None, [G('명품', '#2f56b4', .3, .84, cx=.17, sh='#dfe3ee'), G('2299-3377', '#2f56b4', .52, .56, cx=.68)], []),
 'phill': (640, 130, '#2e6468', [G('파크힐', '#dfeceb', .34, .52, cx=.26), G('2296-8001', '#c9dcdb', .38, .32, cx=.73)], []), 'gimbap': (560, 120, '#fbf8ee', [G('신금호', '#2f7d43', .28, .56, cx=.18), G('김밥', '#d8352b', .26, .62, cx=.5), G('반찬', '#e88a1e', .26, .62, cx=.81)], []),
 'book': (700, 100, None, [G('신간할인', '#e0702a', .3, .72, cx=.17, sh='#ffffff'), G('양지서점', '#2f8f6a', .34, .8, cx=.53, sh='#ffffff'), G('2234-3691', '#b8452a', .24, .42, cx=.86)], []),
 'subE': (700, 130, None, [G('SUBWAY', '#f7d53a', .84, .7, 'g9')], []), 'subS': (700, 130, None, [G('SUBWAY', '#f7d53a', .84, .7, 'g9')], []), 'subad': (300, 260, '#f3f0e6', [G('EAT FRESH', '#1e8a45', .84, .2, cy=.86)], [('e', '#e2b069', .5, .34, .34), ('r', '#6cae3e', .16, .4, .84, .5), ('r', '#d8433a', .18, .5, .82, .58), ('e', '#d49a52', .5, .66, .3)]),
 'well': (1000, 150, '#ee7a26', [G('WELLPICK MARKET', '#3a2a1c', .5, .34, 'mo5', cx=.42, cy=.48), G('TEL 2232-8600', '#5a3a20', .16, .16, 'mo5', cx=.88, cy=.8)], []), 'multi': (420, 330, '#f2f2ef', [G('베지네일', '#4a4a4a', .5, .16, cy=.12), G('메이디지·미세스주', W, .8, .16, cy=.37), G('월드크리닝', W, .6, .17, cy=.62), G('당근 아이스크림', '#f0a23a', .8, .16, cy=.87)], [('r', '#26262a', 0, .25, 1, .5), ('r', '#1f78c0', 0, .5, 1, .75), ('r', '#2a2623', 0, .75, 1, 1)]),
 'tel1': (520, 80, None, [G('2236-4565', '#e8e6e0', .9, .8, 'mo6')], []), 'tel2': (520, 80, None, [G('2281-5900', '#e8e6e0', .9, .8, 'mo6')], []), 'kid': (760, 90, None, [G('구립 신금호자이어린이집', '#f4f6f4', .92, .8, 'g7', sh='#4f7a74')], []),
 'inout': (700, 70, None, [G('IN', '#e8e8e4', .08, .7, cx=.2), G('OUT', '#e8e8e4', .1, .7, cx=.8)], []), 'height': (700, 60, '#f3f3ee', [G('차고높이제한 2.3M', '#c8372c', .8, .74)], []), 'office': (460, 80, None, [G('BLOOM CENTER', '#e8e4da', .5, .5, 'mo6', cx=.3), G('생활지원센터', '#e8e4da', .36, .5, cx=.78)], [])}
b.SIGN2 = {}; b.FIXED = {'inout', 'height', 'office', 'subad'}; SHOPC = b.SHOPC; sname = b.sname
def glass(w=512, h=256):                                # 옹벽 위 어두운 유리 난간
    im = Image.new('RGBA', (w, h), (44, 56, 60, 150)); d = ImageDraw.Draw(im); d.polygon([(0, 0), (w * .5, 0), (w * .2, h), (0, h)], fill=(110, 128, 132, 120)); d.rectangle((0, 0, w, 5), fill=(120, 126, 126, 255)); d.rectangle((0, 0, 9, h), fill=(34, 36, 37, 255))
    for x in (30, w - 20):
        for y in (40, h - 40): d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(210, 212, 212, 255))
    return im
def shopf(s=1, fr='#1c1d1f', gl=('#39474c', '#43535a', '#2e3a3f')):      # 가게 유리문
    import random; q = random.Random(s); im = Image.new('RGB', (512, 384), hx(fr)); d = ImageDraw.Draw(im); w = 512 / 4
    for i in range(4):
        x = i * w; c = hx(q.choice(gl)); d.rectangle((x + 5, 78, x + w - 5, 376), fill=c); d.rectangle((x + 5, 8, x + w - 5, 70), fill=tuple(v + 12 for v in c)); d.polygon([(x + 5, 78), (x + w * .7, 78), (x + 5, 300)], fill=tuple(min(255, v + 14) for v in c))
        for _ in range(3): a = q.uniform(x + 8, x + w - 40); e = q.uniform(130, 330); d.rectangle((a, e, a + q.uniform(12, 34), e + q.uniform(14, 40)), fill=hx(q.choice(['#d9c9a8', '#b8603a', '#c9d2d4', '#e6dfd0', '#7a8f5a', '#caa24a'])))
        if i == 1: d.rectangle((x + w - 16, 200, x + w - 12, 260), fill=hx('#c9cccd'))
    d.rectangle((0, 180, 512, 186), fill=hx('#d7dbdb')); return noise(im, 3, s)
def textures():
    o, cell = b.textures(); T = {}; f = lambda c: Image.new('RGB', (256, 256), hx(c))
    T['gwall'] = noise(noise(blocks(512, 512, 5, 4, '#7e7c78', ['#a5a29d', '#9d9a95', '#aaa7a2'], 3, 0, 0), 5, 3), 4, 4, 4), [6.0, 3.6]; T['gdark'] = noise(blocks(512, 512, 8, 4, '#3b3a3a', ['#57555a', '#504e52', '#5d5b5e'], 6, 1, 0), 6, 5), [5, 3.2]
    T['brickw'] = noise(blocks(512, 512, 14, 7, '#7d6552', ['#b28c72', '#a67f66', '#c09c80', '#977259', '#b8947c'], 9, 1.5), 9, 6), [4.2, 3.2]; T['ltile'] = noise(blocks(512, 512, 6, 4, '#a5a29b', ['#cdc9c0', '#c5c1b8', '#d3cfc6'], 4, 1, 0), 4, 8), [4.8, 3.6]
    q = f('#7a5f49'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 3), fill=hx('#4d3b2d')) for y in range(0, 256, 32)]; T['wood'] = noise(noise(q, 9, 9), 7, 10, 3), [1.6, 1.6]; q = noise(noise(f('#3f7f8c'), 9, 11), 7, 12, 6); T['water'] = q, [5, 5]
    q = f('#3e3d3f'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 9), fill=hx('#7b7a7c')) for y in range(4, 256, 24)]; T['louver'] = noise(q, 3, 13), [2, 2.6]; T['subg'] = noise(f('#1f9a48'), 4, 14), [6, 6]; T['teal'] = noise(f('#2e6468'), 4, 15), [6, 6]
    import random; q = Image.new('RGBA', (512, 128), (90, 66, 48, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, 512, y + 13), fill=(112, 82, 60, 255)) for y in (14, 54, 94)]; d.rectangle((0, 0, 26, 128), fill=(84, 60, 44, 255)); T['wfence'] = q, [2.2, 1.2]
    q = Image.new('RGBA', (256, 256), (70, 58, 48, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 4), fill=(74, 62, 52, 255)) for y in range(4, 256, 25)]; [d.rectangle((x, 0, x + 3, 256), fill=(74, 62, 52, 255)) for x in range(0, 256, 64)]; T['wire'] = q, [2.1, 2.1]
    T['bfence'] = b.t.rail(col=(44, 42, 41), n=26), [2.6, 1.2]; T['signglass'] = glass(), [2.4, 1.5]
    for i in range(4): T[f'shop{i}'] = shopf(i + 3), [1, 1]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
