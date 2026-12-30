# 센트라스 동쪽 상가 간판. 무늬·글꼴은 센트라스 서쪽 btex.py를 같이 쓴다. 상호·색은 거리뷰(2025~2026년)대로, 읽히지 않는 상호는 비워 둔다. 상표 도안은 넣지 않는다(centras_east_sign_editor.html에서 이미지로 바꾼다)
import os, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('cw_btex', os.path.join(H_, '../make_centras/btex.py')); cw = importlib.util.module_from_spec(_s); _s.loader.exec_module(cw)
t1, b, N, W, TT, let, bn, one, est, dot, LT = cw.t1, cw.b, cw.N, cw.W, cw.TT, cw.let, cw.bn, cw.one, cw.est, cw.dot, cw.LT; SHOPC = b.SHOPC; sname = b.sname; _g = TT.__globals__; _o = b.SIGNS
wall = lambda s: (120, 150, None, [N(s, '#77787a', .8, 'mo6', sh='#3b3c3e')], [])
b.SIGNS = {
 # ── E동(123동 아래, 북→남) ──
 'monge': (460, 100, None, [N('monge', '#f0eee6', .6, 'mjb')], []), 'ohio': let('OHIO hair salon', '#f0eee6', .86, 'mjb'), 'myungp': est('명품부동산', '2299-8949', '#232527', '#f0dc3a', '#f2f2ee'), 'myungpw': (480, 280, '#e8c832', [N('명품부동산', '#23407c', .8, 'g9', cy=.26), N('매매 · 전세 · 월세', '#c23a3a', .8, 'g8', cy=.56), N('2299-8949', '#23407c', .66, 'mo6', cy=.82)], []), 'annecy': (640, 90, '#1b1e24', [N('ANNECY CAFE', '#f4f4f0', .74, 'mo6', cx=.56)], [('e', '#f4f4f0', .1, .5, .3), ('e', '#1b1e24', .1, .46, .2)]),
 'baller': let('발레리나 아카데미', '#e88ab0', .9, 'yeon'), 'ballw': (420, 120, '#f0c0d4', [N('발레 · 무용', '#8a3a5a', .6, 'g8')], []), 'wE': wall('E'),
 # ── F동(124동 아래) ──
 'seven': (520, 100, '#1f2123', [N('7-ELEVEN', '#f4f4f0', .66, 'g9')], [('r', '#e07a2e', 0, 0, 1, .1), ('r', '#2f7a4a', 0, .9, 1, 1)]), 'wsent': (560, 110, '#232527', [N('왕십리센트라스', '#f0dc3a', .56, 'g9', cx=.33), N('부동산', '#f2f2ee', .28, 'g9', cx=.8)], []), 'geumtap': est('금탑부동산', '2296-8887', '#e8c82a', '#23262a', '#c23a3a'), 'geumw': (480, 280, '#c23a3a', [N('금탑', '#fbe45a', .5, 'g9', cy=.3), N('2296-8887', W, .7, 'mo6', cy=.7)], []), 'icest': (560, 110, '#2f7fc0', [N('아이스크림', W, .46, 'yeon', cx=.3), N('STORY', '#f6e04a', .34, 'g9', cx=.77)], []), 'buja': est('부자아빠부동산', '2292-3800', '#232527', '#f0dc3a', '#e8483a'), 'bujaw': (480, 280, '#d8303a', [N('부자아빠', '#fbe45a', .8, 'g9', cy=.28), N('2292-3800', W, .7, 'mo6', cy=.66)], []),
 'etoos': (640, 110, None, [N('ETOOS', '#f0eee6', .34, 'mo6', cx=.2, sh='#1e1c1b'), N('이투스수학학원', '#f0c23a', .52, 'g9', cx=.69, sh='#1e1c1b')], []), 'etoosw': (560, 110, '#eceeee', [N('초 · 중 · 고 수학', '#33363a', .7, 'g9')], []), 'darkj': one('DARKJERRY', '#17181a', '#e2e0da', .7, 'mjb', LT), 'control': one('CONTROLOGY', '#4a4d50', '#f0f0ec', .84, 'mo6', LT), 'controlw': (560, 110, '#24272a', [N('클래식 필라테스', '#e6e4dc', .6, 'g7')], []), 'perst': bn('#17181a', ('퍼스티안', '#f0c23a', .38, 'g9', .24, .5), ('세무회계', '#4a8ae0', .38, 'g9', .7, .5), wh=LT), 'perstw': (560, 130, '#2f5fae', [N('세무사 · 기장 · 종합소득세', W, .84, 'g8', cy=.32), N('464-5200', '#f6e04a', .4, 'mo6', cy=.74)], []), 'wF': wall('F'),
 # ── G동(125동 아래) ──
 'bangkok': (520, 110, '#23262a', [N('리틀방콕', '#f0c23a', .62, 'yeon')], []), 'gyeon': (560, 110, '#e8d8c0', [N('견생냥품', '#5a3a2a', .5, 'yeon', cx=.34), N('애견용품', '#8a5a3a', .28, 'g7', cx=.8)], []), 'bottl': one('BOTTLELIER', '#2b2b2d', '#e6d8b8', .72, 'mjb', LT), 'apple': est('애플부동산', '2297-4900', '#232527', '#e8483a', '#f2f2ee'), 'applew': (480, 280, '#e05a7a', [N('애플', W, .44, 'g9', cy=.28), N('2297-4900', '#fbe45a', .72, 'mo6', cy=.68)], []), 'gayoung': est('가영부동산', '6080-4988', '#232527', '#e8483a', '#f0dc3a'), 'gayw': (480, 280, '#e8c82a', [N('가영부동산', '#c23a3a', .8, 'g9', cy=.26), N('아파트 · 상가', '#23407c', .7, 'g8', cy=.56), N('6080-4988', '#c23a3a', .66, 'mo6', cy=.82)], []), 'kustom': one('KUSTOM COFFEE', '#1f5a40', '#e8e4d4', .8, 'mo6', LT), 'ttoa': (460, 110, '#8a1f24', [N('TTOA', '#f0e6d6', .5, 'mjb')], []),
 'soop': (640, 110, None, [N('숲속무지개 미술', '#f0eee6', .74, 'yeon', cx=.58, sh='#1e1c1b')], [('e', '#d8402f', .1, .5, .42), ('e', '#f0c23a', .1, .5, .3), ('e', '#4a9a5a', .1, .5, .18)]), 'soopw': (640, 110, '#c23a6e', [N('숲속무지개 미술 2295-2988', W, .86, 'g8')], []), 'dnew': one('D.NEW PILATES', '#2a2c2e', '#e8e6e0', .76, 'mo6', LT), 'dneww': (420, 120, '#f0f0ee', [N('기구 필라테스', '#55606a', .7, 'g7')], []), 'bareun': (520, 100, None, [N('바른약국', '#f0f2f0', .62, 'g9', cx=.42, sh='#1e1c1b')], [('r', '#4ab04a', .82, .4, .94, .6), ('r', '#4ab04a', .86, .18, .9, .82)]), 'bareunw': (560, 120, '#eef2f2', [N('바른 약국', '#27508c', .62, 'g9')], []), 'grim': (640, 110, None, [N('그림온', '#f0c23a', .32, 'yeon', cx=.2, sh='#1e1c1b'), N('유아 · 초등미술', '#f0eee6', .5, 'g8', cx=.68, sh='#1e1c1b')], []), 'grimw': (560, 120, '#f0f0ec', [N('그 림 온', '#33363a', .5, 'yeon', cy=.36), N('02.6080.3457', '#c23a3a', .4, 'mo6', cy=.78)], []), 'elped': (640, 110, None, [N('엘 소아청소년과의원', '#f0dc3a', .86, 'g9', sh='#1e1c1b')], []), 'elpedw': (640, 120, '#e8c832', [N('소아청소년과 진료 · 예방접종', '#3a3420', .86, 'g8')], []), 'wG': wall('G'),
 # ── H동(126동 아래) ──
 'jinyi': (560, 110, '#e07a2e', [N('진이찬방', W, .5, 'yeon', cx=.4), N('반찬', '#5a2a12', .2, 'g9', cx=.82)], []), 'hyunb': bn('#232527', ('센트라스', '#f2f2ee', .3, 'g8', .18, .5), ('현대부동산', '#f0dc3a', .52, 'g9', .66, .5)), 'hyunbw': (480, 280, '#2f5fae', [N('현대부동산', W, .8, 'g9', cy=.3), N('매매 · 전세 · 월세', '#fbe45a', .8, 'g8', cy=.68)], []), 'banc': one('반찬가게', '#4a6a3a', '#f0eee6', .5, 'yeon', LT), 'yell': (460, 100, '#e8c832', [], [('b', '#c8a81e', .01, .04, .99, .96, .01, .04)]), 'nailb': one('반짝반짝네일', '#d88aa8', W, .7, 'yeon', LT),
 'wooa': bn('#d8a82a', ('WOOA', '#3a2a12', .34, 'mo6', .24, .5), ('우아한 머리', '#3a2a12', .44, 'g8', .7, .5), wh=LT), 'yewon': one('예원 MUSIC ACADEMY', '#2a2c2e', '#f0eee6', .86, 'g8', LT), 'yewonw': (420, 120, '#3a4a8a', [N('피아노 · 바이올린', W, .8, 'g8')], []), 'kangb': one('강보민폴수학', '#e8e6e0', '#27408c', .7, 'g9', LT), 'kangbw': (420, 120, '#27408c', [N('초 · 중등 수학', W, .74, 'g8')], []), 'mama': one('마마몽떼 몬테소리', '#e6e0d2', '#7a4a3a', .84, 'yeon', LT), 'mamaw': (420, 120, '#f0ece2', [N('몬테소리 교육', '#7a4a3a', .7, 'g7')], []),
 'miit': (560, 110, None, [N('MIIT', '#8a4ab0', .34, 'mo6', cx=.2, sh='#e6e2ec'), N('여성전용 운동센터', '#f0eee6', .54, 'g8', cx=.7, sh='#1e1c1b')], []), 'arirang': (720, 110, None, [N('국가대표 태권도', '#f0eee6', .48, 'g9', cx=.26, sh='#1e1c1b'), N('해피아리랑', '#f0c23a', .28, 'yeon', cx=.68, sh='#1e1c1b'), N('2281-8807', '#f0eee6', .17, 'mo6', cx=.91, sh='#1e1c1b')], []), 'yutae': one('유아태권도아카데미', '#26282a', '#f0eee6', .86, 'g9', LT), 'ariw': (640, 120, '#eef0f2', [N('아 리 랑 태 권 도', '#27408c', .84, 'g9')], []), 'yuw': (640, 120, '#c8303a', [N('유아 · 초등 · 음악줄넘기', W, .84, 'g8')], []), 'wH': wall('H'),
 'tphone': (640, 90, '#26282b', [N('휴대폰', W, .24, 'g9', cx=.3), N('MOBILE SHOP', '#e8483a', .4, 'mo6', cx=.68)], []), 'wooab': (640, 130, '#d8302a', [N('우아한 머리 WOOA', '#fbe45a', .84, 'g9')], []), 'terr': (900, 70, None, [N('COMMUNITY TERRACE STREET', '#6d6e70', .96, 'g7')], []),
 # ── 새로 만든 건물 이름 ──
 'dosun': (900, 130, None, [N('도 선 고 등 학 교', '#2a4a8a', .96, 'g9', sh='#c9ccd0')], []), 'dosuns': (560, 90, '#3a3d40', [N('도선고등학교', '#e8e6e0', .66, 'g8')], []), 'kkot': (720, 200, None, [N('꽃재교회', '#4a4aa0', .7, 'g9', cx=.6, sh='#e8eaf0', bold=.02)], []), 'kkots': (420, 130, '#1f5a48', [N('꽃재교회', '#e8f0ea', .74, 'g8')], []), 'samv': (120, 520, None, [N(c, '#e6ddd0', .7, 'mjb', cy=y) for c, y in zip('삼성교회', (.13, .37, .62, .87))], []), 'samh': (560, 130, None, [N('삼성교회', '#8a8d90', .9, 'mjb', sh='#5b5e60')], []),
 # ── 바꾸지 않는 안내판 ──
 **{k: _o[k] for k in ('height', 'parkin', 'resid', 'mallp', 'inform', 'wood', 'centlas')}, 'comst': _o['comst'], 'n01': (120, 120, '#c8303a', [N('01', W, .6, 'mo6')], []), 'n02': (120, 120, '#c8303a', [N('02', W, .6, 'mo6')], []), 'centg': (760, 120, None, [N('CENTLAS', '#eef0f0', .96, 'mo6', sh='#2b2d2f')], []),
}
for _k, _v in b.SIGNS.items():                            # 글자가 판을 넘으면 줄인다
    for _s1, _p in _v[3]:
        if _p['h'] or _p['v']: continue
        A_, B_ = _g['glyphs'](_s1, _p); h_ = _p['w'] * _v[0] * A_.height / A_.width; m_ = 2 * min(_p['cy'], 1 - _p['cy']) * _v[1] * .92
        if h_ > m_: _p['w'] *= m_ / h_
FIX = {'height', 'parkin', 'resid', 'mallp', 'inform', 'wood', 'centlas', 'comst', 'n01', 'n02', 'centg', 'wE', 'wF', 'wG', 'wH', 'terr', 'yell'}; b.FIXED = FIX; b.SIGN2 = {}
def textures():                                          # 서쪽 무늬 + 학교 벽돌·창, 교회 타공판·청록 유리, 삼성교회 유리벽
    import io, random; from PIL import Image, ImageDraw
    o, cell = cw.textures(); hx, noise, blocks = t1.hx, t1.noise, t1.blocks; T = {}; f = lambda c, w=256, h=256: Image.new('RGB', (w, h), hx(c)); R = random.Random(5)
    T['schb'] = noise(blocks(512, 512, 34, 10, '#a5806a', ['#c39a7c', '#b88f72', '#cba487', '#bd957a'], 1, 1, 0), 5, 91), [2.4, 2.4]
    q = f('#b9bab8', 512, 256); d = ImageDraw.Draw(q); d.rectangle((0, 0, 512, 40), fill=hx('#bdbebc')); d.rectangle((0, 40, 512, 200), fill=hx('#c09678')); [d.line((0, y, 512, y), fill=hx('#ab836a')) for y in range(46, 200, 6)]; d.rectangle((0, 200, 512, 256), fill=hx('#b4b5b4'))      # 학교: 회색 돌띠 + 벽돌 + 파란 창틀
    for x in (30, 280): d.rectangle((x, 62, x + 200, 178), fill=hx('#7f93a8')); [(d.rectangle((x + 5 + i * 49, 68, x + 48 + i * 49, 172), fill=hx(R.choice(['#4a5c6e', '#5a6e80', '#46566a', '#6b8092']))), d.line((x + 5 + i * 49, 100, x + 48 + i * 49, 100), fill=hx('#8fa3b8'), width=4)) for i in range(4)]
    T['schw'] = noise(q, 4, 92), [8, 3.9]
    q = f('#eceeef'); d = ImageDraw.Draw(q); [d.rectangle((x * 32 + 7, y * 32 + 7, x * 32 + 24, y * 32 + 24), fill=hx('#b7bcbf')) for x in range(8) for y in range(8)]; T['perf'] = noise(q, 3, 93), [3.2, 3.2]
    def curt(bg, cs, fr, n=6, h=256, bar=(), w=512):
        q = f(bg, w, h); d = ImageDraw.Draw(q); k = w // n
        for i in range(n): c = hx(R.choice(cs)); d.rectangle((i * k + 3, 4, (i + 1) * k - 3, h - 5), fill=c); d.polygon([(i * k + 3, 4), (i * k + k // 2, 4), (i * k + 3, h * .7)], fill=tuple(min(255, v + 16) for v in c)); d.rectangle((i * k - 2, 0, i * k + 2, h), fill=hx(fr))
        [d.rectangle((0, a, w, b_), fill=hx(c)) for a, b_, c in bar]; return noise(q, 3, 94)
    T['gcur'] = curt('#2f5f58', ['#3d7a70', '#478a7e', '#356a62', '#529488'], '#d4d9d8', 6, 256, ((0, 26, '#dcdfde'),)), [9, 3.8]; T['scur'] = curt('#2b3f48', ['#3e5b66', '#486874', '#35505a', '#557884'], '#26343a', 6, 256, ((60, 66, '#26343a'), (0, 8, '#26343a'))), [8, 3.8]
    T['slitw'] = curt('#e4e6e6', ['#5f8f88', '#6a9a92'], '#cfd3d3', 3, 128, ((0, 44, '#e6e8e8'), (92, 128, '#dfe2e2'))), [9, 3.6]
    q = f('#4a3a32', 128, 64); d = ImageDraw.Draw(q); [d.rectangle((0, y, 128, y + 4), fill=hx('#6a5346')) for y in range(0, 64, 8)]; T['brlv'] = noise(q, 3, 95), [1.6, .8]
    q = f('#2e3235', 256, 128); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 27), fill=hx('#3b4043')) for y in range(0, 128, 32)]; T['dslat'] = noise(q, 4, 96), [4, 1.4]
    for k, (im, sc) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=4); o[k] = (u.getvalue(), sc)
    return o, cell
if __name__ == '__main__':
    import sys; from PIL import Image; S_ = Image.new('RGB', (2300, 3000), (150, 144, 138)); x = y = 8; rh = 0
    for k, v in b.SIGNS.items():
        im = b.drawn(v, .5)
        if x + im.width > 2290: x = 8; y += rh + 8; rh = 0
        S_.paste(im, (x, y), im); x += im.width + 10; rh = max(rh, im.height)
    S_.crop((0, 0, 2300, y + rh + 8)).save(sys.argv[1], quality=88)
