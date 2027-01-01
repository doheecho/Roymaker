# 무늬와 간판. 벽은 2025~2026년 로드뷰를 보고 그린 것(make_real/fac.py의 그리기 도구), 간판은 비슷한 공개 글꼴로 쓴 것 — oksu_sign_editor.html에서 이미지로 바꾼다
import os, io, sys, random, importlib.util, numpy as np
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__))
def _load(n, p): s = importlib.util.spec_from_file_location(n, os.path.join(H_, p)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b = _load('bs_btex', '../make_byeoksan/btex.py'); FAC = _load('fac', '../make_real/fac.py'); G, noise, blocks, hx, TT = b.G, b.noise, b.blocks, b.hx, b.TT; Pn, mul, mix = FAC.Pn, FAC.mul, FAC.mix; K = FAC.K
import signs as _sg
_ft0 = _sg.ft
def _ft(k, s, z): return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', z, index=1) if k == 'hj' else _ft0(k, s, z)      # 한자(現代)
_sg.ft = _ft
GR = ('#eef0ee', '#3c4043')
b.SIGNS = {  # 이름: (폭, 높이, 바탕, 글자들, 도형들)
 # 옥수현대
 'hgate': (1000, 120, None, [G('옥수', '#e6dcc0', .17, .72, 'g8', cx=.13, sh='#3a3d42'), G('現代', '#f3ead0', .26, .92, 'hj', cx=.44, sh='#3a3d42'), G('아파트', '#e6dcc0', .3, .72, 'g8', cx=.8, sh='#3a3d42')], []),
 'hwall': (900, 130, None, [G('현대아파트', '#b59a5a', .44, .62, 'g8', cx=.27, sh='#6d5c34'), G('미타유치원', '#b59a5a', .36, .5, 'g8', cx=.78, sh='#6d5c34')], []),
 'hshop1': (620, 130, '#e9e9e4', [G('현대표구화랑', '#2f3336', .84, .6, 'g8')], []), 'hshop2': (620, 130, '#d9432f', [G('홈 인테리어샵', '#ffffff', .86, .62)], []), 'hshop3': (760, 130, '#f2f1ec', [G('박유진', '#55504a', .3, .5, 'mjb', cx=.25), G('헤 어 샵', '#55504a', .42, .62, 'g7', cx=.68)], []), 'hshop4': (760, 130, '#2c6a3c', [G('현대', '#f4e04a', .24, .66, cx=.17), G('공인중개사사무소', '#f4f6f2', .6, .56, cx=.64)], []),
 'hshop5': (420, 130, '#f4f5f6', [G('약', '#c8302c', .3, .84, cx=.5)], []), 'hshop6': (620, 130, '#2b3f8c', [G('현대 세탁', '#f4f5f6', .74, .6)], []), 'hshop7': (620, 130, '#f0c62c', [G('현대슈퍼', '#1f3f8a', .74, .66)], []),
 # 어울림
 'ugate': (900, 130, None, [G('어울림 이 편안한 마을', '#4a3c34', .01, .01)], []), 'ustone': (420, 300, None, [G('어울림', '#e9e6e0', .62, .26, 'g7', cy=.78)], [('l', '#e9e6e0', .035, [(.38, .5), (.44, .3), (.5, .46), (.56, .26), (.62, .48)]), ('l', '#e9e6e0', .03, [(.5, .46), (.5, .62)])]), 'uio': (900, 110, '#2c2d30', [G('OUT', '#e8e6e0', .13, .56, 'mo6', cx=.2), G('P', '#e8b23a', .05, .66, 'mo6', cx=.5), G('IN', '#e8e6e0', .08, .56, 'mo6', cx=.8)], []),
 'c1': (620, 110, None, [G('싱글리핏', '#f3f4f2', .78, .8, 'g8', cx=.58, sh='#3b3f42')], [('e', '#f3f4f2', .1, .5, .36)]), 'c2': (760, 110, None, [G('옥수역치과', '#1f8fa8', .76, .8, 'g9', cx=.58, sh='#e9ecec')], [('r', '#2aa6bc', .03, .12, .145, .88), ('r', '#ffffff', .075, .22, .1, .78), ('r', '#ffffff', .045, .4, .13, .6)]), 'c3': (420, 110, None, [G('약 국', '#3f9a4c', .8, .84, 'g9', sh='#e9ecec')], []), 'c4': (900, 120, '#4c4a47', [G('우리공인중개사', '#eae3cf', .8, .66, 'g8')], []), 'c5': (420, 260, '#22407c', [G('소마성장', '#ffffff', .8, .3, cy=.34), G('성장·두뇌·체형', '#f2c62c', .7, .16, 'g8', cy=.72)], []), 'c6': (760, 110, '#3a3632', [G('家', '#e9dfc8', .09, .76, 'hj', cx=.16), G('집밥한상', '#e9dfc8', .44, .6, 'g8', cx=.56)], []),
 'c7': (700, 100, None, [G('아트스쿨', '#f2f2ee', .6, .8, 'g8', cx=.34, sh='#3b3f42'), G('KIDS', '#f0b52c', .28, .76, 'mo6', cx=.82, sh='#3b3f42')], []), 'c8': (700, 100, None, [G('현대교통', '#f2f2ee', .8, .8, 'g8', cx=.55, sh='#3b3f42')], [('p', '#4c8fd0', [(.03, .2), (.13, .2), (.08, .85)])]),
 'vet': (900, 130, '#1f4a38', [G('옥수수 동물병원', '#f4f6f0', .8, .66, 'g8', cx=.55)], [('r', '#5fb66a', .035, .38, .11, .62), ('r', '#5fb66a', .06, .2, .085, .8)]), 'mart': (900, 190, None, [G('웰빙', '#3fae7a', .42, .84, 'g9', cx=.26, ol='#f3f5ef', ow=.05), G('마트', '#d3382c', .42, .84, 'g9', cx=.74, ol='#f3f5ef', ow=.05)], []),
 'martb': (1000, 560, '#f6e81e', [G('저렴한 가격!', '#2b2a22', .3, .1, 'g9', cx=.34, cy=.13), G('신선한 채소 · 과일 · 정육', '#2b2a22', .36, .07, 'g8', cx=.76, cy=.14), G('정육', '#ffffff', .1, .07, cx=.24, cy=.34), G('생선', '#ffffff', .1, .07, cx=.42, cy=.34), G('청과', '#ffffff', .1, .07, cx=.6, cy=.34), G('채소', '#ffffff', .1, .07, cx=.78, cy=.34), G('세일', '#ffffff', .07, .09, cx=.075, cy=.3)], [('r', '#c83a3a', .17, .28, .31, .4), ('r', '#2f5fae', .35, .28, .49, .4), ('r', '#3f9a5a', .53, .28, .67, .4), ('r', '#4a8f3a', .71, .28, .85, .4), ('r', '#3a9a4a', .02, .2, .13, .4)] + [('e', c, x + dx, y, .055) for x, cs in ((.18, ('#b8302c', '#d85a50', '#8f2420')), (.36, ('#6f8fae', '#9fb4c6', '#4f6f8e')), (.54, ('#e0902c', '#f0c02c', '#d8502c')), (.72, ('#5f9a3a', '#8fbf4a', '#3f7a2c'))) for c, dx, y in ((cs[0], .03, .56), (cs[1], .08, .6), (cs[2], .05, .72), (cs[1], .1, .76), (cs[0], .02, .84), (cs[2], .1, .48))]),
 'hanso': (190, 760, '#f1ece0', [TT('한소정', 'yeon', '#2b2723', .5, .3, .62, .46, v=1), G('돈카츠', '#4a4039', .66, .035, 'g7', cy=.66), G('치즈카츠', '#4a4039', .72, .035, 'g7', cy=.73), G('마제소바', '#4a4039', .72, .035, 'g7', cy=.8), G('냉소바', '#4a4039', .6, .035, 'g7', cy=.87)], []),
 'cen': (900, 130, None, [G('CENTREAL', '#3f9a4c', .56, .8, 'mo6', cx=.3), G('GOLF', '#eef0ee', .32, .8, 'mo6', cx=.8, sh='#3b3f42')], []), 'cen2': (1000, 190, None, [G('센트리얼 골프 / 휘트니스', '#57a85e', .7, .34, 'g9', cx=.37, cy=.26, sh='#33373a'), G('키즈 골프 · 전타석 스크린 · PT · GX · 필라테스', '#eef0ee', .96, .3, 'g8', cy=.74, sh='#33373a')], []),
 'nasol': (1000, 130, None, [G('서울', '#f1f1ec', .18, .8, cx=.12, sh='#33373a'), G('나솔', '#f0bd2c', .18, .8, cx=.33, sh='#33373a'), G('마취통증의학과', '#f1f1ec', .54, .8, cx=.71, sh='#33373a')], []), 'dosu': (620, 150, '#22479c', [G('도수·물리치료', '#ffffff', .84, .56)], []), 'chuck': (620, 150, '#1f3f86', [G('척추 · 관절 · 통증', '#ffffff', .86, .5, 'g8')], []), 'hanchon': (1000, 130, '#d99aa6', [G('한 촌 설 렁 탕', '#8d2f3c', .62, .62, 'mjb', cx=.56)], [('e', '#8d2f3c', .18, .5, .34), ('e', '#f2dfe0', .18, .5, .27), ('e', '#8d2f3c', .18, .5, .12)]), 'cafe': (760, 110, '#2f2a27', [G('동네 커피', '#e9dcc6', .5, .6, 'jua')], []),
 # 풍림
 'ppole': (300, 700, '#e9eef1', [G('풍림', '#1f5f9a', .66, .2, 'g9', cy=.34), G('아이원', '#3a4046', .5, .09, 'g8', cy=.52), G('옥수강변 단지 입구', '#3a4046', .7, .05, 'g7', cy=.66)], [('l', '#3a7ab0', .012, [(.2, .16), (.5, .08), (.8, .16)]), ('r', '#1f5f9a', 0, .92, 1, 1)]),
 # 동인샤인빌 · 이테크빌 · 주택가 · 절
 'dongin': (420, 300, None, [G('동인샤인빌', '#3a3430', .84, .28, 'mjb')], []), 'sgc': (560, 300, None, [G('SGC', '#d5202c', .8, .5, 'mo6', cy=.34, bold=.04, sl=.16), G('E&C', '#55595d', .42, .24, 'mo6', cy=.8, bold=.02)], []), 'mita': (620, 190, '#1d1b19', [G('彌陀寺', '#e9d9a8', .74, .66, 'hj')], [('b', '#a33a2c', .02, .06, .98, .94, .06, .05)]), 'kinder': (900, 120, None, [G('미 타 유 치 원', '#3a5a8a', .86, .8, 'jua', sh='#f2efe6')], []), 'namgang': (760, 130, None, [G('남 강 교 회', '#3b3f45', .84, .76, 'mjb', sh='#f1ece0')], []),
 'salt': (420, 90, None, [G('SALT 건축사사무소', '#e9ecec', .9, .7, 'g7', sh='#2e3235')], []), 'onlab': (420, 110, None, [G('온랩', '#f1f2f0', .5, .8, 'g8')], []), 'banbaek': (420, 120, '#24211f', [G('반백수', '#f0e6d0', .6, .6, 'yeon')], []), 'bubu': (620, 120, '#f2ece0', [G('부부요리단', '#8a3a2c', .76, .6, 'yeon')], []), 'hanart': (420, 90, None, [G('한양아트빌', '#4a4642', .86, .76, 'mjb')], []), 'hanv': (420, 90, None, [G('한양빌라', '#e9dfcf', .8, .76, 'mjb', sh='#3a2a24')], [])}
b.SIGNS['ugate'] = (900, 110, None, [G('어울림 더 리버', '#4a3c34', .6, .7, 'g7')], [])
# 동 벽 로고·번호
def _hyun(n): return (252, 600, None, [G('現代', '#7c8084', .46, .1, 'hj', cy=.08), G(str(n), '#8a9a34', .44, .09, 'g7', cy=.2)], [('r', '#9aa53c', .2, .33, .8, .56), ('r', '#b3b1ac', .2, .58, .8, .78)])
def _ual(n): return (300, 443, None, [G(str(n), '#7b8084', .62, .19, 'g7', cy=.88)], [('r', '#c8303a' if n in (102, 106) else '#9aa0a4', .24 + .02 * (i % 2), .02 + i * .095, .96, .075 + i * .095) for i in range(8)])
def _pung(n): return (240, 628, '#5a5b5d', [G('아이원', '#eef0ef', .56, .055, 'g8', cy=.25), G(str(n), '#eef0ef', .56, .075, 'g7', cy=.36)], [('l', '#eef0ef', .012, [(.24, .17), (.4, .07), (.52, .15), (.68, .06), (.78, .16)]), ('l', '#eef0ef', .009, [(.3, .19), (.72, .19)])])
for n in range(101, 109): b.SIGNS[f'H{n}'] = _hyun(n)
for n in (101, 102, 103, 105, 106, 107): b.SIGNS[f'U{n}'] = _ual(n)
for n in range(101, 106): b.SIGNS[f'P{n}'] = _pung(n)
SHOPN = {'옥수현대': ['hgate', 'hwall'] + [f'H{n}' for n in range(101, 109)], '현대 상가': [f'hshop{i}' for i in range(1, 8)], '어울림': ['ugate', 'ustone', 'uio'] + [f'U{n}' for n in (101, 102, 103, 105, 106, 107)], '어울림 상가': ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'vet', 'mart', 'martb', 'hanso', 'cen', 'cen2', 'cafe', 'nasol', 'dosu', 'chuck', 'hanchon'], '풍림아이원': ['ppole'] + [f'P{n}' for n in range(101, 106)], '주택가·절': ['dongin', 'sgc', 'mita', 'kinder', 'namgang', 'salt', 'onlab', 'banbaek', 'bubu', 'hanart', 'hanv']}
NAMES = {'hwall': '정문 옆 담 글씨', 'ustone': '어울림 돌벽 문양', 'uio': '주차장 입구', 'ppole': '풍림 안내판', 'sgc': 'SGC E&C', 'mita': '미타사 현판', 'martb': '웰빙마트 노란 판', 'c6': '집밥한상', 'hanso': '한소정 세로 간판', 'cen': 'CENTREAL GOLF', 'cen2': '센트리얼 안내 글씨', **{f'H{n}': f'현대 {n}동 벽' for n in range(101, 109)}, **{f'U{n}': f'어울림 {n}동 벽' for n in range(101, 108)}, **{f'P{n}': f'풍림 {n}동 벽' for n in range(101, 106)}}
b.SIGN2 = {}; b.FIXED = {'none'}; SHOPC = b.SHOPC; sname = lambda k: NAMES.get(k) or b.sname(k)
def enc(T, q=88): return {k: ((lambda u: (v[0].save(u, 'WEBP', quality=q, method=4, exact=True), u.getvalue())[1])(io.BytesIO()), v[1]) for k, v in T.items()}
def sheet(fn, CW, FH, c, seed, rows=4, cols=2, base=None, st=(3, 2, 2.2)):      # 칸(폭 CW) × 층마다 조금씩 다른 그림
    M = None
    for j in range(rows):
        for i in range(cols):
            p = Pn(CW, FH, c, seed * 101 + j * 13 + i)
            if base is not None: W_, H2 = p.im.size; t = base; x0, y0 = int(i * CW * K) % t.width, int(j * FH * K) % t.height; tt = Image.new('RGB', (W_ // 2, H2 // 2)); [tt.paste(t, (a * t.width - x0, e * t.height - y0)) for a in (0, 1, 2) for e in (0, 1, 2)]; p.im.paste(tt.resize((W_, H2)), (0, 0)); p.d = ImageDraw.Draw(p.im)
            fn(p, i, j); im = p.done(*(st if base is None else (0, 0, 0))); M = M or Image.new('RGB', (im.width * cols, im.height * rows)); M.paste(im, (i * im.width, j * im.height))
    return M, [CW * cols, FH * rows]
TG = '#5f9a94'
def hyundai():                                           # 1990년 현대: 흰 벽(2020년대 도색), 난간 달린 발코니 새시, 북쪽 복도
    C, FH = '#e9e8e2', 2.7; T = {}
    def liv(p, i, j): p.R(0, 0, p.w, .12, mul(C, .72)); p.win(.05, .16, p.w - .05, 2.5, 4, '#d9dcd8', TG, .05, None, False); p.rail(.03, p.w - .03, 1.35, 2.5, '#6f7573', .13, .02); p.R(0, 2.5, p.w, 2.7, mul(C, .94)); (p.q.random() < .4) and (p.R(.3, 1.72, 1.15, 2.34, '#d8d9d4'), p.d.ellipse((.42 * p.k, 1.78 * p.k, .92 * p.k, 2.28 * p.k), fill=hx('#a9aca8')))
    def bed(p, i, j): p.win(.5, .75, p.w - .5, 1.95, 2, '#eceeea', TG); p.R(0, 2.67, p.w, 2.7, mul(C, .78))
    def cor(p, i, j):
        p.R(0, 0, p.w, 1.55, '#3b3d3c'); p.R(0, 0, p.w, .35, '#2b2d2c'); q = p.q; x = .25
        while x < p.w - 1: w = q.choice([.8, 1.0, 1.3]); p.R(x, .45, x + w, 1.55, q.choice(['#6f7d78', '#55615f', '#7b6a58', '#62706c'])); x += w + q.uniform(.3, .7)
        p.R(0, 1.55, p.w, 2.7, C); p.R(0, 1.52, p.w, 1.6, mul(C, 1.05)); p.R(0, 1.6, p.w, 1.66, mul(C, .7)); p.R(0, 2.66, p.w, 2.7, mul(C, .7))
    def back(p, i, j): p.win(.35, .8, 1.25, 1.9, 2, '#eceeea', TG); p.win(1.95, .6, p.w - .3, 2.05, 2, '#eceeea', TG); p.R(0, 2.67, p.w, 2.7, mul(C, .78))
    def stair(p, i, j): p.R(.5, 0, p.w - .5, 2.7, mul(C, .9)); p.win(.75, .5, p.w - .75, 1.75, 2, '#c9cdca', '#62807e'); p.R(0, 2.67, p.w, 2.7, mul(C, .78))
    for n, f in (('hliv', liv), ('hbed', bed), ('hcor', cor), ('hback', back), ('hstair', stair)): T[n] = sheet(f, 3.9 if n != 'hstair' else 3.0, FH, C, hash(n) % 97 if 0 else len(n) * 7 + ord(n[1]))
    p = Pn(6, FH * 4, C, 5); [p.R(0, j * FH, 6, j * FH + .03, mul(C, .82)) for j in range(4)]; p.vj([2.98], mul(C, .88)); T['hside'] = p.done(3, 2, 3.4), [6, FH * 4]
    p = Pn(6, 5.4, '#b9b8b2', 6); p.grooves(.6); T['hbase'] = p.done(4, 2, 3), [6, 5.4]; return enc(T)
def eoullim():                                           # 2011년 어울림: 옅은 회색 줄판 벽, 아래 다섯 층은 짙은 회색 돌판
    C, D, FH = '#d3d6d7', '#85888a', 2.9; T = {}; st = FAC.stone(7.8, 11.6, 1.3, .58, ['#77797b', '#727476', '#7c7e80', '#6d6f71'], '#55575a', 21, False, .01, 6)
    def grv(p): p.grooves(.48, 0, None, 0, None, .016, .84, 1.03)
    def liv(p, i, j): p.R(0, 0, p.w, FH, '#e6e8e8') if p.c == hx(C) else None; p.win(.35, .28, p.w - .35, FH - .4, 4, '#f0f2f1', '#6f9a9c', .045, FH - 1.35, True, None, [.9, 1.1, 1.1, .9]); p.R(0, FH - .06, p.w, FH, mul(p.c, .78))
    def bed(p, i, j): grv(p) if p.c == hx(C) else None; p.win(.7, .55, p.w - .9, FH - .75, 2, '#f0f2f1', '#6f9a9c'); p.louv(p.w - .7, .6, p.w - .2, FH - .8, '#a9adae')
    def back(p, i, j): grv(p) if p.c == hx(C) else None; p.win(.5, .8, 1.4, 1.95, 2, '#f0f2f1', '#6f9a9c'); p.win(2.15, .8, 3.3, 1.95, 2, '#f0f2f1', '#6f9a9c')
    for n, f in (('uliv', liv), ('ubed', bed), ('uback', back)): T[n] = sheet(f, 3.9, FH, C, 11 + ord(n[1])); T[n + 'b'] = sheet(f, 3.9, FH, '#77797b', 31 + ord(n[1]), 4, 2, st)
    p = Pn(8, FH * 4, '#d9dcdd', 40); p.grooves(.58, 0, None, 0, None, .03, .76, 1.03); T['uside'] = p.done(2, 1.5, 2), [8, FH * 4]
    q = random.Random(4); im = FAC.stone(8, 11.6, 1.6, .58, ['#5f6163', '#5a5c5e', '#646668'], '#44464a', 41, False, .01, 6); d = ImageDraw.Draw(im); k = im.width / 8      # 아래쪽 옆벽: 짙은 돌 + 밝은 줄
    for y in (1.0, 2.5, 4.2, 6.0, 7.9, 9.8): d.rectangle((0, y * k, 8 * k, (y + .2) * k), fill=hx('#b9b4ac')); [d.rectangle((a * k, y * k, (a + .05) * k, (y + .2) * k), fill=hx('#94908a')) for a in (q.uniform(0, 8) for _ in range(8))]
    T['usideb'] = im, [8, 11.6]; p = Pn(6, 3, '#4a4d50', 42); [p.R(x, 0, x + .08, 3, '#34373a') for x in np.arange(0, 6, .5)]; T['ucrown'] = p.done(1, 1, 1), [6, 3]; return enc(T)
def pungnim():                                           # 2004년 풍림아이원: 흰 벽, 아래 네 층 짙은 회갈색(2020년대 도색), 흰 난간
    C, B_, FH = '#e3e4e1', '#6c6560', 2.85; T = {}
    def liv(p, i, j): p.R(0, 0, p.w, .1, mul(p.c, .7)); p.win(.1, .2, p.w - .1, FH - .25, 4, '#eef1ee', '#5fa39e', .045, None, False); p.rail(.06, p.w - .06, FH - 1.35, FH - .22, '#e6e9e7', .12, .022); p.R(0, FH - .2, p.w, FH, mul(p.c, .92))
    def bed(p, i, j): p.win(.55, .5, p.w - .9, FH - .7, 2, '#eef1ee', '#5fa39e'); p.R(p.w - .65, .6, p.w - .15, FH - .5, mul(p.c, .78)); p.louv(p.w - .6, 1.1, p.w - .2, 1.7, '#8f9290')
    def back(p, i, j): p.win(.4, .75, 1.3, 1.85, 2, '#eef1ee', '#5fa39e'); p.win(1.75, 1.35, 2.45, 1.65, 1, '#eef1ee', '#5fa39e', .03); p.win(2.75, .75, 3.6, 1.85, 2, '#eef1ee', '#5fa39e')
    def stair(p, i, j): p.R(.2, 0, p.w - .2, FH, '#3f4b55'); [p.glass(.28 + a * .5, .06 + e * .56, .72 + a * .5, .56 + e * .56, '#6f93ac', 'plain') for a in range(int((p.w - .5) / .5)) for e in range(5)]
    for n, f in (('pliv', liv), ('pbed', bed), ('pback', back), ('pstair', stair)): w = 3.9 if n != 'pstair' else 2.9; T[n] = sheet(f, w, FH, C, 51 + ord(n[1])); T[n + 'b'] = sheet(f, w, FH, B_, 71 + ord(n[1]))
    for n, c in (('pside', '#e3e1dc'), ('psideb', B_)): p = Pn(6, FH * 4, c, 90); [p.R(0, j * FH, 6, j * FH + .03, mul(c, .84)) for j in range(4)]; T[n] = p.done(3, 2, 3), [6, FH * 4]
    return enc(T)
def etc_tex():                                           # 동인샤인빌(흰 벽·둥근 발코니)과 이테크빌(청회색 골판·유리)
    T = {}; C = '#e6e9ec'; FH = 2.8
    def liv(p, i, j): p.R(0, 0, p.w, .1, '#c9cdd0'); p.win(.02, .16, p.w - .02, 1.75, 4, '#e6ebe8', '#58a394', .045, None, False); p.R(0, 1.75, p.w, FH, '#dfe4e6'); p.rail(0, p.w, 1.2, 2.3, '#cfd6d8', .12, .022)
    def back(p, i, j): p.win(.5, .8, 1.5, 1.9, 2, '#f0f2f1', '#5f9a94'); p.win(2.2, .8, 3.4, 1.9, 2, '#f0f2f1', '#5f9a94')
    def stair(p, i, j): p.R(.15, 0, p.w - .15, FH, '#4a5f66'); [p.glass(.22 + a * .44, .05 + e * .55, .6 + a * .44, .55 + e * .55, '#6fa0a0', 'plain') for a in range(5) for e in range(5)]
    T['sliv'] = sheet(liv, 4.2, FH, C, 101); T['sback'] = sheet(back, 3.9, FH, C, 102); T['sstair'] = sheet(stair, 2.6, FH, C, 103); p = Pn(6, FH * 4, C, 104); p.vj([2.9], mul(C, .86)); [p.R(0, j * FH, 6, j * FH + .025, mul(C, .88)) for j in range(4)]; T['sside'] = p.done(3, 1.5, 3), [6, FH * 4]
    p = Pn(6, 8.4, '#7f97ac', 105); [p.R(x, 0, x + .1, 8.4, mul(p.c, .84)) for x in np.arange(0, 6, .25)]; T['ecor'] = p.done(3, 1.5, 3), [6, 8.4]
    def el(p, i, j): p.R(0, 0, p.w, .2, '#aab6c2'); p.win(.15, .25, p.w - .15, 1.7, 3, '#e9ecec', '#5f9a90', .05, None, False); p.R(0, 1.7, p.w, 2.6, '#d8cfc4'); p.rail(.1, p.w - .1, 1.3, 2.3, '#e0e3e3', .14, .025); p.R(0, 2.6, p.w, FH, '#aab6c2')
    T['eliv'] = sheet(el, 3.8, FH, '#d5d9dc', 106); p = Pn(8, 11.2, '#dfe3e6', 107); p.grooves(1.4, 0, None, 0, None, .04, .8); T['ewhite'] = p.done(3, 1.5, 3), [8, 11.2]; p = Pn(3, 5.6, '#3f5f5c', 108); [p.glass(a * .75 + .03, e * .7 + .03, a * .75 + .72, e * .7 + .67, '#4f9a8c', 'plain') for a in range(4) for e in range(8)]; T['eglass'] = p.done(1, 1, 1), [3, 5.6]; return enc(T)
def house_tex():
    T = {}; H9 = FAC.hill(); pick = {'nbwin': 'hwin', 'nbbei': 'hbei', 'nbgry': 'hgry', 'nbbrk': 'hbrk'}; [T.__setitem__(v, H9[k]) for k, v in pick.items()]
    for i in range(5): T[f'shop{i}'] = H9[f'sf{i}'][0], [5.6, 3.8]
    T['wup'] = H9['w_up']; RB = ['#8f4f3a', '#9a5a42', '#84452f', '#a2634a', '#7a3e2b']; rb = FAC.brick(3.2, 3.0, RB, '#a89a8c', 501, .2, .075)
    def rw(p, i, j): p.win(.75, .8, 2.45, 2.15, 2, '#4a4038', '#5a6f72', .07)
    T['hred'] = sheet(rw, 3.2, 3.0, '#8f4f3a', 120, 3, 2, rb); T['redw'] = FAC.brick(3.2, 3.0, RB, '#a89a8c', 502, .2, .075), [3.2, 3.0]
    ds = FAC.stone(3.2, 3.0, .8, .4, ['#b9b6b0', '#b2afa9', '#c0bdb7'], '#8d8a84', 503, True, .008, 7)
    T['hstn'] = sheet(lambda p, i, j: p.win(.7, .8, 2.5, 2.2, 2, '#3a3d40', '#55757c', .06), 3.2, 3.0, '#b9b6b0', 121, 3, 2, ds); wb = FAC.brick(3.2, 3.0, ['#d9d9d3', '#d2d2cc', '#dfdfd9', '#cdcdc6'], '#b9b8b0', 504, .2, .075)
    T['hwht'] = sheet(lambda p, i, j: p.win(.8, .85, 2.4, 2.1, 2, '#8a8d8e', '#4f6f74', .06), 3.2, 3.0, '#d9d9d3', 122, 3, 2, wb); T['hcrm'] = sheet(lambda p, i, j: (p.win(.5, .9, 2.7, 2.2, 3, '#3f4648', '#3f8288', .06), p.R(0, 2.9, p.w, 3.0, mul(p.c, .84))), 3.2, 3.0, '#e9dfcc', 123, 3, 2)
    p = Pn(6.4, 6, '#1c2024', 124); [p.glass(i * .8 + .03, j * 1 + .03, i * .8 + .77, j + .97, '#3a474f', p.q.choice(['plain', 'dark', 'plain'])) for i in range(8) for j in range(6)]; T['hblk'] = p.done(1, 1, 0), [6.4, 6]; p = Pn(3.2, 6, '#2f4a58', 125); [p.glass(i * .8 + .03, j + .03, i * .8 + .77, j + .97, '#5fa3c4', 'plain') for i in range(4) for j in range(6)]; T['hblu'] = p.done(1, 1, 0), [3.2, 6]
    p = Pn(3, 3, '#a9aaa6', 126); [p.R(x, 0, x + .12, 3, mul(p.c, .82)) for x in np.arange(0, 3, .3)]; T['hshed'] = p.done(5, 2, 5), [3, 3]; p = Pn(2, 2.3, '#3a3634', 127); p.glass(.1, .1, .95, 2.2, '#5f6f72', 'plain'); p.glass(1.05, .1, 1.9, 2.2, '#5f6f72', 'plain'); T['hdoor'] = p.done(0, 1, 0), [1, 1]
    p = Pn(4, 2.6, '#d9d9d4', 128); [p.R(x, 0, x + .05, 2.6, '#8a8d8e') for x in np.arange(0, 4, .25)]; T['shut'] = p.done(4, 1, 2), [4, 2.6]; p = Pn(8, 2.2, '#e6e3da', 129)      # 골목 벽화 담
    for i, c in enumerate(['#e9cf52', '#e6e3da', '#8fc4b4', '#e6e3da']): p.R(i * 2, 0, i * 2 + 2, 2.2, c); x = i * 2 + 1; p.d.line([(x * p.k, 2.2 * p.k), (x * p.k, .8 * p.k)], fill=hx('#7a5038'), width=16); [p.d.line([(x * p.k, (1.5 - t * .25) * p.k), ((x + s * .55) * p.k, (1.0 - t * .25) * p.k)], fill=hx('#7a5038'), width=9) for t in range(3) for s in (-1, 1)]; [p.d.ellipse(((x + a) * p.k - 14, e * p.k - 9, (x + a) * p.k + 14, e * p.k + 9), fill=hx(p.q.choice(['#a0442e', '#c96a3a', '#7f9a3e', '#e0a23a']))) for a, e in ((p.q.uniform(-.8, .8), p.q.uniform(.15, 1.3)) for _ in range(16))]
    p.R(0, 0, 8, .12, '#b9b6ae'); T['mural'] = p.done(3, 2, 3), [8, 2.2]; T['rwall'] = FAC.brick(4, 4, RB, '#9a8d80', 505), [4, 4]
    # 한옥
    p = Pn(3, 3, '#3a3f44', 130); W_, H2 = p.im.size; xx = np.arange(W_) / p.k; yy = np.arange(H2) / p.k; v = .62 + .5 * np.abs(np.sin(np.pi * xx / .3)) ** .7; v = np.tile(v, (H2, 1)) * (1 - .2 * ((yy % .33) < .04))[:, None]; p.im = Image.fromarray(np.clip(v[:, :, None] * np.array(hx('#50565c'), float)[None, None], 0, 255).astype('u1')); T['gtile_'] = p.done(4, 2, 2), [3, 3]; a = np.asarray(T['gtile_'][0], float); T['btile_'] = Image.fromarray(np.clip(a * np.array([.86, 1.08, 1.16]), 0, 255).astype('u1')), [3, 3]
    def door(p, i, j):                                   # 단청 법당 한 칸: 붉은 기둥, 초록 살문, 위쪽 단청
        p.R(0, 0, p.w, .95, '#2f6f5a'); [p.R(x, .1, x + .2, .42, c) for x, c in zip(np.arange(.05, p.w, .25), ['#c8452f', '#3f8f9f', '#e0b04a', '#7f4a8f'] * 9)]; [p.d.ellipse(((x - .1) * p.k, .5 * p.k, (x + .1) * p.k, .7 * p.k), fill=hx(c)) for x, c in zip(np.arange(.2, p.w, .34), ['#e0b04a', '#c8452f', '#f0e6d0'] * 9)]; p.R(0, .8, p.w, .95, '#8a2f26'); p.R(.2, .95, p.w - .2, 2.9, '#3f8f78')
        n = 4; w = (p.w - .4) / n
        for a in range(n): x0 = .2 + a * w; p.R(x0 + .04, 1.0, x0 + w - .04, 2.35, '#d9d3bd'); [p.R(x, 1.0, x + .025, 2.35, '#2f7f68') for x in np.arange(x0 + .1, x0 + w - .05, .11)]; [p.R(x0 + .04, y, x0 + w - .04, y + .025, '#2f7f68') for y in np.arange(1.05, 2.35, .13)]; p.R(x0 + .06, 2.42, x0 + w - .06, 2.85, '#357f6a')
        p.R(0, 0, .18, 3, '#8a2f26'); p.R(p.w - .18, 0, p.w, 3, '#8a2f26'); p.R(0, 2.9, p.w, 3, '#8d8a84')
    T['kdoor'] = sheet(door, 2.8, 3, '#8a2f26', 131, 1, 3)
    def kw(p, i, j): p.R(0, 0, .2, 3, '#8a2f26'); p.R(0, 0, p.w, .6, '#2f6f5a'); [p.R(x, .1, x + .2, .4, c) for x, c in zip(np.arange(.05, p.w, .25), ['#c8452f', '#3f8f9f', '#e0b04a'] * 9)]; p.R(0, .6, p.w, .72, '#8a2f26')
    T['kwall'] = sheet(kw, 2.8, 3, '#cfc2a4', 132, 1, 3); kb = FAC.brick(3.0, 3.0, ['#5f4038', '#6a473d', '#553830', '#734e42'], '#8a7f76', 506, .2, .075)
    T['kbrk'] = sheet(lambda p, i, j: (p.win(.7, .9, 2.3, 2.2, 2, '#a5764a', '#c9bfa6', .09, None, True, ['blind', 'blind']), [p.R(x, .95, x + .02, 2.15, '#a5764a') for x in np.arange(.8, 2.2, .14)]), 3.0, 3.0, '#5f4038', 133, 1, 3, kb); T['kcrm'] = sheet(lambda p, i, j: (p.win(.5, .8, 2.5, 2.3, 2, '#4a4f50', '#4f8288', .06), p.R(0, 2.85, p.w, 3.0, '#cfc6b4')), 3.0, 3.0, '#e6dcc8', 134, 2, 3)
    p = Pn(2.4, 1.2, '#7f3a2c', 135); [p.R(x, 0, x + .1, 1.2, '#3f8f78') or p.R(x + .1, 0, x + .13, 1.2, '#e0b04a') for x in np.arange(0, 2.4, .24)]; T['ksof'] = p.done(1, 1, 1), [2.4, 1.2]; p = Pn(2.4, 1.2, '#8a7a66', 136); [p.R(x, 0, x + .1, 1.2, '#5f4a38') for x in np.arange(0, 2.4, .3)]; T['ksofw'] = p.done(1, 1, 1), [2.4, 1.2]
    return enc(T)
def site_tex():
    o, cell = b.textures(); T = {}; f = lambda c, s=256: Image.new('RGB', (s, s), hx(c)); keep = {'asphalt', 'park', 'grass', 'conc', 'curb', 'leaf', 'rail'} | {k for k in o if k.startswith(('sign', 'shopsign')) and k not in ('signarch', 'signstain')}; o = {k: v for k, v in o.items() if k in keep}
    T['paver'] = noise(blocks(512, 512, 16, 8, '#8f8678', ['#b9ab97', '#ad9f8b', '#c3b6a2', '#a5947f', '#b8a18a'], 6, 1, 1), 5, 7), [3.2, 3.2]; T['pave2'] = noise(blocks(512, 512, 16, 8, '#8d8c88', ['#bdbbb5', '#b5b3ad', '#c4c2bc', '#a9a7a1'], 31, 1.4, 1), 5, 9), [3.6, 3.6]; T['gran'] = FAC.stone(4.8, 4.8, 1.2, 1.2, ['#c9c5bd', '#c4c0b8', '#cecac2'], '#a19d95', 14, False, .006, 9), [4.8, 4.8]
    T['rubber'] = noise(noise(f('#c9834a'), 9, 11), 6, 12, 5), [9, 9]; T['rubberb'] = noise(noise(f('#5f9fc0'), 9, 13), 6, 14, 5), [9, 9]; T['rubberd'] = noise(noise(f('#3c4650'), 7, 15), 6, 16, 5), [9, 9]; T['sand'] = noise(noise(f('#cbb896'), 9, 17), 6, 18, 5), [9, 9]; T['clay'] = noise(noise(f('#c8ab7c'), 9, 19), 6, 20, 5), [7, 7]; q = f('#7a5f49'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 3), fill=hx('#4d3b2d')) for y in range(0, 256, 32)]; T['wood'] = noise(q, 9, 9), [1.6, 1.6]
    # 옹벽: 막돌(현대 단지), 흰 콘크리트 판(현대 위쪽), 짙은 돌판(어울림), 자연석(풍림·동인), 벽돌(절)
    im = Image.new('RGB', (1024, 1024), hx('#cfc9bc')); d = ImageDraw.Draw(im); q = random.Random(6); n = 7
    for i in range(-1, n + 1):
        for j in range(-1, n + 1): q2 = random.Random((i % n) * 31 + (j % n) * 7); cx, cy = (i + .5 + q2.uniform(-.14, .14)) * 1024 / n + (j % 2) * 1024 / n / 2, (j + .5 + q2.uniform(-.12, .12)) * 1024 / n; r = 1024 / n * .47; c = hx(q2.choice(['#6f7274', '#7c7f80', '#636668', '#888a89', '#75706a'])); P = [(cx + r * q2.uniform(.82, 1.12) * np.cos(t), cy + r * q2.uniform(.8, 1.1) * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 8)[:-1]]; d.polygon(P, fill=c)
    T['wrub'] = noise(noise(im, 7, 7), 5, 8, 3), [4.2, 4.2]; p = Pn(6, 3, '#d3d4d2', 200); [p.R(x, 0, x + .05, 3, mul(p.c, .7)) for x in (0, 2, 4)]; p.R(0, 0, 6, .12, mul(p.c, 1.04)); T['wconc'] = p.done(7, 2, 9), [6, 3]
    T['wdark'] = FAC.stone(7.2, 4.8, 1.2, .8, ['#8b8d8f', '#85878a', '#919395', '#7f8184'], '#5c5e61', 201, True, .01, 6), [7.2, 4.8]; T['wnat'] = noise(blocks(512, 512, 8, 5, '#6a635a', ['#9a9084', '#8f8579', '#a59b8e', '#857b70', '#948a80'], 5, .6, 1), 9, 5), [4.6, 3.6]; T['wivy'] = noise(noise(f('#4f6f3a', 512), 22, 21), 12, 22, 4), [5, 5]; T['wbrk'] = FAC.brick(4, 4, ['#9a7a62', '#8f6f58', '#a5856c', '#876850'], '#b5a995', 202), [4, 4]
    T['gdark'] = FAC.stone(4.8, 3.6, 1.2, .6, ['#4b4f52', '#515558', '#464a4d'], '#2c2e30', 13, True, .01, 9), [4.8, 3.6]; T['gpink'] = FAC.stone(4.8, 3.6, 1.2, .6, ['#c9a894', '#bf9c88', '#d2b3a0', '#b8927e'], '#8d7565', 203, True, .01, 7), [4.8, 3.6]
    T['siding'] = (lambda p: (p.grooves(.58, 0, None, 0, None, .025, .78), p.done(3, 1.5, 3))[1])(Pn(8, 5.8, '#a6a8a9', 204)), [8, 5.8]; T['shing'] = noise(blocks(512, 512, 14, 9, '#4f2420', ['#7f3a34', '#74332e', '#8a423b', '#6c2e29'], 2), 6, 18), [3, 2.6]
    T['bfence'] = b.t.rail(col=(62, 84, 72), n=22), [2.6, 1.2]; T['gfence'] = b.t.rail(col=(214, 218, 214), n=18), [3, 1.1]; im = Image.new('RGB', (256, 64), hx('#e8e9e6')); d = ImageDraw.Draw(im); [d.polygon([(x, 0), (x + 32, 0), (x + 52, 64), (x + 20, 64)], fill=hx('#e2b02c')) for x in range(-32, 288, 64)]; T['warn'] = im, [2, .5]
    im = Image.new('RGB', (512, 384), hx('#5f4634')); d = ImageDraw.Draw(im); T['cargate'] = noise(f('#1c1d1f'), 3, 3), [3, 3]; H9 = FAC.hill(); [T.__setitem__(f'shop{i}', (H9[f'sf{i}'][0], [5.6, 3.8])) for i in range(5)]; T['wup'] = H9['w_up']; im = Image.new('RGB', (256, 256), hx('#b9b8b2')); T['roof'] = noise(noise(im, 6, 8), 5, 9, 5), [6, 6]
    o.update(enc(T)); return o, cell
if __name__ == '__main__':
    import time
    x = y = 0; P = Image.new('RGB', (2200, 1700), 'gray')
    for fn in (hyundai, eoullim, pungnim, etc_tex, house_tex):
        t = time.time()
        for k, (v, s) in fn().items():
            im = Image.open(io.BytesIO(v)).convert('RGB'); im.thumbnail((210, 270)); P.paste(im, (x, y)); ImageDraw.Draw(P).text((x + 3, y + 3), k, fill='red'); x += 214
            if x > 1990: x = 0; y += 275
        print(fn.__name__, round(time.time() - t, 1))
    P.save('/home/claude/w/tex.jpg'); o, c = site_tex(); S_ = [Image.open(io.BytesIO(v[0])).convert('RGBA') for k, v in sorted(o.items()) if k.startswith('shopsign')]; M = Image.new('RGBA', (1024 * len(S_), 1024), (120, 140, 150, 255)); [M.alpha_composite(s, (i * 1024, 0)) for i, s in enumerate(S_)]; M.convert('RGB').save('/home/claude/w/signs.jpg'); print(len(o), len(S_), sum(len(v[0]) for v in o.values()) // 1024)
