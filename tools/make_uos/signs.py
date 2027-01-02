# 바꿔 끼우는 간판: 자리마다 네모 한 장(재질 이름 = 자리 이름). 로고는 그리지 않고 비워 둔다 → uos_sign_editor.html에서 이미지를 넣는다
from arch import *
from PIL import ImageFont
def slot(a, b, y, w, h, o): f = Wl(a, b); return dict(c=[float(v) for v in f(f.L / 2, y, o)], u=[float(f.d[0]), 0, float(f.d[1])], w=w, h=h)
_m = bx(fB, 340, 458, 583, 682).bounds; _t = bx(fB, 915, 1092, 100, 314).bounds; _g = fC((305, 190))[0]; _a = -.9
SLOTS = {                                                     # 이름: (설명, 자리, 바탕색 | None, 글, 글색)
    'emblem': ('100주년기념관 벽의 매 그림', slot((_m[0], _m[3]), (_m[2] - 7, _m[3]), 27.4, 14, 13, .1), None, '', '#ffffff'),
    'gate': ('정문 표지석의 교표', slot((-330.2, 17.2), (-328.1, 17.2), H(-323, 18) + .86, 1.5, 1.1, .06), None, '', '#ffffff'),
    'subway': ('미래관 1층 샌드위치 가게', slot((_t[0] + 2, _t[3]), (_t[0] + 8.4, _t[3]), 13.2, 6.4, 1.1, -1.95), '#1d8a4a', 'SUBWAY', '#f4d23a'),
    'bank': ('미래관 1층 은행', slot((_t[0] + 15, _t[3]), (_t[0] + 27, _t[3]), 13.1, 9, 1.0, -1.95), '#2a66b8', '우리은행', '#ffffff'),
    'map': ('정문 캠퍼스 안내도', dict(c=[float(_g[0] - sin(_a) * .16), H(*_g) + 1.85, float(_g[1] + cos(_a) * .16)], u=[cos(_a), 0, sin(_a)], w=5.2, h=1.5), '#eef1ea', '캠퍼스 안내도', '#27457e'),
    'court1': ('농구장 가운데 무늬(서쪽)', dict(c=[float(bx(fA, 547, 712, 238, 333).centroid.x), 9.07, float(bx(fA, 547, 712, 238, 333).centroid.y)], u=[1, 0, 0], w=3.4, h=3.4, flat=1), None, '', '#ffffff'),
    'court2': ('농구장 가운데 무늬(동쪽)', dict(c=[float(bx(fA, 712, 884, 230, 330).centroid.x), 9.07, float(bx(fA, 712, 884, 230, 330).centroid.y)], u=[1, 0, 0], w=3.4, h=3.4, flat=1), None, '', '#ffffff')}
def image(s, bg, t, col):
    W = 1024 if s['w'] / s['h'] > 2 else 512; h = max(8, round(W * s['h'] / s['w'])); im = Image.new('RGBA', (W, h) if bg else (8, 8), bg or (255, 255, 255, 0))
    if bg and t: d = ImageDraw.Draw(im); z = h * .62; f = ImageFont.truetype(KR, int(z), index=3); q = d.textlength(t, f); z = z * min(1, W * .86 / q); f = ImageFont.truetype(KR, int(z), index=3); d.text((W / 2, h / 2), t, fill=col, font=f, anchor='mm')
    return im
def run(out):
    for k, (n, s, bg, t, c) in SLOTS.items():
        u, v = A(*s['u']) * s['w'] / 2, (A(0, 0, -1) if s.get('flat') else A(0, 1, 0)) * s['h'] / 2; p = A(*s['c']); tx('sign_' + k, image(s, bg, t, c), (1, 1), 92, alpha='MASK', rough=.6, glow=.05); quad('sign_' + k, p - u - v, p + u - v, p + u + v, p - u + v, '#ffffff', ((0, 1), (1, 1), (1, 0), (0, 0)))
    save(f'{out}/signs.glb', '서울시립대_간판', (0, 0))
    js = {k: dict(n=n, **{a: b for a, b in s.items()}, bg=bg or '', t=t, fc=c) for k, (n, s, bg, t, c) in SLOTS.items()}; h = open(os.path.join(HERE, 'editor.html'), encoding='utf8').read().replace('/*SLOTS*/', json.dumps(js, ensure_ascii=False, separators=(',', ':'))); open(ROOT + 'uos_sign_editor.html', 'w', encoding='utf8').write(h)
if __name__ == '__main__': TEX.clear(); run(sys.argv[1])
