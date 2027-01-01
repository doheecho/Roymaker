# 건물 벽·바닥 무늬. 벽 무늬 한 장 = 가로 칸 수 × 층 수(값은 WALL에 적는다)
import io, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def noise(im, a, s): r = np.random.RandomState(s); return Image.fromarray(np.uint8(np.clip(np.asarray(im.convert('RGB'), float) + r.randn(im.height, im.width, 1) * a, 0, 255)))
def mix(a, b, t): return tuple(round(p + (q - p) * t) for p, q in zip(hx(a), hx(b)))
T, WALL = {}, {}
def wall(k, nb, nf, cw, ch, bg, fn, seed=1, amp=2):
    q = random.Random(seed); im = Image.new('RGB', (nb * cw, nf * ch), hx(bg)); d = ImageDraw.Draw(im)
    for f in range(nf):
        for b in range(nb): fn(d, b * cw, f * ch, cw, ch, q, b, f)
    T[k] = noise(im, amp, seed); WALL[k] = (nb, nf)
def pane(d, x0, y0, x1, y1, cols, q, sky=.25):          # 유리 한 장: 위가 밝은 하늘빛 + 블라인드
    c, e = q.choice(cols), '#dfeaf2'
    for y in range(int(y0), int(y1)): t = (y - y0) / max(1, y1 - y0); d.line((x0, y, x1, y), fill=mix(c, e, sky * (1 - t) ** 1.5))
    if q.random() < .22: d.rectangle((x0, y0, x1, y0 + (y1 - y0) * q.uniform(.2, .55)), fill=mix(c, '#e9e6dc', .55))
def f_main(d, x, y, w, h, q, b, f):                     # 삼성본관: 깊게 파인 네모 창 + 크림색 틀
    o, i = 7, 27; d.rectangle((x, y, x + w, y + h), fill=hx('#e6dfcf')); A = (x + o, y + o, x + w - o, y + h - o); C = (x + i, y + i, x + w - i, y + h - i - 2)
    d.polygon([(A[0], A[1]), (A[2], A[1]), (C[2], C[1]), (C[0], C[1])], fill=hx('#8d8778')); d.polygon([(A[0], A[1]), (C[0], C[1]), (C[0], C[3]), (A[0], A[3])], fill=hx('#b3ac9c')); d.polygon([(A[2], A[1]), (A[2], A[3]), (C[2], C[3]), (C[2], C[1])], fill=hx('#cdc6b5')); d.polygon([(A[0], A[3]), (C[0], C[3]), (C[2], C[3]), (A[2], A[3])], fill=hx('#f3eddf')); pane(d, *C, ['#262c33', '#2e363e', '#39444e'], q, .12)
wall('main', 4, 4, 112, 128, '#e6dfcf', f_main, 1)
def band(bot, gl, line, mul, frac, n=2, joint=None):    # 가로 띠창: 아래 frac은 벽
    def fn(d, x, y, w, h, q, b, f):
        g = h * (1 - frac)
        for i in range(n): pane(d, x + i * w / n, y, x + (i + 1) * w / n - 1, y + g, gl, q)
        for i in range(n): d.line((x + i * w / n, y, x + i * w / n, y + g), fill=hx(mul), width=4)
        d.rectangle((x, y + g, x + w, y + h), fill=hx(bot)); d.line((x, y + g, x + w, y + g), fill=hx(line), width=4); d.line((x, y + 1, x + w, y + 1), fill=hx(line), width=4)
        if joint: d.line((x, y + g, x, y + h), fill=hx(joint), width=2); d.line((x, y + g + h * frac / 2, x + w, y + g + h * frac / 2), fill=hx(joint), width=2)
    return fn
wall('life', 4, 4, 96, 128, '#6b3a34', band('#74413a', ['#1b2026', '#232a31', '#2b333b'], '#45231f', '#3a2420', .44, 2, '#5d312b'), 2)
wall('shin', 4, 4, 96, 128, '#d9d1c5', band('#dcd4c8', ['#4f7397', '#5b80a5', '#476a8c', '#6a8db0'], '#a79f93', '#8fa0ae', .52, 2, '#bdb4a7'), 3)
wall('hsbc', 4, 4, 96, 128, '#a8a49d', band('#aba79f', ['#3f566e', '#4d6781', '#38495b'], '#7c7972', '#5a6068', .46, 2, '#918d85'), 4)
def f_s1(d, x, y, w, h, q, b, f): pane(d, x, y, x + w, y + h * .68, ['#1f3a40', '#28464c', '#1a3035', '#32555c'], q, .2); d.rectangle((x, y + h * .68, x + w, y + h), fill=hx('#1c2628')); [d.line((x, y + h * t, x + w, y + h * t), fill=hx('#93a3a5'), width=3) for t in (.69, .97)]; d.line((x, y, x, y + h * .68), fill=hx('#4a6266'), width=2)
wall('s1', 4, 4, 96, 128, '#1c2628', f_s1, 5)
def curtain(gl, sp, mul, n, spf, w1=2, fin=None):       # 유리 외벽: 층마다 얇은 띠(sp)
    def fn(d, x, y, w, h, q, b, f):
        for i in range(n): a = x + i * w / n; pane(d, a, y, a + w / n, y + h * (1 - spf), gl, q, .35); d.rectangle((a, y + h * (1 - spf), a + w / n, y + h), fill=hx(q.choice(sp)))
        d.line((x, y + h * (1 - spf), x + w, y + h * (1 - spf)), fill=hx(mul), width=w1); d.line((x, y + h - 2, x + w, y + h - 2), fill=hx(mul), width=w1)
        for i in range(n): a = x + i * w / n; d.line((a, y, a, y + h), fill=hx(mul), width=w1); fin and d.rectangle((a, y, a + 6, y + h), fill=hx(fin))
    return fn
wall('tprg', 4, 4, 112, 128, '#7f9db8', curtain(['#5f86ad', '#6c93ba', '#7ea4c8', '#557a9f'], ['#9fb9cf', '#93aec6'], '#c9d6e0', 2, .22, 2, '#e9eef1'), 6)
wall('cityg', 4, 4, 112, 128, '#4f7d92', curtain(['#35647c', '#3f718a', '#4b8099', '#2e586e'], ['#6fa0ae', '#659aa9'], '#a9c3cb', 2, .26), 7)
wall('emart', 4, 4, 112, 128, '#7fa6cf', curtain(['#6a93c4', '#77a0cf', '#86add8', '#5f88b8'], ['#8fb2da', '#86aad2'], '#b9cfe6', 2, .1, 2), 8)
wall('kbg', 4, 4, 96, 128, '#2f3c4c', curtain(['#26384c', '#2f455d', '#3a536d'], ['#3b4b5c'], '#7d8a97', 2, .3), 9)
def f_kcg(d, x, y, w, h, q, b, f):                      # 상공회의소 유리동: 푸른 창 + 옥빛 불투명 유리, 가는 가로줄 두 겹
    for i in range(2): a = x + i * w / 2; pane(d, a, y, a + w / 2, y + h * .56, ['#5f87a3', '#6c94ae', '#547a95', '#7aa2b8'], q, .4); d.rectangle((a, y + h * .56, a + w / 2, y + h), fill=hx(q.choice(['#a5c8c6', '#aed0cd', '#9cc0bf']))); d.line((a, y, a, y + h), fill=hx('#6f8488'), width=2)
    for t, c, v in ((.56, '#4d5c60', 4), (.62, '#7d9294', 2), (.9, '#7d9294', 2), (.97, '#4d5c60', 4)): d.line((x, y + h * t, x + w, y + h * t), fill=hx(c), width=v)
wall('kcg', 4, 4, 128, 128, '#a5c8c6', f_kcg, 10)
def f_kcf(d, x, y, w, h, q, b, f):                      # 돌기둥 사이 유리, 두 층마다 굵은 처마띠
    pane(d, x + 18, y, x + w - 2, y + h * .74, ['#4d6f88', '#5b7f98', '#67909f', '#3f5d73'], q, .35); d.rectangle((x + 18, y + h * .74, x + w, y + h), fill=hx('#9dbab8')); d.line((x + 18 + (w - 18) / 2, y, x + 18 + (w - 18) / 2, y + h), fill=hx('#66767a'), width=3); d.line((x + 18, y + h * .74, x + w, y + h * .74), fill=hx('#55666a'), width=3)
    d.rectangle((x, y, x + 20, y + h), fill=hx('#aaa59d')); d.line((x + 20, y, x + 20, y + h), fill=hx('#6f6c66'), width=3)
    if f % 2 == 1: d.rectangle((x, y + h - 14, x + w, y + h), fill=hx('#6b6c6c')); d.line((x, y + h - 15, x + w, y + h - 15), fill=hx('#c9c5bd'), width=3)
wall('kcf', 4, 4, 104, 128, '#aaa59d', f_kcf, 11)
def punched(wc, line, gl, m, sill=None, n=1):           # 벽에 뚫린 창
    def fn(d, x, y, w, h, q, b, f):
        d.line((x, y, x + w, y), fill=hx(line), width=2); d.line((x, y, x, y + h), fill=hx(line), width=2); a, t, r, bt = x + w * m[0], y + h * m[1], x + w * m[2], y + h * m[3]; d.rectangle((a - 3, t - 4, r + 3, bt + 2), fill=mix(line, '#000000', .25)); g = (r - a) / n
        for i in range(n): pane(d, a + i * g, t, a + (i + 1) * g - (2 if n > 1 else 0), bt, gl, q, .2)
        sill and d.rectangle((a - 5, bt + 2, r + 5, bt + 8), fill=hx(sill))
    return fn
wall('pac', 4, 4, 96, 112, '#d3cabb', punched('#d3cabb', '#b5ac9d', ['#26323f', '#2f3f4f', '#3c5065'], (.27, .22, .77, .78), '#e6dfd2'), 12)
wall('byv', 4, 4, 96, 112, '#e8e2d6', punched('#e8e2d6', '#cfc8ba', ['#3b4c60', '#4b5f75', '#2f3d4d'], (.12, .24, .88, .72), None, 2), 13)
def f_byw(d, x, y, w, h, q, b, f): [(d.rectangle((x + i * w / 2, y + j * h / 2, x + (i + 1) * w / 2, y + (j + 1) * h / 2), fill=hx(q.choice(['#e9e3d7', '#ece7dc', '#e5dfd2'])), outline=hx('#c9c1b2'), width=2)) for i in range(2) for j in range(2)]
wall('byw', 4, 4, 96, 96, '#e9e3d7', f_byw, 14); wall('brown', 4, 4, 112, 112, '#b79c86', punched('#b79c86', '#9a806b', ['#2f3438', '#3c4449'], (.18, .24, .82, .7), None, 2), 15)
wall('ena', 4, 4, 112, 112, '#b7afa5', punched('#b7afa5', '#9a9288', ['#4d7ba6', '#5b8ab4', '#426d95'], (.06, .2, .94, .74), None, 3), 16)
def f_yu(d, x, y, w, h, q, b, f): pane(d, x + 12, y + 8, x + w - 4, y + h * .8, ['#5f6b74', '#6f7c85', '#4b555d', '#88949b'], q, .3); d.rectangle((x, y, x + 14, y + h), fill=hx('#1f2124')); d.rectangle((x, y + h * .8, x + w, y + h), fill=hx('#292c30')); d.line((x + 12, y + h * .8, x + w, y + h * .8), fill=hx('#4b4f54'), width=2)
wall('yuwon', 4, 4, 72, 112, '#25272a', f_yu, 17); wall('hana', 4, 4, 96, 112, '#74483a', punched('#74483a', '#5d382c', ['#3a3f45', '#4b5259', '#5d666d'], (.14, .24, .86, .72), '#8a5a48', 2), 18)
GL = ['#3d4d59', '#4a5d6b', '#56707f', '#2f3c46']
for k, c, l, m, s in (('brick', '#9a5240', '#874535', (.18, .24, .82, .72), 20), ('beige', '#cfc1a8', '#b5a78f', (.14, .24, .86, .72), 21), ('white', '#e6e4de', '#cbc9c2', (.08, .24, .92, .72), 22), ('grey', '#a7a9a8', '#8b8d8d', (.06, .2, .94, .74), 23), ('hotel', '#c9c4ba', '#aaa59b', (.24, .16, .76, .8), 24)): wall(k, 4, 4, 96, 112, c, punched(c, l, GL, m, '#d9d5ca', 2), s, 4)
def panel(k, c, l, w, h, s):
    q = random.Random(s); im = Image.new('RGB', (256, 256), hx(c)); d = ImageDraw.Draw(im)
    for j in range(h):
        for i in range(-1, w): x = (i + (j % 2) / 2) * 256 / w; d.rectangle((x, j * 256 / h, x + 256 / w, (j + 1) * 256 / h), fill=mix(c, '#000000', q.uniform(0, .07)), outline=hx(l))
    T[k] = noise(im, 4, s)
panel('kcd', '#75777a', '#5d5f62', 2, 6, 30); panel('granl', '#cfcac0', '#aea99f', 2, 4, 31); panel('redg', '#7c4840', '#5f332d', 2, 4, 32)
def f_shop(d, x, y, w, h, q, b, f): d.rectangle((x, y, x + w, y + h), fill=hx('#2a2c2e')); [pane(d, x + 6 + i * (w - 12) / 2 + 2, y + 10, x + 6 + (i + 1) * (w - 12) / 2 - 2, y + h - 8, ['#5a5346', '#6b6150', '#4a4a48', '#55605f'], q, .2) for i in range(2)]; d.line((x, y + h * .24, x + w, y + h * .24), fill=hx('#1d1f20'), width=4); b % 2 == 0 and d.line((x + w * .47, y + h * .5, x + w * .47, y + h * .68), fill=hx('#d9dcdd'), width=4)
wall('shop', 4, 1, 128, 128, '#2a2c2e', f_shop, 33)
def f_lob(d, x, y, w, h, q, b, f): pane(d, x + 3, y, x + w - 3, y + h, ['#2b3a40', '#33454b', '#27343a'], q, .25); d.line((x, y + h * .5, x + w, y + h * .5), fill=hx('#7b888c'), width=3); d.line((x, y, x, y + h), fill=hx('#8d9a9e'), width=5)
wall('lobby', 4, 1, 96, 256, '#2b3a40', f_lob, 34)
# 바닥과 담
def stones(k, sz, cols, line, nx, ny, s, chk=None, amp=4):
    q = random.Random(s); im = Image.new('RGB', (sz, sz), hx(cols[0])); d = ImageDraw.Draw(im); a, b = sz / nx, sz / ny
    for j in range(ny):
        for i in range(-1, nx): x = (i + (j % 2) * .5) * a; d.rectangle((x, j * b, x + a, j * b + b), fill=hx(q.choice(cols)), outline=hx(line))
    if chk: [d.rectangle(r, fill=hx(chk)) for r in ((0, 0, sz, b * .9), (0, 0, a * .9, sz))]
    T[k] = noise(im, amp, s)
stones('paver', 512, ['#bdb8ae', '#c6c1b7', '#b4afa5', '#cbc7bd'], '#a29d93', 10, 10, 40, '#8d8a84'); stones('plaza', 512, ['#d3cec4', '#cac5bb', '#c2bdb3', '#dad6cd'], '#b0aba1', 8, 12, 41, '#aaa59b'); stones('gran', 256, ['#c9c6c0', '#c3c0b9', '#cfccc6'], '#aeaba5', 4, 4, 42); stones('conc', 256, ['#b5b3ad', '#b0aea8'], '#a3a19b', 2, 2, 43)
q = random.Random(44); im = Image.new('RGB', (512, 512), hx('#a89c86')); d = ImageDraw.Draw(im)      # 성곽처럼 다듬은 큰 돌담
for j in range(5):
    x = -q.randint(0, 80)
    while x < 512: w = q.randint(90, 190); c = q.choice(['#cdbfa5', '#d6cab2', '#c2b499', '#d9cdb4', '#c9bda6']); d.rounded_rectangle((x + 2, j * 102.4 + 2, x + w - 3, (j + 1) * 102.4 - 3), 7, fill=hx(c)); d.line((x + 6, j * 102.4 + 6, x + w - 8, j * 102.4 + 6), fill=hx('#e6dcc6'), width=3); x += w
T['seong'] = noise(im, 9, 44)
g = noise(Image.new('RGB', (256, 256), hx('#6f8f45')), 14, 45).filter(ImageFilter.GaussianBlur(.8)); T['grass'] = g; T['asph'] = noise(Image.new('RGB', (128, 128), hx('#56585a')), 6, 46); T['dirt'] = noise(Image.new('RGB', (256, 256), hx('#a98a62')), 13, 47).filter(ImageFilter.GaussianBlur(1)); T['water'] = noise(Image.new('RGB', (64, 64), hx('#3b4d57')), 3, 48); T['roof'] = noise(Image.new('RGB', (128, 128), hx('#a5a7a5')), 5, 49); T['roofg'] = noise(Image.new('RGB', (128, 128), hx('#6f9a80')), 5, 50)
im = Image.new('RGB', (256, 256), hx('#e3e6e8')); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 6, 256), fill=hx('#c9ced2')) for x in range(0, 256, 32)]; d.rectangle((0, 0, 256, 10), fill=hx('#9aa2a8')); d.rectangle((0, 226, 256, 256), fill=hx('#5f8f6a')); T['hoard'] = noise(im, 2, 51)
im = Image.new('RGB', (128, 128), hx('#7e8385')); d = ImageDraw.Draw(im); [d.rectangle((0, y, 128, y + 8), fill=hx('#5b6062')) for y in range(0, 128, 16)]; T['louver'] = im
def heli(bg, rim):
    im = Image.new('RGB', (512, 512), hx(bg)); d = ImageDraw.Draw(im); d.ellipse((40, 40, 472, 472), outline=hx(rim), width=18); [d.rectangle(r, fill=hx(rim)) for r in ((176, 150, 212, 362), (300, 150, 336, 362), (176, 238, 336, 274))]; return noise(im, 3, 52)
T['heli'] = heli('#6f9a80', '#eef0ea'); im = Image.new('RGB', (512, 768), hx('#3f7d5c')); d = ImageDraw.Draw(im); d.rectangle((60, 70, 452, 698), fill=hx('#b0533f'), outline=hx('#e9ebe5'), width=8); d.ellipse((150, 278, 362, 490), outline=hx('#e9ebe5'), width=10); [d.rectangle(r, fill=hx('#e9ebe5')) for r in ((214, 326, 232, 442), (280, 326, 298, 442), (214, 374, 298, 392))]; T['court'] = noise(im, 3, 53)
SIZE = dict(paver=(6.4, 6.4), plaza=(7.2, 7.2), gran=(4.8, 4.8), conc=(4, 4), seong=(6.6, 4.1), grass=(5, 5), asph=(4, 4), dirt=(7, 7), water=(4, 4), roof=(4, 4), roofg=(4, 4), hoard=(4.8, 3.2), louver=(2.4, 2.4), kcd=(5, 7.2), granl=(4, 4.4), redg=(4, 4.4))
def webp(): o = {}; [o.update({k: (lambda b: (v.save(b, 'WEBP', quality=86, method=4), b.getvalue())[1])(io.BytesIO())}) for k, v in T.items()]; return {k: (v, SIZE.get(k, (1, 1))) for k, v in o.items()}
if __name__ == '__main__':
    P = Image.new('RGB', (1560, 1900), (90, 90, 90)); x = y = h = 0
    for k, v in T.items():
        v = v.resize((250, round(250 * v.height / v.width))) if v.width > 250 else v
        if x + v.width > 1560: x = 0; y += h + 6; h = 0
        P.paste(v, (x, y)); ImageDraw.Draw(P).text((x + 4, y + 4), k, fill=(255, 0, 255)); x += v.width + 8; h = max(h, v.height)
    P.crop((0, 0, 1560, min(1900, y + h))).save('/home/claude/w/tex.png')
