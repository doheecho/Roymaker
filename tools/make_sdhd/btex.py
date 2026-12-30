# 무늬와 글씨: 하이베르 무늬에 쪼갠 블록 옹벽·담쟁이·파란 난간을 더한다. 글씨는 단지 이름·안내만(상표 없음)
import os, io, random, importlib.util
from PIL import Image, ImageDraw
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('hv_btex', os.path.join(H_, '../make_hyver/btex.py')); hv = importlib.util.module_from_spec(_s); _s.loader.exec_module(hv)
b, N, hx, noise, TT = hv.b, hv.N, hv.hx, hv.noise, hv.TT
b.SIGNS = {
 'gate': (700, 150, None, [N('신당현대', '#1f6f3f', .62, 'g9', cx=.58)], [('p', '#2f9a4c', [(.15, .12), (.24, .86), (.06, .86)])]),
 'gatev': (150, 760, '#1f8f46', [TT('신당현대아파트', 'g9', '#f0e6a8', .5, .57, .62, .8, v=1)], [('p', '#e9eef0', [(.5, .02), (.82, .13), (.18, .13)])]),
 'gmid': (900, 150, None, [N('금호중학교', '#2b3a55', .8, 'g9')], []), 'gmid2': (620, 200, '#8d979f', [N('금호중학교', '#23282c', .84, 'mjb')], []),
 'stone': (620, 200, '#8d979f', [N('신당현대아파트', '#23282c', .84, 'mjb')], []),
 'secu': (560, 90, '#2a2c30', [N('경비실', '#e8e9ea', .3, 'g8')], []), 'office': (560, 100, '#f1f1ec', [N('관리사무소', '#2a3f66', .6, 'g8')], []), 'slow': (420, 160, '#f0dc3a', [N('서 행', '#24243a', .6, 'g9')], []), 'senior': (560, 100, '#e9e6dc', [N('경로당', '#4a3a2c', .42, 'g8')], [])}
b.SIGN2 = {}; b.FIXED = set(b.SIGNS); SHOPC = b.SHOPC; NAME = {}; sname = lambda k: NAME.get(k) or b.sname(k)
def textures():
    o, cell = hv.textures(); T = {}; R = random.Random
    def sblock(s=1):                                     # 쪼갠 면 블록 옹벽
        r = R(s); q = Image.new('RGB', (512, 512), hx('#4b463d')); d = ImageDraw.Draw(q)
        for j in range(12):
            for i in range(-1, 7):
                x = i * 85 + (42 if j % 2 else 0); y = j * 42.7; c = hx(r.choice(['#8f8776', '#867e6e', '#99917f', '#7d7566', '#a19987'])); d.polygon([(x + 3, y + r.uniform(3, 8)), (x + 42, y + r.uniform(2, 6)), (x + 82, y + r.uniform(3, 8)), (x + 81, y + 38), (x + 4, y + 39)], fill=c); d.line((x + 5, y + 7, x + 80, y + 7), fill=tuple(min(255, v + 26) for v in c), width=4)
        return noise(noise(q, 7, s), 7, s + 1, 4)
    def ivy(base, s=2, n=2600, cols=('#3f6b2c', '#4f7f34', '#5f933e', '#34591f', '#6fa349')):
        r = R(s); q = base.copy(); d = ImageDraw.Draw(q)
        for i in range(n):
            x, y, a = r.uniform(0, 512), r.uniform(0, 512), r.uniform(9, 17); c = hx(r.choice(cols)); P = [(x, y - a), (x + a * .9, y - a * .2), (x + a * .5, y + a * .8), (x - a * .5, y + a * .8), (x - a * .9, y - a * .2)]
            for k in (0, -512, 512): d.polygon([(u + k, v) for u, v in P], fill=c)
        return noise(q, 5, s)
    sb = sblock(); T['sblock'] = sb, [6, 5]; T['ivy'] = ivy(sb), [5, 5]; T['ivyc'] = ivy(noise(noise(Image.new('RGB', (512, 512), hx('#8e8c86')), 6, 3), 6, 4, 5), 7, 900), [6, 6]
    q = noise(noise(Image.new('RGB', (512, 512), hx('#a5a39c')), 7, 11), 9, 12, 5); d = ImageDraw.Draw(q); [d.rectangle((0, y, 512, y + 4), fill=hx('#77756e')) for y in (0, 256)]; [d.rectangle((x, 0, x + 3, 512), fill=hx('#86847d')) for x in (0, 256)]; T['cwall2'] = noise(q, 3, 13), [5, 5]
    q = noise(noise(Image.new('RGB', (512, 512), hx('#d8cdb2')), 5, 21), 6, 22, 6); T['sand'] = q, [8, 8]
    q = Image.new('RGBA', (256, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 9), fill=(74, 134, 190, 255)) for y in (4, 48, 92)]; [d.rectangle((x, 0, x + 11, 128), fill=(60, 116, 170, 255)) for x in (0, 128)]; T['brail'] = q, [3.4, 1]
    q = Image.new('RGBA', (256, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.rectangle((0, 2, 256, 10), fill=(196, 200, 204, 255)); d.rectangle((0, 20, 256, 25), fill=(188, 192, 196, 255)); [d.rounded_rectangle((x + 4, 28, x + 26, 122), 11, outline=(190, 194, 198, 255), width=5) for x in range(0, 256, 32)]; d.rectangle((0, 0, 9, 128), fill=(168, 172, 176, 255)); T['urail'] = q, [2.6, 1.1]
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o, cell
