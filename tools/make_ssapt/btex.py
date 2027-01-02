# 무늬와 간판. 공개 사진으로 확인된 이름만 넣었다. 상표 그림은 만들지 않고 글자만 — ssapt_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('pu_btex', os.path.join(H_, '../make_prugio/btex.py')); T4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T4)
import skin
b, N, TT, noise, blocks, hx, W, wins = T4.b, T4.N, T4.TT, T4.noise, T4.blocks, T4.hx, T4.W, T4.wins
b.SIGNS = {
 'logo': (360, 150, None, [N('래미안', '#3f8f8c', .8, 'g8')], []),
 'gname': (900, 170, None, [N('신당동 삼성아파트', '#5a5046', .94, 'g9', sh='#f3ead8')], []),
 'info': (360, 560, '#5d5a5f', [N('단지종합안내', '#ece4c8', .78, 'g8', cy=.34)], [('r', '#d9a9cf', .14, .46, .86, .92)]),
 'office': (620, 110, None, [N('관리사무소', '#3c3a37', .8, 'g8', sh='#e9e3d6')], []),
 'saname': (620, 200, None, [N('삼성아파트', '#4a4f57', .82, 'g9', cy=.32, sh='#efe2c4'), N('신당동', '#4a4f57', .4, 'g8', cy=.8, sh='#efe2c4')], []),
 'taek': (900, 170, '#23407a', [N('삼성태권도장', W, .72, 'g9')], []), 'angel': (900, 150, '#f3f4f2', [N('비지팅엔젤스', '#c8527a', .7, 'g8')], []),
 'gs': (720, 120, '#f1f4f6', [N('GS25', '#2458a8', .3, 'mo6')], [('r', '#2f8fc8', 0, .84, 1, 1), ('r', '#3fa06a', 0, 0, 1, .1)]), 'easy': (620, 150, '#26282c', [N('이지수학', '#f1ede2', .74, 'g9')], []),
 'park': (420, 90, '#f2f2ee', [N('지하주차장', '#3a4a3f', .8, 'g8')], []), 'p2': (200, 90, '#4a4d50', [N('P2', '#f2efe2', .5, 'mo6')], []),
}
b.SIGN2 = {}; b.FIXED = {'park', 'p2', 'office', 'saname'}; SHOPC = b.SHOPC
NAME = {'logo': '옆벽 꼭대기 로고', 'gname': '단지 이름(돌벽)', 'info': '단지종합안내판', 'taek': '삼성태권도장', 'angel': '비지팅엔젤스', 'gs': 'GS25', 'easy': '이지수학'}; sname = lambda k: NAME.get(k) or b.sname(k)
def textures():
    o, cell = T4.textures(); T = {}; q = random.Random(41); f = lambda c, w=256, h=256: Image.new('RGB', (w, h), hx(c))
    im = f('#6f6a60', 1024, 512); d = ImageDraw.Draw(im); y = 0      # 켜쌓은 자연석 담
    while y < 512:
        h = q.choice([34, 42, 52, 60]); h = min(h, 512 - y) if 512 - y - h > 24 else 512 - y; x = -q.randrange(60)
        while x < 1024: w = q.randrange(70, 210); c = hx(q.choice(['#b9ad96', '#c6bba4', '#a89c86', '#cfc5b0', '#9f9580', '#bdb4a2'])); d.rectangle((x + 2, y + 2, x + w - 2, y + h - 2), fill=c); d.line((x + 2, y + 3, x + w - 2, y + 3), fill=tuple(min(255, v + 22) for v in c), width=3); d.line((x + 2, y + h - 3, x + w - 2, y + h - 3), fill=tuple(int(v * .72) for v in c), width=3); x += w
        y += h
    T['lstone'] = noise(im, 9, 42), [7.2, 3.6]
    im = f('#d8cdb9', 1024, 256); d = ImageDraw.Draw(im)            # 문 앞 돋을새김 돌벽
    for i in range(26): x, y = q.randrange(-40, 1000), q.randrange(10, 200); w, h = q.randrange(60, 190), q.randrange(24, 70); k = q.uniform(.9, 1.06); P = [(x, y + q.randrange(12)), (x + w, y + q.randrange(14)), (x + w - q.randrange(20), y + h), (x + q.randrange(18), y + h - q.randrange(10))]; d.polygon(P, fill=tuple(min(255, int(v * k)) for v in hx('#d8cdb9'))); d.line([P[3], P[2], P[1]], fill=hx('#a3977f'), width=3); d.line([P[3], P[0], P[1]], fill=hx('#efe7d6'), width=2)
    T['relief'] = noise(im, 6, 43), [12, 3]
    T['pavg'] = noise(noise(blocks(512, 512, 8, 16, '#8d8d8a', ['#a6a6a2', '#adada9', '#9e9e9a'], 2, 1, 0), 5, 46), 4, 47), [3.2, 3.2]; T['courtg'] = noise(f('#4b7a55'), 6, 48), [6, 6]; T['courtv'] = noise(f('#5c6b5c'), 8, 49), [6, 6]
    T['btile'] = noise(blocks(512, 512, 8, 12, '#b9a98c', ['#d9cbb0', '#decfb5', '#d3c5a9'], 2, 1, 0), 5, 44), [3.6, 3.6]; T['gtile'] = noise(blocks(512, 512, 8, 16, '#8b8a86', ['#a9a8a3', '#b1b0ab', '#a19f9a'], 2, 1, 0), 5, 45), [3.2, 3.2]
    T['w_st'] = wins('#4f5458', ('#4f6f78', '#5b7d86', '#45636b', '#7b969b'), q, 4, None, (.05, .95)), [1, 1]
    for k, (im, s) in {**T, **skin.skins()}.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=88, method=4); o[k] = (u.getvalue(), s)
    from PIL import ImageFont
    fp = lambda s: ImageFont.truetype(next(p for p in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)), s)
    for n in range(101, 118):
        for g, c in (('d', '#4a4f57'), ('w', '#eef0f2')):
            im = Image.new('RGBA', (256, 128), (*hx(c), 0)); d = ImageDraw.Draw(im); F = fp(108); bb = d.textbbox((0, 0), str(n), font=F); d.text((128 - (bb[0] + bb[2]) / 2, 64 - (bb[1] + bb[3]) / 2), str(n), font=F, fill=c); u = io.BytesIO(); im.save(u, 'WEBP', quality=90, exact=True); o[f'signN{n}{g}'] = (u.getvalue(), [1, 1])
    im = Image.new('RGBA', (1100, 190), (238, 240, 242, 0)); d = ImageDraw.Draw(im); F = fp(150); x = 20
    for ch in 'RAEMIAN': bb = d.textbbox((0, 0), ch, font=F); d.text((x - bb[0], 95 - (bb[1] + bb[3]) / 2), ch, font=F, fill='#eef0f2'); x += bb[2] - bb[0] + 34
    im = im.crop((0, 0, x, 190)).rotate(-90, expand=True); u = io.BytesIO(); im.save(u, 'WEBP', quality=90, exact=True); o['signR'] = (u.getvalue(), [im.width / im.height, 1])
    return o, cell
MASKS = (*T4.MASKS, 'signR', *[f'signN{n}{g}' for n in range(101, 118) for g in 'dw'])
if __name__ == '__main__': o, c = textures(); print(sorted(o)); print({k: v for k, v in c.items() if k in b.SIGNS}); print(sum(len(v[0]) for v in o.values()) // 1024)
