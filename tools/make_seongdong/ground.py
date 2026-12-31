# 바닥: 구역을 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
hp = lambda f, x, y: h1(f, D(x, y))
hs = lambda f, u, v: hp(f, *FS(u, v))
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
def ramp(L, w, H, m, n='path', cap=2, js=1):            # 꺾인 선을 따라가는 비탈길. H = 마디 높이
    d = [L.project(Point(p)) for p in L.coords]; f = PchipInterpolator(d, H); add(n, L.buffer(w / 2, cap_style=cap, join_style=js), lambda x, z: f(shapely.line_locate_point(L, shapely.points(x, z))), m)
def stairs(a, b, w, h0, h1_, m='gran', rise=.27, n='stair'):      # a(아래, raw) → b(위)
    a, b = np.array(a), np.array(b); k = max(2, ceil(abs(h1_ - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1_ - h0) * (i + 1) / k, m)
# ── 성동고 높이 ── TI 정문·정보관 마당, TM 본관·체육관 앞 광장, TF 운동장, TN 북쪽 농구장, TS 신당초, TB 보훈회관
TI, TM, TF, TN, TS, TB = -35.3, -29.7, -29.3, -32.9, -28.3, hs(OUT, 640, 150)
SQ_ = lambda *q: U_(FS, *q); SB = lambda a, b, c, d: UB(FS, a, b, c, d); SL_ = lambda *q: UL(FS, *q)
CN = (167, 47); arc = lambda r_, a0, a1, n=24, c=CN: [(c[0] + r_ * cos(radians(t)), c[1] + r_ * sin(radians(t))) for t in np.linspace(a0, a1, n)]      # 정보관 중심에서 잰 호(시계 방향, 동=0, 남=90)
hG = hs(OUT, 62, -42); add('drive', SQ_((56, -52), (70, -56), (100, -40), (108, -40), (108, -22), (92, -22), (70, -36), (56, -40)), lambda x, z: OUT(x, z) + (TI - OUT(x, z)) * sm((P_FS(x, z)[0] - 62) / 30), 'asphalt')
def P_FS(x, z): px, py = P_(np.asarray(x), np.asarray(z)); c, n = cos(radians(13)), sin(radians(13)); return ((px - 930) * c + (py - 580) * n, -(px - 930) * n + (py - 580) * c)
fD = lambda x, z: TI + (TM - TI) * sm((P_FS(x, z)[1] - 40) / 150)                      # 정보관 동쪽 오르막
add('drive', SB(108, -40, 162, -22), TI, 'asphalt')
add('court', SB(245, -46, 336, -3), TN, 'court'); add('court', SB(241, -49, 340, -1), TN - .04, 'rubberd')
# 본관·정보관·체육관 자리
MAIN = [SQ_((255, 6), (303, 6), (303, 17), (363, 17), (363, 53), (250, 48)), SQ_((363, 11), (388, 11), (388, 17), (431, 17), (431, 8), (485, 8), (485, 52), (363, 52)), SB(255, 49, 263, 113), SQ_((239, 123), (264, 123), (264, 112), (278, 112), (278, 134), (319, 134), (319, 123), (386, 124), (386, 95), (413, 95), (413, 171), (385, 171), (385, 167), (239, 169)), SB(377, 52, 387, 124)]
GYM = SB(71, 114, 221, 188); RING = SQ_(*arc(52, 90, 245), *arc(56, 246, 268, 4), *arc(70, 270, 360)); HALL = SB(416, 217, 489, 331)
for g in MAIN: add('bld', g.buffer(-.3), TM - .12, 'conc')
add('bld', GYM.buffer(-.3), TI - .1, 'conc'); add('bld', HALL.buffer(-.3), TS - .5, 'conc'); add('bld', SQ_(*arc(66, 0, 360, 40)).buffer(-.3), TI, 'paver')
add('drive', SQ_((222, 8), (246, 4), (249, 48), (254, 50), (254, 112), (238, 122), (238, 172), (222, 172)), fD, 'asphalt')
add('court', SB(264, 54, 376, 122), TM, 'paver')        # 안마당
add('plaza', SQ_((62, 171), (70, 171), (70, 189), (222, 189), (222, 172), (412, 172), (412, 124), (414, 124), (414, 94), (388, 94), (388, 54), (452, 54), (462, 66), (452, 90), (440, 110), (430, 122), (436, 140), (444, 160), (446, 182), (428, 198), (412, 205), (62, 200)), lambda x, z: np.where(P_FS(x, z)[1] > 199, TM + (TF - TM) * np.clip((P_FS(x, z)[1] - 199) / 6, 0, 1), TM), 'gran1')
PITCH = SB(83, 206, 341, 329); add('court', PITCH, TF + .03, 'courtg'); add('court', SB(71, 206, 83, 341), TF, 'clay'); add('court', SB(83, 329, 341, 341), TF, 'clay'); add('court', SB(357, 206, 409, 327), TF + .02, 'courtn'); add('court', SB(341, 206, 412, 332), TF, 'dirt')
# 후문: 난계로 → 본관 동쪽 마당(붉은 길)
hB = hs(OUT, 520, -12); BG = SL_((524, -14), (518, -2), (512, 31), (500, 50), (487, 68), (474, 88), (468, 104), (465, 121), (468, 138), (473, 152)); ramp(BG, 6.4, [hB, hB, hB + .1, TM + .3, TM + .2, TM + .2, TM + .3, TM + .5, TM + .8, TS - .1], 'rubberr', 'drive')
add('drive', SQ_((465, 150), (480, 150), (494, 160), (490, 200), (488, 214), (464, 212), (468, 180)), TS, 'gran1')
# ── 신당초 ──
EGG = [(513, 114), (528, 92), (542, 74), (555, 63), (570, 60), (584, 64), (592, 76), (593, 90), (587, 105), (576, 122), (562, 134), (549, 140), (536, 139), (533, 133)]
ARC_O = [(513, 126), (508, 137), (503, 151), (499, 163), (496, 174), (493, 188), (492, 201), (491, 220), (491, 242)]; ARC_I = [(533, 133), (526, 152), (521, 166), (517, 180), (514, 198), (513, 217), (512, 240)]
SD_A = SQ_(*ARC_O, *ARC_I[::-1]); SD_B = SB(528, 151, 590, 191); SD_C = SB(489.5, 238, 560, 278); SD_E = SQ_(*EGG)
for g in (SD_E, SD_A, SD_B, SD_C): add('bld', g.buffer(-.3), TS - .1, 'conc')
hE = hs(OUT, 556, 30); add('drive', SQ_((532, 0), (556, 6), (574, 36), (592, 58), (584, 62), (570, 58), (552, 62), (540, 74), (512, 112), (500, 108), (520, 70), (540, 34)), lambda x, z: OUT(x, z) + (TS - OUT(x, z)) * sm((LineString([D(*FS(530, 2)), D(*FS(600, 62))]).distance(Point(0, 0)) * 0 + shapely.distance(SL_((532, 0), (560, 20), (584, 44), (598, 62)), shapely.points(x, z))) / 16), 'rubberr')
add('lot', SQ_((514, 191), (580, 191), (572, 238), (513, 238)), TS, 'asphalt'); add('play', SQ_((501, 278), (556, 278), (548, 312), (501, 316)), TS + .03, 'rubber')
hS = hs(OUT, 496, 340); ramp(SL_((495, 279), (495, 305), (495, 338)), 4.4, [TS, TS + .3, hS], 'rubberr'); add('drive', SB(489, 212, 492, 236), TS, 'gran1')
# ── 보훈회관 ──
BOH = [(600, 102), (610, 101), (618, 119), (620, 142), (629, 162), (631, 178), (625, 200), (605, 194), (599, 169), (599, 117)]; add('bld', SQ_(*BOH).buffer(-.25), TB - .1, 'conc')
add('front', SQ_((596, 96), (640, 92), (650, 160), (640, 205), (596, 196)), lambda x, z: np.maximum(OUT(x, z), TB), 'gran1')
add('yard', SQ_((558, 327), (572, 276), (580, 240), (600, 198), (660, 208), (640, 290), (606, 334)), OUT, 'conc')
# 정문 안 마당(정보관·체육관 서쪽 포함)
add('yard', SQ_((66, -34), (92, -22), (162, -22), (222, 6), (222, 112), (70, 112), (70, 66), (96, 60), (96, 14), (66, 10)), TI, 'paver')
# ── 주택가 ── 골목(아스팔트)과 집터(시멘트)
def lane(f, w, *q): add('drive', UL(f, *q).buffer(w / 2, cap_style=2, join_style=1), OUT, 'asphalt')
lane(FC, 7.0, (60, -327), (365, -327)); lane(FC, 7.0, (40, -230), (150, -223), (300, -216), (365, -214)); lane(FC, 4.6, (10, -175), (70, -167), (120, -157.5), (162, -150), (212, -139), (262, -135), (286, -127), (296, -119), (365, -118)); lane(FC, 4.0, (213, -325), (213, -222)); lane(FC, 3.4, (203, -412), (203, -328)); lane(FC, 3.0, (10, -112), (62, -108), (105, -103), (165, -92))
lane(FA, 4.6, (58, 12), (60, -28), (95, -62), (122, -80), (160, -110), (196, -142)); lane(FN, 4.6, (232, -130), (226, -72)); lane(FE, 5.8, (-10, 55.5), (236, 55.5)); lane(FE, 5.4, (236, 50), (236, 130)); lane(FF, 5.0, (5, 92.5), (350, 92.5)); lane(FF, 5.0, (42, 196), (300, 194), (330, 180)); lane(FW, 4.6, (288, 5), (288, 84)); lane(FW, 4.4, (284, 79.5), (408, 79.5)); lane(FG, 4.2, (112, 503), (186, 503))
add('lot', UB(FE, 486, 99, 590, 124), OUT, 'asphalt'); add('lot', U_(FA, (168, -70), (228, -72), (228, -20), (200, -36)), OUT, 'gran1'); add('lot', UB(FN, 200, -103, 243, -44), OUT, 'asphalt'); add('lot', UB(FN, 16, -74, 60, -45), OUT, 'asphalt'); add('lot', UB(FW, 72, -34, 136, -8), OUT, 'asphalt')
for g in _bl:
    if g is not B_SCH: add('yard', g, OUT, 'conc')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran1=(215, 215, 210), rubber=(200, 110, 80), rubberr=(180, 60, 50), clay=(190, 110, 70), courtg=(60, 130, 70), courtn=(60, 80, 130), court=(60, 130, 90), rubberd=(50, 70, 60), dirt=(150, 120, 90)); k = 1.6; im = Image.new('RGB', (int(1160 * k), int(1300 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((P_(*p)[0] - 440) * k, (P_(*p)[1] - 290) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for x in range(450, 1590, 34):
        for y in range(300, 1580, 22): d.text(T(D(x, y)), f'{hp(gha, x, y) if SITE.contains(Point(D(x, y))) else hp(outer, x, y):.1f}', fill=(0, 0, 0) if SITE.contains(Point(D(x, y))) else (150, 150, 160))
    im.save('/home/claude/sd/zones.png'); print(len(REG), dict(TB=TB, hG=hG, hB=hB, hE=hE, hS=hS))
