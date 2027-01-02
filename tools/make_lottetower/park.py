# 광장·월드파크·승하차장·송파나루지하차도. 바닥은 겹치지 않게 앞에서부터 깎아 쓴다(put_). python3 park.py → out/site.glb, out/trees.glb
from layout import *
from shapely.affinity import rotate
Z1 = lambda *q: FP(*[(1150 + x / 2, 880 + y / 2) for x, y in q]); Z2 = lambda *q: FP(*[(700 + x * 6 / 13, 1320 + y * 6 / 13) for x, y in q])   # 스카이뷰 확대본에서 딴 점
P1 = lambda *q: PG(Z1(*q)); P2 = lambda *q: PG(Z2(*q)); sm_ = lambda g, r=1.2: g.buffer(-r).buffer(2 * r).buffer(-r)
ring_ = lambda P, k=2: PG(smoothring(P, k)); path = lambda P, w, k=2: LineString(smoothline(P, k)).buffer(w / 2, cap_style=2)
BLD = unary_union([PG(TOWER), AVENUEL, MALL, PG(ENT)])
# ── 바닥 나누기 ──
A1_ = ring_(Z2((165, 390), (180, 340), (250, 300), (380, 230), (430, 200), (490, 185), (560, 215), (620, 250), (700, 275), (800, 280), (900, 265), (1000, 225), (1090, 165), (1160, 110), (1230, 100), (1310, 60), (1370, 80), (1415, 130), (1425, 190), (1410, 250), (1380, 280), (1440, 325), (1500, 380), (1530, 440), (1500, 500), (1440, 540), (1410, 520), (1420, 450), (1370, 350), (1200, 215), (1100, 265), (1000, 300), (860, 355), (800, 365), (795, 390), (790, 440), (880, 480), (920, 530), (935, 590), (900, 610), (885, 560), (850, 500), (760, 500), (640, 540), (520, 590), (420, 640), (340, 655), (280, 620), (230, 560), (190, 470)), 1)
I1 = ring_(Z2((280, 400), (340, 350), (440, 300), (500, 285), (560, 300), (600, 340), (625, 420), (700, 440), (765, 455), (680, 490), (590, 520), (480, 570), (380, 620), (320, 610), (270, 560), (245, 500), (275, 470)), 1)
I2 = ring_(Z2((605, 325), (690, 345), (770, 365), (760, 410), (680, 410), (640, 390)), 1); I3 = ring_(Z2((1240, 125), (1320, 100), (1365, 140), (1385, 190), (1375, 240), (1330, 240), (1270, 190)), 1)
IM = P2((860, 295), (1165, 172), (1188, 180), (872, 312)); MG = P2((940, 350), (1190, 235), (1310, 325), (965, 522), (885, 420), (880, 380)); HB = ring_(Z2((812, 385), (865, 365), (872, 420), (955, 530), (930, 545), (880, 465), (805, 430)), 1)
FR_N = path([ux(US0 - 4, -14.3), ux(-60, -14.3), ux(-36, -14.3)], 6.4); FR_S = path([ux(US0 - 6, 12.1), ux(-20, 12.1), ux(6, 12.1), ux(13, 8)], 5.6)
EL = unary_union([path([ux(US3 + 6, -14), ux(215, -14), ux(190, -14.5), ux(172, -13)], 5.6), path([ux(US3 + 6, 12), ux(215, 12), ux(190, 12.3), ux(172, 10)], 5.4), ring_([ux(188, -17.3), ux(170, -17), ux(160, -13), ux(155, -4), ux(157, 8), ux(165, 14.5), ux(188, 15), ux(188, 9.3), ux(178, 9), ux(166, 5.5), ux(165, -5.5), ux(178, -11), ux(188, -11.2)], 1)])
ASPH = unary_union([A1_.difference(unary_union([I1, I2, I3, IM])), FR_N, FR_S, EL])
# 지하 주차장으로 내려가는 굽은 길(I1 안)과 작은 선큰(I3 안): 바닥보다 낮다
RL = smoothline(Z2((258, 512), (290, 560), (345, 592), (430, 570), (520, 535), (588, 505)), 2); RAMP = LineString(RL).buffer(2.6, cap_style=2).intersection(I1.buffer(-.4)); GBOX = P2((393, 455), (513, 418), (528, 462), (400, 512))
SUNK = P2((1258, 138), (1322, 118), (1352, 160), (1366, 205), (1345, 222), (1282, 185)).buffer(-.3); VOID = P2((1185, 262), (1240, 300), (1292, 318), (1200, 292)).buffer(.4)
rl = LineString(RL); rampy = lambda x, z: -3.4 * min(1, max(0, rl.project(Point(x, z)) / (rl.length - 2)))
EXR = P1((560, 255), (600, 300), (632, 380), (635, 420), (585, 437), (582, 370), (548, 305), (512, 292)); EXG = P1((470, 335), (512, 292), (548, 305), (582, 370), (585, 437), (520, 395))   # 잔디광장 동쪽 굽은 경사 구조물
erl = LineString(smoothline(Z1((540, 275), (590, 335), (612, 430)), 2)); exy = lambda x, z: -3.2 * (1 - min(1, max(0, erl.project(Point(x, z)) / erl.length)))
PITS = [(RAMP, rampy), (SUNK, lambda x, z: -3.2), (EXR, exy), (EXG, lambda x, z: -3.2)]
LAWN = ring_(Z1((30, 75), (100, 45), (200, 32), (330, 45), (450, 90), (565, 165), (540, 200), (380, 318), (210, 435), (110, 250)), 1)
BE = P1((255, 490), (300, 430), (470, 300), (590, 225), (612, 215), (660, 300), (678, 360), (640, 402), (585, 442), (420, 520), (305, 560)); B2 = ring_(Z1((378, 600), (430, 555), (600, 505), (605, 560), (585, 640), (555, 700), (522, 745), (470, 690)), 1)
FG = P1((648, 440), (715, 430), (760, 540), (860, 780), (880, 850), (790, 905), (570, 770), (640, 600)); ST3 = P1((570, 880), (690, 955), (525, 1060))
BS1 = ring_(Z1((190, 665), (280, 680), (310, 780), (355, 870), (210, 930), (200, 880)), 1); SKY = P1((283, 678), (460, 808), (360, 868), (313, 780)); B3 = P1((368, 880), (470, 822), (545, 850), (530, 950), (500, 1010), (440, 950)); B4 = P1((365, 900), (430, 955), (495, 1040), (490, 1075), (400, 1120), (420, 1080), (425, 1030), (410, 960), (380, 915))
EV = P1((745, 372), (1320, 125), (1470, 420), (1485, 480), (1300, 600), (1250, 560), (885, 815)); EVT = [P1((735, 375), (835, 335), (850, 440), (770, 465)), ring_(Z1((885, 800), (960, 740), (1200, 575), (1260, 600), (1060, 740), (900, 835)), 1), ring_(Z1((1255, 510), (1440, 415), (1485, 480), (1300, 600)), 1)]
NEG = PG(FP((1835, 930), (1870, 915), (1905, 890), (2010, 850), (2110, 825), (2150, 930), (2110, 985), (1980, 1060), (1903, 1105), (1885, 1055))); SND = ring_(Z1((1365, 120), (1450, 110), (1600, 290), (1500, 310), (1480, 370)), 1)
POND = ring_(FP((2032, 858), (2101, 843), (2098, 893), (2075, 924), (2048, 912), (2028, 878)), 2)
# 타워 북쪽 화단, 북서 광장 화단, 서쪽·남서쪽 녹지
BN = ring_(FP((1100, 1060), (1147, 1020), (1182, 1060), (1222, 1120), (1217, 1145), (1190, 1120)), 1)
NWB = [ring_(FP(*q), 1) for q in (((482, 1140), (555, 1115), (570, 1145), (570, 1200), (610, 1275), (627, 1300), (595, 1312), (555, 1305), (515, 1250), (485, 1190)), ((582, 902), (715, 842), (717, 870), (685, 930), (610, 992), (585, 960)), ((645, 1330), (668, 1360), (705, 1440), (690, 1470), (660, 1430), (635, 1370)))]
SWB = ring_(Z2((135, 480), (160, 400), (200, 540), (260, 630), (340, 665), (430, 650), (640, 560), (800, 505), (870, 520), (885, 575), (640, 712), (600, 700), (520, 722), (430, 738), (340, 720), (250, 680), (190, 600)), 1)
CLN = P2((262, 700), (290, 704), (340, 728), (430, 748), (520, 732), (610, 712), (620, 725), (365, 876), (300, 830)); WSB = ring_(Z2((20, 520), (80, 540), (130, 600), (250, 830), (240, 860), (190, 850), (90, 670)), 1)
WALLP = smoothline(Z2((275, 694), (340, 722), (430, 741), (520, 725), (606, 700)), 2)
PROM = Polygon([ux(-30, -18.5), ux(168, -18.5), ux(168, -11.2), ux(14, -11.2), ux(14, -17.4), ux(-30, -17.4)]).union(Polygon([ux(155, -23), ux(282, -23), ux(282, -17.2), ux(155, -17.2)]))
S_P = [path(Z1((800, 945), (1000, 1040), (1230, 1090), (1560, 1120)), 9), path(Z1((960, 985), (1050, 910), (1180, 915), (1290, 900), (1325, 800), (1210, 715)), 5.5), path(Z1((1020, 1050), (1160, 965), (1400, 830), (1620, 690)), 3.2)]
SOUTH = Polygon([ux(14, -11.2), ux(153, -11.2), ux(153, 21), ux(14, 21)])
SBELT = Polygon([ux(US0 - 4, 15.5), ux(300, 15.5), ux(300, 21), ux(US0 - 4, 21)])
REG, used = [], unary_union([BLD, TUN_W, TUN_E])
def put_(n, g, curb=0):
    global used; g = g.simplify(.05).intersection(SITE).difference(used).buffer(-.03, join_style=2).buffer(.03, join_style=2)
    REG.append((n, g, curb)); used = used.union(g)
for p, _ in PITS: used = used.union(p)
put_('asph', unary_union([ASPH, Polygon([ux(US0 - 6, N0 - .6), ux(US0, N0 - .6), ux(US0, N1 + .6), ux(US0 - 6, N1 + .6)]), Polygon([ux(US3, N0 - .6), ux(US3 + 10, N0 - .6), ux(US3 + 10, N1 + .6), ux(US3, N1 + .6)])])); put_('bed', IM, .25); put_('bed', I2, .25); put_('lawn', I1.difference(path(Z2((330, 440), (480, 400), (600, 360)), .8)), .25); put_('bed', I3, .25); put_('lawn', MG, .3); put_('bed', HB, .25)
put_('lawn', LAWN, .12); put_('bed', BE, .35); put_('bed', B2, .35)
FGP = unary_union([Point(*Z1((700, 732))[0]).buffer(6.6).difference(Point(*Z1((700, 732))[0]).buffer(5.2))] + [path(Z1(*q), 1.5) for q in (((690, 470), (700, 540), (705, 610), (715, 682)), ((632, 588), (665, 600), (705, 610), (745, 600), (782, 583)), ((655, 695), (632, 702), (600, 705)), ((745, 690), (785, 698), (812, 760), (845, 798), (878, 802)), ((742, 775), (800, 805), (878, 802)), ((690, 782), (680, 810), (662, 835)))])
put_('gpath', FGP.intersection(FG)); put_('flower', FG, .2); put_('lawn', ST3, .15); put_('bed', BS1, .3); put_('lawn', SKY, .1); put_('bed', B3, .3); put_('bed', B4, .3)
[put_('bed', q, .2) for q in EVT]; put_('sand', EV.difference(PROM)); put_('water', POND)
NEP = unary_union([Point(*F(1950, 935)).buffer(8.3).difference(Point(*F(1950, 935)).buffer(6.6)), Point(*F(1966, 905)).buffer(6.2).difference(Point(*F(1966, 905)).buffer(4.8))] + [path(FP(*q), 1.7) for q in (((1865, 1010), (1900, 985), (1925, 965)), ((1950, 967), (1975, 1010), (1985, 1055)), ((1982, 935), (2010, 915), (2030, 900)), ((1972, 880), (1985, 862), (1990, 850)), ((1905, 985), (1950, 1000), (2040, 985), (2100, 975)))])
DECK = path(FP((2022, 862), (2018, 885), (2040, 922), (2070, 938)), 3.2).difference(POND); put_('deck', DECK); put_('gpath', NEP.intersection(NEG)); put_('sand', SND); put_('bed', NEG, .25)
put_('bed', BN, .3); [put_('bed', q, .35) for q in NWB]; put_('bed', SWB, .3); put_('lawn', CLN, .2); put_('bed', WSB, .3)
put_('prom', PROM); [put_('gpv' if i < 2 else 'redb', p.intersection(SOUTH)) for i, p in enumerate(S_P)]; put_('bed', SOUTH.buffer(-.3), .2)
put_('redb', path([ux(US0 - 4, 16.9), ux(300, 16.9)], 2.4)); put_('gpv', path([ux(US0 - 4, 15.4), ux(300, 15.4)], 1.4)); put_('bed', SBELT, .15)
NWR = smoothline(FP((420, 975), (470, 1000), (500, 1050), (505, 1120), (480, 1200)), 2); put_('redb', LineString(NWR).buffer(1.5))
WID = P2((230, 275), (490, 185), (560, 215), (800, 275), (1090, 165), (1140, 60), (1100, 0), (100, 0), (100, 300)); put_('brick', WID)
put_('pave', SITE)
# ── 무늬 ──
def textures():
    tx('asph', noise('#54585b', 7, 256, big=.05), (6, 6), rough=.95); im = pavers(['#9d9c96', '#a5a49e', '#96958f', '#abaaa4'], '#85847e', 8, 16, 512, True, 3); tx('pave', im, (4.8, 4.8), rough=.9)
    im = pavers(['#b3a68f', '#bbae98', '#aa9e88'], '#978b77', 8, 8, 512, False, 3, jw=2); d = ImageDraw.Draw(im); d.rectangle((0, 0, 64, 512), fill='#77746d'); tx('prom', grain(im, 3), (6, 6), rough=.9)
    tx('gpv', pavers(['#aaa9a2', '#b4b3ac', '#a09f98'], '#8d8c85', 6, 12, 256, True, 3), (2.4, 2.4), rough=.9); tx('redb', pavers(['#96594b', '#a06354', '#8b5145'], '#7a473c', 8, 16, 256, True, 4), (1.6, 1.6), rough=.9); tx('brick', pavers(['#8a8580', '#958f89', '#7f7a75'], '#6c6864', 10, 20, 256, True, 4), (2, 2), rough=.9)
    tx('lawn', noise('#7d9150', 12, 256, .7, .25), (9, 9), rough=1); tx('bed', noise('#5b6d3c', 20, 256, .9, .3), (6, 6), rough=1); tx('sand', noise('#a28b69', 8, 256, .5, .35), (9, 9), rough=1); tx('gpath', noise('#cbbf9f', 9, 256, .4, .1), (4, 4), rough=1)
    im = noise('#587039', 18, 256, .9, .2); d = ImageDraw.Draw(im)
    for _ in range(420): x, y = RND.integers(0, 256, 2); r = int(RND.integers(1, 4)); d.ellipse((x - r, y - r, x + r, y + r), fill=str(RND.choice(['#c8455a', '#e6c24a', '#d987b4', '#f0ead8', '#b04a7e'])))
    tx('flower', im, (7, 7), rough=1); im = Image.new('RGB', (256, 256), '#a98a63'); d = ImageDraw.Draw(im); [(d.rectangle((0, y, 256, y + 29), fill=str(RND.choice(['#b09068', '#a78860', '#b8986f']))), d.rectangle((0, y + 29, 256, y + 31), fill='#6f5a40')) for y in range(0, 256, 32)]; tx('deck', grain(im, 5), (1.4, 1.4), rough=.9)
    tx('water', noise('#3f5d58', 6, 128, 2, .2), (8, 8), rough=.12, metal=.1); im = pavers(['#d9d2c4', '#e0d9cc', '#cfc7b8'], '#aaa294', 4, 8, 256, True, 4); tx('stone', im, (3.2, 3.2), rough=.9)
    im = Image.new('RGB', (256, 256), '#cfc3ad'); d = ImageDraw.Draw(im)                            # 지하차도 입구 옹벽: 골이 진 벽돌 무늬
    for x in range(0, 256, 16): d.rectangle((x, 0, x + 3, 256), fill='#b3a68e')
    for y in range(0, 256, 32): d.line((0, y, 256, y), fill='#bdb199')
    tx('ribw', grain(im, 4), (2.4, 2.4), rough=.9)
    im = Image.new('RGB', (256, 512), '#e2dac6'); d = ImageDraw.Draw(im); [d.line((x, 0, x, 512), fill='#c9c0aa', width=2) for x in (0, 128)]; [d.line((0, y, 256, y), fill='#c9c0aa', width=2) for y in range(0, 512, 102)]; d.rectangle((0, 300, 256, 322), fill='#4f8f6a'); d.rectangle((0, 322, 256, 328), fill='#dfe7d9'); tx('tunw', grain(im, 2), (4, 5.4), rough=.5, glow=.18)
    im = Image.new('RGB', (128, 32), '#e7b92e'); d = ImageDraw.Draw(im); [d.polygon([(x, 32), (x + 32, 32), (x + 48, 0), (x + 16, 0)], fill='#22221f') for x in (-16, 48, 112)]; tx('haz', im, (2.4, .5), rough=.7)
    im = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 5, 127), fill='#3f7d63') for x in range(0, 128, 16)]; d.rectangle((0, 4, 127, 14), fill='#2f6650'); d.rectangle((0, 108, 127, 118), fill='#2f6650'); tx('railg', im, (1.6, 1.0), rough=.5, alpha='MASK', two=True)
    im = Image.new('RGB', (512, 128), '#16306e'); tx('bluep', im, (4, 1), rough=.5, glow=.15)
    PROP.update(curb=dict(rough=.9), dark=dict(rough=.9), glassg=dict(alpha='BLEND', op=.38, rough=.1, two=True), wht=dict(rough=.9, glow=.06), rope=dict(rough=.9))
# ── 바닥·턱 ──
def floors():
    flat('pave', SITE.difference(unary_union([BLD.buffer(-1), TUN_W, TUN_E, GPOLY, POND] + [p for p, _ in PITS])), -.07, '#8f8e88')   # 이음매로 땅이 비치지 않게 까는 밑판
    for n, g, c in REG:
        flat(n, g, .0 if n != 'water' else -.25, '#ffffff')
        if c:
            for q in geoms(g.simplify(.1), .5):
                walls('curb', q, 0, c, '#b9b7b0'); flat('curb', q.difference(q.buffer(-.22, join_style=2)), c, '#c4c2bb'); inn = q.buffer(-.22, join_style=2); flat(n, inn, c - .08)
        if n == 'water': walls('curb', g, -.6, .06, '#8d8a82', out=False)
    # 부지 가장자리 옆면(보도 밑으로 이어진다)
    walls('curb', SITE, -.5, 0, '#a9a7a0')
def crete(P, w, y, col='#f2f2ee', m='line', dash=None):
    L = LineString(P)
    if dash:
        s = 0
        while s < L.length: q = LineString([L.interpolate(s), L.interpolate(min(L.length, s + dash[0]))]); flat(m, q.buffer(w / 2, cap_style=2), y, col); s += dash[0] + dash[1]
    else: flat(m, L.buffer(w / 2, cap_style=2, join_style=2), y, col)
def marks():
    C0 = np.array(F(600, 1040)); pl = unary_union([g for n, g, _ in REG if n == 'pave'])                # 북서 광장: 서로 엇갈리는 흰 호
    zone = Point(*C0).buffer(46).intersection(pl).buffer(-.3); A_ = []
    for k in range(18):
        for s_ in (-1, 1): a0 = k * 2 * pi / 18; A_.append(LineString([C0 + (3 + r) * np.array((cos(a0 + s_ * r / 30), sin(a0 + s_ * r / 30))) for r in np.linspace(0, 42, 18)]).buffer(.13, cap_style=2))
    flat('line', unary_union([a.intersection(zone) for a in A_]), .025, '#d8d7d0')
    flat('line', unary_union([Point(*C0).buffer(r + .15, 24).difference(Point(*C0).buffer(r - .15, 24)) for r in (14, 27, 41)]).intersection(zone), .03, '#c9c8c1')
    ln = path(Z1((30, 130), (150, 480), (220, 600)), .25, 0).intersection(pl); flat('line', ln, .025, '#c98a3c')
    YL, WH, BL = '#e0a93a', '#f0f0ec', '#3f8fd0'; asp = unary_union([g for n, g, _ in REG if n == 'asph'])
    def ln_(P, w, c, dash=None, y=.03): crete(smoothline(P, 2), w, y, c, 'line', dash)
    ln_(Z2((455, 215), (520, 235), (600, 275), (720, 305)), .55, BL); ln_(Z2((1060, 165), (1130, 142), (1185, 160), (1260, 220), (1370, 290), (1440, 345), (1490, 400), (1495, 440), (1470, 500), (1440, 530)), .55, BL); ln_([ux(4, 12.1), ux(-30, 12.1), ux(-70, 12.1)], .55, BL)
    for q in (((430, 245), (520, 262), (610, 300), (720, 330), (840, 325)), ((900, 335), (1040, 282), (1190, 205), (1290, 285)), ((190, 400), (215, 500), (260, 600), (340, 635), (480, 595), (650, 525), (760, 480)), ((1180, 120), (1300, 78), (1370, 105), (1400, 170), (1395, 235))): ln_(Z2(*q), .14, WH, (2.2, 2.2))
    flat('line', A1_.buffer(-.35).difference(A1_.buffer(-.5)).intersection(asp.buffer(-.1)), .028, YL)
    for g in (I1, I2, I3, IM): flat('line', g.buffer(.5).difference(g.buffer(.35)).intersection(asp), .028, YL)
    for c, d_, L, w in ((Z2((905, 585))[0], UN, 4.6, 6), (Z2((1370, 322))[0], UN, 5, 6.5)):                       # 승하차장 건널목
        for i in range(6): u = (i - 2.5) * .95; p = (c[0] + UU[0] * u, c[1] + UU[1] * u); flat('line', LineString([(p[0] - d_[0] * 1.7, p[1] - d_[1] * 1.7), (p[0] + d_[0] * 1.7, p[1] + d_[1] * 1.7)]).buffer(.24, cap_style=2).intersection(asp), .032, WH)
    for s in np.arange(US0 + 8, -40, 6): flat('line', LineString([ux(s, -14.3), ux(s + 2.4, -14.3)]).buffer(.07, cap_style=2), .03, WH)
    for s in np.arange(US2 + 12, US3, 6): flat('line', LineString([ux(s, 12), ux(s + 2.4, 12)]).buffer(.07, cap_style=2), .03, WH)
    for i in range(9): flat('line', LineString([ux(161 + i * .2, -8 + i * 1.6), ux(164.8, -7 + i * 1.6)]).buffer(.14, cap_style=2).intersection(asp), .03, WH)
# ── 지하차도 ──
def under():
    SS = [US0 + i * 4 for i in range(int((US3 - US0) / 4) + 1)]; P3 = lambda s, n, y: (lambda q: A(q[0], y, q[1]))(ux(s, n)); top = -1.25
    def strip(m, n, ya, yb, face, s0, s1, col='#ffffff', o=0):            # face +1: 남쪽(+n)을 본다
        for a, b in zip(SS, SS[1:]):
            if b <= s0 or a >= s1: continue
            a, b = max(a, s0), min(b, s1); p, q = (a, b) if face > 0 else (b, a); u = (a, b) if face > 0 else (-b, -a)
            v = [P3(p, n, ya(p)), P3(q, n, ya(q)), P3(q, n, yb(q)), P3(p, n, yb(p))]; t = tsz(m); U = (u[0] / t[0], u[1] / t[0], u[1] / t[0], u[0] / t[0]); base = [udeck(p), udeck(q), udeck(q), udeck(p)]
            quad(m, *v, col, [(U[i], -(v[i][1] - base[i]) / t[1]) for i in range(4)])
    Dk = lambda s: udeck(s) - .25; kb = lambda s: udeck(s) + .45; zero = lambda s: 0.; sl = lambda s: top
    for n, f in ((N0, 1), (N1, -1)):
        for a, b in ((US0, US1), (US2, US3)): strip('ribw', n, Dk, lambda s: 1.0, f, a, b); strip('ribw', n - f * .35, lambda s: -.3, lambda s: 1.0, -f, a, b)
        strip('tunw', n, Dk, sl, f, US1, US2); strip('haz', n + f * .18, Dk, kb, f, US0 + 6, US3 - 6)
        for a, b in zip(SS, SS[1:]):
            q0, q1 = n, n + f * .18; quad('haz', P3(a, max(q0, q1), kb(a)), P3(b, max(q0, q1), kb(b)), P3(b, min(q0, q1), kb(b)), P3(a, min(q0, q1), kb(a)), '#b9b3a0', ((0, .01), (.02, .01), (.02, 0), (0, 0)))
        for a, b in ((US0, US1), (US2, US3)):
            lo, hi = sorted((n, n - f * .35)); flat('curb', upoly(a, b, lo, hi), 1.0, '#d3d0c6'); m = n - f * .17; U = (b - a) / 1.6; both('railg', P3(a, m, 1.), P3(b, m, 1.), P3(b, m, 1.95), P3(a, m, 1.95), '#ffffff', ((0, 1), (U, 1), (U, 0), (0, 0)))
            for s, fc in ((a, 'w'), (b, 'e')): L, R = ux(s, lo), ux(s, hi); wall('curb', *((L, R) if fc == 'w' else (R, L)), -.3, 1., '#d3d0c6')
    for f in (1, -1):                                                     # 가운데 분리대 + 굴 안 기둥
        strip('haz', NM + f * .32, Dk, lambda s: udeck(s) + .5, f, US0 + 3, US3 - 3); strip('ribw', NM + f * .2, lambda s: udeck(s) + .4, lambda s: udeck(s) + .95, f, US0 + 6, US3 - 6)
    for a, b in zip(SS, SS[1:]):
        for lo, hi, h in ((NM - .32, NM + .32, .5), (NM - .2, NM + .2, .95)): quad('curb', P3(a, hi, udeck(a) + h), P3(b, hi, udeck(b) + h), P3(b, lo, udeck(b) + h), P3(a, lo, udeck(a) + h), '#c9c4b6')
        quad('asph', P3(a, N1, udeck(a) - .22), P3(b, N1, udeck(b) - .22), P3(b, N0, udeck(b) - .22), P3(a, N0, udeck(a) - .22))
    ang = atan2(UU[1], UU[0])
    for s in np.arange(US1 + 3, US2, 6): x, z = ux(s, NM); box('tunw', Fr(x, z, ang), -.3, .3, -.18, .18, UD + .9, top, '#e9e3d4', 'nsew')
    flat('curb', TUN, top, '#b9b5aa', False)
    for n in (-7.6, -3.2, 2.1, 6.4):
        for s in np.arange(US1 + 2, US2 - 2, 7.): x, z = ux(s, n); box('lamp', Fr(x, z, ang), -1.3, 1.3, -.12, .12, top - .12, top - .02, '#fff6df', 'nsewb')
    for s, f, nm in ((US1, -1, '서쪽'), (US2, 1, '동쪽')):                                   # 입구 머리보: 이름 글자
        a, b = (ux(s, N0), ux(s, N1)) if f < 0 else (ux(s, N1), ux(s, N0)); wall('stone', a, b, top, .95, '#ffffff'); s2 = s - f * .5; lo, hi = sorted((s, s2)); flat('curb', upoly(lo, hi, N0 - .35, N1 + .35), .95, '#d3d0c6'); wall('stone', (ux(s2, N1) if f < 0 else ux(s2, N0)), (ux(s2, N0) if f < 0 else ux(s2, N1)), 0, .95)
        text3('송파나루지하차도', on_wall(a, b, -.45, .04), .78, .07, '#2c5c46', '#21452f', 'paint', KR, .06)
        for n in (-5.4, 4.2): x, z = ux(s + f * .25, n); box('bluep', Fr(x, z, ang), -.1, .1, -.9, .9, top + .1, top + .55, '#ffffff'); 
    for s, f, n0, n1 in ((US0 + 30, -1, NM, N1), (US3 - 26, 1, N0, NM)):                       # 높이 제한·진입차단시설 문형
        y0 = udeck(s); yb = 4.9 + y0; lo, hi = n0 + .1, n1 - .1
        for n in (lo, hi): x, z = ux(s, n); cyl(x, z, y0 - .2, yb + .9, .16, n=8, col='#9aa09f', m='steel')
        for y in (yb, yb + .8): bar(P3(s, lo, y), P3(s, hi, y), .14, '#9aa09f', 'steel')
        x, z = ux(s + f * .12, (lo + hi) / 2); g = Fr(x, z, ang); box('bluep', g, -.06, .06, -3.0, 3.0, yb + .05, yb + .85); a, b = (ux(s + f * .2, (lo + hi) / 2 - 3), ux(s + f * .2, (lo + hi) / 2 + 3)); a, b = (a, b) if f < 0 else (b, a); text3('지하차도 진입차단시설', on_wall(a, b, yb + .25, .02), .42, .02, '#ffffff', '#ffffff', 'wht', KR, .03)
        both('haz', P3(s, lo, yb - .5), P3(s, hi, yb - .5), P3(s, hi, yb - .28), P3(s, lo, yb - .28), '#ffffff', ((0, 1), (3, 1), (3, 0), (0, 0)))
    # 송파대로 가운데 환승센터 버스 내리막(남쪽에서 북쪽으로 내려간다)
    c0, c1 = BUS; L = LineString([c0, c1]); u = np.array(c1) - np.array(c0); l = np.hypot(*u); u /= l; n = np.array((-u[1], u[0])); w = BW / 2; h = lambda d: -4.6 * sst(d / (l - 4)); pt = lambda d, o, y: A(c0[0] + u[0] * d + n[0] * o, y, c0[1] + u[1] * d + n[1] * o); D = np.linspace(0, l, 15)
    for a, b in zip(D, D[1:]):
        both('asph', pt(a, w, h(a)), pt(b, w, h(b)), pt(b, -w, h(b)), pt(a, -w, h(a)))
        for o in (w, -w): both('ribw', pt(a, o, h(a) - .3), pt(b, o, h(b) - .3), pt(b, o, .9), pt(a, o, .9))
    for o in (w, -w):
        o2 = o + np.sign(o) * .3; both('stone', pt(0, o2, -.3), pt(l, o2, -.3), pt(l, o2, .9), pt(0, o2, .9)); g = Polygon([tuple(pt(d, q, 0)[[0, 2]]) for d, q in ((0, o), (l, o), (l, o2), (0, o2))]); flat('curb', g, .9, '#d3d0c6'); both('railg', pt(0, (o + o2) / 2, .9), pt(l, (o + o2) / 2, .9), pt(l, (o + o2) / 2, 1.85), pt(0, (o + o2) / 2, 1.85), '#ffffff', ((0, 1), (l / 1.6, 1), (l / 1.6, 0), (0, 0))); both('curb', pt(0, o, -.3), pt(0, o2, -.3), pt(0, o2, .9), pt(0, o, .9), '#d3d0c6')
    both('dark', pt(l, -w, h(l) - .3), pt(l, w, h(l) - .3), pt(l, w, .2), pt(l, -w, .2), '#17191a'); g = Polygon([tuple(pt(d, q, 0)[[0, 2]]) for d, q in ((l - 7, w), (l + .4, w), (l + .4, -w), (l - 7, -w))]); prism(g, -.15, .9, '#cfcabd', 'stone', 'curb', '#c4c0b4', True)
BUS = ((-94.5, 124.5), (-137, 57.5)); BW = 4.6
_bl = LineString(BUS); BUSP = _bl.buffer(BW / 2, cap_style=2)
def median():                                                 # 송파대로 두 줄 사이 가운데 섬(내리막 둘레)
    g = PG(SGS[1:-1] + SGN[1:-1]).difference(unary_union([LineString(SGS).buffer(9.05, cap_style=2), LineString(SGN).buffer(10.05, cap_style=2), _bl.buffer(BW / 2 + .3, cap_style=2)])); g = unary_union([q for q in geoms(g.buffer(-.4).buffer(.4), 3)]); walls('curb', g, -.35, .08, '#b9b7b0'); flat('pave', g, .08)
def joints():                                                 # 지하차도 양 끝과 잠실로가 만나는 바닥(부지 밖)을 메운다
    j = unary_union([Polygon([ux(US3, -15.6), ux(US3 + 36, -15.6), ux(US3 + 36, 15.), ux(US3, 15.)]), Polygon([ux(US0 - 14, -14), ux(US0, -14), ux(US0, 15), ux(US0 - 14, 15)])]).difference(SITE); flat('asph', j, -.06)
    w = Polygon([ux(US3, 15.), ux(US3 + 34, 15.), ux(US3 + 34, 18.4), ux(US3, 18.4)]).difference(SITE); walls('curb', w, -.4, .03, '#b9b7b0'); flat('gpv', w, .03)
    flat('pave', Point(-59, 127).buffer(8).difference(unary_union([SITE, CARS])), -.02)        # 송파대로·잠실로 모퉁이
# ── 시설물 ──
def parasol(x, z, c='#f4f3ee', r=1.55, tb=True):
    cyl(x, z, 0, 2.55, .04, n=5, col='#8f9496', m='paint', cap=False); P = [(x + r * cos(i * pi / 4), 2.2, z - r * sin(i * pi / 4)) for i in range(8)]
    for i in range(8): tri('wht', P[i], P[(i + 1) % 8], (x, 2.85, z), c); tri('wht', P[(i + 1) % 8], P[i], (x, 2.75, z), '#d8d6ce')
    if tb:
        cyl(x, z, 0, .74, .42, n=8, col='#e7e5df')
        for a in (.5, 2.6, 4.7): box('paint', Fr(x + 1.05 * cos(a), z + 1.05 * sin(a), a), -.22, .22, -.22, .22, 0, .45, '#6d5a48'); box('paint', Fr(x + 1.25 * cos(a), z + 1.25 * sin(a), a), -.03, .03, -.22, .22, .45, .85, '#6d5a48')
def bench(x, z, a): f = Fr(x, z, a); box('deck', f, -.9, .9, -.22, .22, .38, .46); [box('paint', f, k - .05, k + .05, -.2, .2, 0, .38, '#5f6568', 'nsew') for k in (-.7, .7)]
def lamp(x, z, h=5.2): cyl(x, z, 0, h, .07, .05, 6, '#3f4648', 'paint', False); cyl(x, z, h, h + .5, .16, .2, 8, '#f6efdb', 'lamp')
def subway(x, z, ang, n, w=5.2, l=13.):                          # 지하철 출입구: 유리 지붕 + 내려가는 계단(바닥 무늬)
    f = Fr(x, z, ang); box('stone', f, -l / 2, l / 2, -w / 2 - .25, w / 2 + .25, 0, .22, faces='nsewt')
    for s in (-1, 1): box('stone', f, -l / 2, l / 2, s * w / 2 - .15, s * w / 2 + .15, .22, 1.1); both('glassg', f(-l / 2, s * w / 2, 1.1), f(l / 2, s * w / 2, 1.1), f(l / 2, s * w / 2, 2.9), f(-l / 2, s * w / 2, 2.9), '#a9c9cb')
    box('stone', f, l / 2 - .15, l / 2 + .15, -w / 2, w / 2, .22, 1.1); both('glassg', f(l / 2, -w / 2, 1.1), f(l / 2, w / 2, 1.1), f(l / 2, w / 2, 2.9), f(l / 2, -w / 2, 2.9), '#a9c9cb')
    for i in range(9): q = .22 + i * .02; quad('dark', f(-l / 2 + .8 + i * 1.2, w / 2 - .15, q), f(-l / 2 + 2.0 + i * 1.2, w / 2 - .15, q), f(-l / 2 + 2.0 + i * 1.2, -w / 2 + .15, q), f(-l / 2 + .8 + i * 1.2, -w / 2 + .15, q), [(v, v, v) for v in (.30 * .74 ** i, .30 * .74 ** (i + 1), .30 * .74 ** (i + 1), .30 * .74 ** i)])
    for k in np.linspace(-l / 2 + .2, l / 2 - .1, 5):
        for s in (-1, 1): bar(f(k, s * w / 2, .2), f(k, s * w / 2, 3.0), .12, '#c9ced0', 'steel')
        bar(f(k, -w / 2 - .5, 3.1), f(k, w / 2 + .5, 3.1), .14, '#c9ced0', 'steel')
    quad('glassg', f(-l / 2 - .9, w / 2 + .7, 3.05), f(l / 2 + .3, w / 2 + .7, 3.05), f(l / 2 + .3, -w / 2 - .7, 3.35), f(-l / 2 - .9, -w / 2 - .7, 3.35), '#8fb6b8'); box('steel', f, -l / 2 - .95, -l / 2 - .8, -w / 2 - .7, w / 2 + .7, 2.85, 3.4, '#c9ced0')
    box('bluep', f, -l / 2 - 1.02, -l / 2 - .95, -2.1, 2.1, 2.85, 3.45, '#ffffff', 'w'); a, b = f(-l / 2 - 1.05, -2.1)[[0, 2]], f(-l / 2 - 1.05, 2.1)[[0, 2]]; text3(f'{n} 잠실역', on_wall(a, b, 3.0, .0), .34, .02, '#ffffff', '#ffffff', 'wht', KR, .04)
    cyl(*f(-l / 2 - 1.6, w / 2 + .9)[[0, 2]], 0, 3.4, .06, n=6, col='#6d7376'); g = Fr(*f(-l / 2 - 1.6, w / 2 + .9)[[0, 2]], ang); box('bluep', g, -.06, .06, -.4, .4, 2.6, 3.4); a, b = g(-.07, -.4)[[0, 2]], g(-.07, .4)[[0, 2]]; text3(str(n), on_wall(a, b, 2.78, .0), .42, .02, '#f2c230', '#f2c230', 'wht', MB)
def tent(c, w, l, ang, h, cols, sides=True):
    f = Fr(*c, ang); [bar(f(a, b, 0), f(a, b, h), .1, '#d9d9d4') for a in (-l / 2, l / 2) for b in (-w / 2, w / 2)]; r = h + w * .28
    for s in (1, -1): a, b = (-l / 2, l / 2) if s > 0 else (l / 2, -l / 2); both('wht', f(a, s * w / 2, h), f(b, s * w / 2, h), f(b, 0, r), f(a, 0, r), cols[0])
    for e in (-l / 2, l / 2): p = [f(e, -w / 2, h), f(e, w / 2, h), f(e, 0, r)]; tri('wht', *p, cols[0]); tri('wht', p[1], p[0], p[2], cols[0])
    if sides: [both('wht', f(-l / 2, s * w / 2, h - .6), f(l / 2, s * w / 2, h - .6), f(l / 2, s * w / 2, h), f(-l / 2, s * w / 2, h), cols[1]) for s in (1, -1)]
def carousel(x, z, r, h, c1, c2_, tiers=1):
    n = 16; flat('deck', Point(x, z).buffer(r + .6, 8), .35); walls('paint', Point(x, z).buffer(r + .6, 8), 0, .35, '#e9e4d6'); cyl(x, z, .35, h, r * .24, n=12, col='#f2e6c4', m='wht'); P = [(x + r * 1.06 * cos(i * 2 * pi / n), z - r * 1.06 * sin(i * 2 * pi / n)) for i in range(n + 1)]
    for i in range(n):
        a, b = P[i], P[i + 1]; c = c1 if i % 2 else c2_; tri('wht', (a[0], h, a[1]), (b[0], h, b[1]), (x, h + r * .45, z), c); both('wht', (a[0], h - .7, a[1]), (b[0], h - .7, b[1]), (b[0], h + .1, b[1]), (a[0], h + .1, a[1]), c2_ if i % 2 else c1)
        t = (i + .5) * 2 * pi / n
        if i % 2 == 0: bar((x + r * .96 * cos(t), .35, z - r * .96 * sin(t)), (x + r * .96 * cos(t), h, z - r * .96 * sin(t)), .1, '#e5c56a', 'gold', 5)
        q = r * (.72 if i % 2 else .5); hx_, hz = x + q * cos(t), z - q * sin(t); bar((hx_, .35, hz), (hx_, h, hz), .05, '#e5c56a', 'gold', 4); g = Fr(hx_, hz, -t + pi / 2); y = 1.0 + .35 * (i % 3) / 2; c3 = ['#f4f1ea', '#d9b38a', '#b9c7d6'][i % 3]   # 목마
        box('paint', g, -.5, .5, -.16, .16, y, y + .38, c3, 'nsewtb'); box('paint', g, .36, .58, -.11, .11, y + .3, y + .85, c3); box('paint', g, .5, .85, -.1, .1, y + .68, y + .9, c3); [bar(g(k, s, y), g(k + .1, s, y - .45), .08, c3) for k in (-.4, .36) for s in (-.1, .1)]
    for i in range(n): a, b = P[i], P[i + 1]; tri('wht', (b[0], h, b[1]), (a[0], h, a[1]), (x, h, z), '#f0e7d2')
    cyl(x, z, h + r * .45, h + r * .45 + 1.1, .25, .02, 8, '#e5c56a', 'gold')
def props():
    for p in ((1341, 1206), (1354, 1217), (1374, 1237), (1392, 1252), (1435, 1284), (1460, 1299), (1481, 1314), (1500, 1325), (1519, 1334), (1453, 1153), (1450, 1173), (1446, 1191), (1441, 1207), (1435, 1221), (1429, 1235)): parasol(*F(*p))
    for p in ((2015, 847), (2046, 835), (2065, 825)): parasol(*F(*p), r=2.1)
    for a, b in (((368, 606), (528, 756)), ((568, 772), (782, 908))):                                    # 파라솔 뒤 어두운 덩굴 시렁
        (x0, z0), (x1, z1) = Z1(a, b); an = atan2(z1 - z0, x1 - x0); l = hypot(x1 - x0, z1 - z0); f = Fr((x0 + x1) / 2, (z0 + z1) / 2, an); box('stone', f, -l / 2, l / 2, -.2, .2, 0, .9); [box('paint', f, k - .08, k + .08, -1.3, -1.15, 0, 2.7, '#3c4144', 'nsew') for k in np.arange(-l / 2 + .5, l / 2, 3.6)]; [box('paint', f, k - .08, k + .08, .0, .15, .9, 2.7, '#3c4144', 'nsew') for k in np.arange(-l / 2 + .5, l / 2, 3.6)]
        [box('paint', f, k - .05, k + .05, -1.7, .5, 2.7, 2.85, '#4a5052', 'nsewtb') for k in np.arange(-l / 2 + .2, l / 2, .9)]
    # 잔디광장: 흰 둥근 조형물
    x, z = F(1196, 939); cyl(x, z, 0, .3, 2.2, n=16, col='#dedcd4', m='stone'); ball(x, z, 2.1, 1.95, '#f5f5f2')
    for p, r in (((1866, 977), 1.5), ((1894, 1021), 1.2)): x, z = F(*p); ball(x, z, r * .95, r, '#f6f6f3'); ball(x + r * 1.1, z + .2, r * .5, r * .55, '#f6f6f3')
    # 월드파크 놀이 마당
    c = F(1721, 1092); carousel(*c, 7.6, 4.6, '#bfe3d6', '#f4f0e2'); c = F(1798, 1017); carousel(*c, 4.2, 3.6, '#f0c9c4', '#fbf3df')
    an = atan2(-45, 125); q = Z1((845, 478), (925, 672), (1257, 368), (1100, 555), (945, 440)); tent(q[0], 9., 17., an, 3.4, ('#d5e6c4', '#bcd3a8')); tent(q[1], 9.5, 17.5, an, 3.4, ('#d5e6c4', '#bcd3a8')); tent(q[2], 6.5, 9, an + pi / 2, 3.2, ('#f1d77a', '#e99a9a')); tent(q[3], 4.5, 8.5, an, 2.8, ('#9dc6dd', '#f0eee6')); tent(q[4], 7., 8.5, an, 3.0, ('#e3b9cf', '#f0eee6')); q = Z1((1012, 582), (1172, 285), (1345, 325)); tent(q[0], 7.5, 7.5, an, 3., ('#c6b3dc', '#f0eee6')); tent(q[1], 2.6, 9., an, 2.6, ('#8fd0b6', '#f0eee6')); tent(q[2], 2.4, 9, an, 2.6, ('#d8c7a4', '#f0eee6'))
    x, z = Z1((990, 500))[0]; carousel(x, z, 4.4, 3.4, '#9fd2cf', '#f3e4ea')
    for p in ((870, 540), (900, 545), (930, 520), (860, 600), (900, 595), (1010, 300), (1030, 315), (1000, 320)): x, z = Z1(p)[0]; box('deck', Fr(x, z, an), -1, 1, -.4, .4, .7, .78, faces='nsewt'); box('paint', Fr(x, z, an), -.8, .8, -.3, .3, 0, .7, '#8d7a5e', 'nsew')
    for g, h in ((P1((1078, 232), (1205, 178), (1218, 212), (1092, 262)), 1.5), (P1((885, 322), (950, 292), (962, 318), (898, 346)), 1.5), (P1((900, 358), (960, 340), (972, 372), (908, 392)), 1.2)): prism(g, 0, h, '#cfcdc5', 'stone', 'solar', '#8fa0b8')    # 햇빛판 덮인 환기구
    for c, w, l, h, col in ((Z1((400, 403))[0], 5.2, 8.5, 3.0, '#8a6c5b'), (Z1((860, 388))[0], 4, 5, 2.6, '#a59a86'), (Z1((1280, 448))[0], 3, 4, 2.4, '#8fc7a6')): f = Fr(*c, an); box('deck', f, -l / 2, l / 2, -w / 2, w / 2, 0, h, col); box('paint', f, -l / 2 - .5, l / 2 + .5, -w / 2 - .5, w / 2 + .5, h, h + .25, col, 'nsewtb')
    fence = LineString(Z1((990, 300), (1310, 215), (1395, 385), (1180, 490), (1060, 625), (1000, 630), (915, 415), (990, 300)))
    for a, b in zip(fence.segmentize(3).coords, list(fence.segmentize(3).coords)[1:]): both('railg', (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 1., b[1]), (a[0], 1., a[1]), '#f2f5f0', ((0, 1), (2, 1), (2, 0), (0, 0)))
    f = Fr(*Z1((365, 795))[0], .35); box('paint', f, -3.3, 3.3, -3.4, 3.4, 0, .8, '#8d9699', 'nsewt', 'glroof', '#9fb4bd')             # 지하 천창
    # 정원 시렁
    f = Fr(*Z1((710, 525))[0], -.15); [bar(f(a, b, 0), f(a, b, 3), .28, '#f3f2ec') for a in (-3.3, 0, 3.3) for b in (-4, 0, 4)]; [bar(f(a, -4.2, 3), f(a, 4.2, 3), .25, '#f3f2ec') for a in (-3.3, 0, 3.3)]; [bar(f(-3.5, b, 3), f(3.5, b, 3), .25, '#f3f2ec') for b in (-4, 0, 4)]
    x, z = Z1((700, 735))[0]; cyl(x, z, .1, .5, 1.6, n=14, col='#ffffff', m='stone'); cyl(x, z, .5, 1.5, .5, .35, 10, '#c9c5b8'); cyl(x, z, 1.5, 1.7, .9, 1.1, 12, '#d8d4c8')
    # 달팽이 벽
    x, z = Z1((606, 950))[0]; T = np.linspace(0, 2.15 * pi, 30); R = 1.6 + T * .95; P = [(x + r * cos(t + 3.4), z + r * sin(t + 3.4)) for r, t in zip(R, T)]; prism(LineString(P).buffer(.35, cap_style=2), .1, 1.0, '#d9d2c0', 'stone'); prism(LineString(P).buffer(.75, cap_style=2).difference(LineString(P).buffer(.4, cap_style=2)), .1, .75, '#55733c', 'bed', 'bed')
    # 연못가: 난간·매점·환기 건물
    f = Fr(*F(2040, 1020), an); box('stone', f, -6.5, 6.5, -3, 3, 0, 4.2); box('paint', f, -6.9, 6.9, -3.4, 3.4, 4.2, 4.6, '#8d8f8a', 'nsewtb'); [box('dark', f, -6.2 + k * 2.1, -4.5 + k * 2.1, 3.0, 3.06, 1.2, 3.4, '#4c5355', 's') for k in range(6)]
    f = Fr(*F(2130, 972), an); box('deck', f, -2.6, 2.6, -1.8, 1.8, 0, 2.7); box('paint', f, -3.1, 3.1, -2.4, 2.4, 2.7, 2.95, '#f0efe9', 'nsewtb'); box('shop', f, -2.1, 2.1, 1.8, 1.84, .9, 2.4, '#ffffff', 's')
    for p in ((2060, 870), (2075, 885), (2050, 895)): x, z = F(*p); blob(x, -.25, z, .8, .12, .8, '#6f8f4a', 'leaf')
    for k in np.linspace(0, 2 * pi, 15)[:-1]: q = POND.exterior.interpolate(k / (2 * pi), normalized=True); blob(q.x, .1, q.y, rq.uniform(.5, .9), rq.uniform(.35, .6), rq.uniform(.5, .9), '#9a968c', 'curb')
    # 남서쪽 모퉁이 돌벽과 붉은 글자
    L = LineString(WALLP); W_ = [tuple(p) for p in resample(WALLP, n=28)]; W2 = off(W_, -.9); g = Polygon(W_ + W2[::-1]).buffer(0); prism(g, 0, 2.3, '#ffffff', 'stone', 'curb', '#dad4c6'); text3('LOTTE WORLD TOWER', on_curve(W_, L.length * .5, .85, .03), .95, .22, sp=.04)
    # 승하차장: 차고 지붕·붉은 조형물·화분
    f0 = GBOX; prism(f0, -.3, .9, '#b9b2a6', 'stone', 'pave', '#d0c9bd'); x, z = Z2((430, 375))[0]; cyl(x, z, .2, .5, 1.5, n=12, col='#dedbd2', m='stone')
    for i in range(7): a = i * .9; bar((x + 1.1 * cos(a), .5, z + 1.1 * sin(a)), (x + .9 * cos(a + 1.9), 3.6 - .2 * i, z + .9 * sin(a + 1.9)), .3, '#c02a3a', 'red', 6)
    for a, b, n in (((880, 300), (1160, 184), 15), ((400, 268), (480, 238), 5), ((470, 180), (560, 205), 4), ((700, 262), (820, 268), 0)):
        (x0, z0), (x1, z1) = Z2(a, b)
        for t in np.linspace(0, 1, n) if n else (): x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; cyl(x, z, 0, .7, .42, .5, 8, '#54585a'); blob(x, 1.15, z, .6, .65, .6, '#4c7040', 'leaf')
    # 굽은 벽(가운데 정원의 낮은 언덕 테두리)
    P = smoothline(Z2((988, 498), (1000, 440), (1040, 390), (1100, 355), (1170, 340), (1240, 350)), 2); prism(LineString(P).buffer(.2, cap_style=2).intersection(MG), .2, .75, '#e0d9c9', 'stone', 'curb', '#d9d3c6'); P = smoothline(Z2((340, 440), (440, 425), (520, 395), (590, 355)), 2); prism(LineString(P).buffer(.2, cap_style=2), .1, .8, '#e0d9c9', 'stone', 'curb', '#d9d3c6')
    # 지하철 출입구·승강기·자전거 타워
    sa = atan2(-59 + 20, -195 + 168); subway(*F(537, 957), -1.13 + pi, 1, 6.6, 15); subway(*F(470, 1077), 1.02 + pi, 2, 6.2, 14)
    f = Fr(*F(447, 957), .3); box('stone', f, -2.4, 2.4, -2, 2, 0, 3.); box('dark', f, -2, 2, 2., 2.04, .8, 2.6, '#525a5c', 's'); x, z = F(507, 916); cyl(x, z, 0, 9.5, 4.1, n=20, col='#c9d3d5', m='glassg', cap=False); cyl(x, z, 9.5, 9.9, 4.3, n=20, col='#dfe3e3'); cyl(x, z, 0, .5, 4.3, n=20, col='#b9bdbd')
    for k in range(10): a = k * pi / 5; bar((x + 4.1 * cos(a), 0, z + 4.1 * sin(a)), (x + 4.1 * cos(a), 9.5, z + 4.1 * sin(a)), .14, '#e5e8e8', 'steel')
    for h in (1.6, 3.5, 5.4, 7.3):
        for k in range(12): a = k * pi / 6 + h; g = Fr(x + 2.9 * cos(a), z + 2.9 * sin(a), a); [ringw(g, d, h + .34) for d in (-.5, .5)]; bar(g(-.5, 0, h + .34), g(.1, 0, h + .75), .05, ['#c0453c', '#3b6ea5', '#e0b23c', '#3d8a5f'][k % 4]); bar(g(.5, 0, h + .34), g(.1, 0, h + .75), .05, '#8b9092')
    cyl(x, z, 0, 9.5, .5, n=8, col='#8d9496', m='steel')
    # 북쪽 보도 쪽 출입구 10·11(올림픽로 정류장 앞)과 자전거 거치대
    d = np.array(SIDE[5]) - np.array(SIDE[3]); ang = atan2(d[1], d[0]); nrm = np.array((-d[1], d[0])) / np.hypot(*d)
    for t, n, fl in ((.18, 11, 0), (.86, 10, pi)):
        q = np.array(SIDE[3]) + d * t; e = LineString(SIDE).interpolate(LineString(SIDE).project(Point(q))); p = np.array((e.x, e.y)) + nrm * 9.6; subway(p[0], p[1], ang + fl, n, 4.2, 11.5)
    for t in np.arange(.34, .7, .035):
        e = LineString(SIDE).interpolate(LineString(SIDE).project(Point(*(np.array(SIDE[3]) + d * t)))); p = np.array((e.x, e.y)) + nrm * 7.8; g = Fr(p[0], p[1], ang + pi / 2); bar(g(-.6, 0, 0), g(-.6, 0, .8), .06, '#aeb4b6', 'steel'); bar(g(.6, 0, 0), g(.6, 0, .8), .06, '#aeb4b6', 'steel'); bar(g(-.6, 0, .8), g(.6, 0, .8), .06, '#aeb4b6', 'steel')
    # 잔디광장·광장의 의자와 등
    for a, b, n in (((40, 130), (190, 440), 6), ((590, 190), (400, 335), 4), ((645, 560), (600, 720), 4)):
        for p, q in zip(np.linspace(a, b, n), np.linspace(a, b, n) + 1e-3): x, z = Z1(tuple(p))[0]; bench(x, z, atan2(b[1] - a[1], b[0] - a[0]))
    for p in ((1160, 905), (1190, 1005), (1240, 1095), (1300, 1160), (1420, 975), (1480, 1040), (1300, 885), (1330, 1260), (1400, 1330), (1470, 1400), (1560, 1350), (1660, 1295), (1760, 1235), (1850, 1180), (1825, 960), (1865, 1040), (1600, 1005), (1720, 955), (2000, 1080), (2090, 1030), (560, 1040), (530, 1180), (640, 1010), (690, 1000), (760, 830), (900, 770), (1040, 700), (590, 1200), (700, 1530), (770, 1650), (800, 1700), (940, 1690), (1060, 1620)):
        x, z = F(*p)
        if SITE.contains(Point(x, z)) and not BLD.buffer(1).contains(Point(x, z)) and not unary_union([ASPH, TUN_W, TUN_E] + [q for q, _ in PITS]).buffer(.3).contains(Point(x, z)): lamp(x, z)
def ball(x, z, y, r, c, m='wht'):
    U, V = np.linspace(0, 2 * pi, 15), np.linspace(-pi / 2, pi / 2, 9); sheet(m, [[(x + r * cos(v) * cos(u), y + r * sin(v), z - r * cos(v) * sin(u)) for v in V] for u in U], np.zeros((15, 9, 2)), c)
def ringw(g, d, h, r=.32):
    for i in range(8): a, b = i * pi / 4, (i + 1) * pi / 4; bar(g(d + r * cos(a), 0, h + r * sin(a)), g(d + r * cos(b), 0, h + r * sin(b)), .04, '#33383a', n=3)
def pits():
    for p, fy in PITS:
        q = p.segmentize(1.5); flat('asph' if p in (RAMP,) else 'pave', q, fy, '#ffffff', seg=1.5); walls('ribw', q, fy, lambda x, z: .0, '#ffffff', out=False)
        for g in geoms(p): r = g.buffer(.28).difference(g); r = r.difference(LineString([RL[0], RL[1]]).buffer(3, cap_style=2).difference(Point(*RL[2]).buffer(1))) if p is RAMP else r; r = r.difference(Point(*erl.coords[-1]).buffer(3.4)) if p is EXR else r; prism(r, 0, .85, '#d6d1c4', 'stone', 'curb', '#cfcabd')
    e = RL[-1]; f = Fr(e[0], e[1], atan2(RL[-1][1] - RL[-2][1], RL[-1][0] - RL[-2][0])); box('dark', f, -.35, .1, -2.6, 2.6, -3.7, -.6, '#15181a', 'nsewt'); box('stone', f, -5.5, .3, -2.9, 2.9, -.5, .15, faces='nsewtb')
    for k in range(10): x, z = SUNK.centroid.coords[0]; blob(x + rq.uniform(-4, 4) * .6, -2.8, z + rq.uniform(-3, 3) * .6, .8, .6, .8, '#5f8a3c')
    for k in range(8): x, z = EXG.centroid.coords[0]; blob(x + rq.uniform(-4, 4), -2.8, z + rq.uniform(-4, 4), .9, .7, .9, '#55803f')
def gate_ramp():                                             # 시네마동 옆길의 지하 주차장 내리막(파란 유도선)
    LG = LineString(GATE); P = [np.array(LG.interpolate(s).coords[0]) for s in GS]; u = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]; u = [v / np.hypot(*v) for v in u]; n = [np.array((v[1], -v[0])) for v in u]; n = [v if v[0] < 0 else -v for v in n]; h = [-4.2 * sst(i / (len(P) - 2)) for i in range(len(P))]; a = [p + v * (GO - 2.3) for p, v in zip(P, n)]; b = [p + v * (GO + 2.3) for p, v in zip(P, n)]; e = lambda p, y: A(p[0], y, p[1])
    for i in range(len(P) - 1):
        both('asph', e(b[i], h[i]), e(b[i + 1], h[i + 1]), e(a[i + 1], h[i + 1]), e(a[i], h[i])); m0, m1 = (a[i] + b[i]) / 2, (a[i + 1] + b[i + 1]) / 2; t = n[i] * .28; both('line', e(m0 - t, h[i] + .03), e(m1 - t, h[i + 1] + .03), e(m1 + t, h[i + 1] + .03), e(m0 + t, h[i] + .03), '#3f8fd0')
        for q, s in ((a, -1), (b, 1)): both('ribw', e(q[i], h[i] - .2), e(q[i + 1], h[i + 1] - .2), e(q[i + 1], .9), e(q[i], .9)); w0, w1 = q[i] + n[i] * s * .28, q[i + 1] + n[i + 1] * s * .28; both('stone', e(w0, -.2), e(w1, -.2), e(w1, .9), e(w0, .9)); both('curb', e(q[i], .9), e(q[i + 1], .9), e(w1, .9), e(w0, .9), '#d3cfc4')
    both('dark', e(a[-1], -4.4), e(b[-1], -4.4), e(b[-1], .3), e(a[-1], .3), '#141718'); k = len(P) - 4; g = Polygon([tuple(q) for q in a[k:]] + [tuple(q) for q in b[k:]][::-1]).buffer(.5, join_style=2); prism(g, 2.3, 2.6, '#c9ced0', 'paint', bot=True)
    for q in (a, b): [bar(e(q[i], .9), e(q[i], 2.3), .14, '#8d9496') for i in range(k, len(P))]; [both('glassg', e(q[i], .9), e(q[i + 1], .9), e(q[i + 1], 2.3), e(q[i], 2.3), '#a9c9cb') for i in range(k, len(P) - 1)]
GS = np.linspace(38, 92, 11); GO = 10.4; _lg = LineString(GATE); 
def gpoly():
    P = [np.array(_lg.interpolate(s).coords[0]) for s in GS]; u = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]; n = [np.array((v[1], -v[0])) / np.hypot(*v) for v in u]; n = [v if v[0] < 0 else -v for v in n]; return Polygon([tuple(p + v * (GO - 2.3)) for p, v in zip(P, n)] + [tuple(p + v * (GO + 2.3)) for p, v in zip(P, n)][::-1]).buffer(0)
GPOLY = gpoly(); REG = [(n, g.difference(GPOLY), c) for n, g, c in REG]
# ── 나무: 장송(키 큰 소나무)이 길가를 두르고 안쪽은 둥근 활엽수·단풍. 약 9m 간격 ──
def scatter(g, d, kinds, edge=1.3, s=(.85, 1.1), have=[]):
    g = g.buffer(-edge)
    if g.is_empty: return []
    x0, y0, x1, y1 = g.bounds; out = []
    for _ in range(int(g.area * 1.2) + 40):
        p = (rq.uniform(x0, x1), rq.uniform(y0, y1))
        if g.contains(Point(p)) and all(dist(p, q[:2]) > d for q in out + have): out.append((*p, rq.choice(kinds), rq.uniform(*s)))
    return out
def trees():
    T = []; hard = unary_union([BLD.buffer(2.2), ASPH.buffer(.8), TUN_W.buffer(1.4), TUN_E.buffer(1.4), GPOLY.buffer(1.5), PROM.buffer(.3)] + [p.buffer(1.) for p, _ in PITS] + [LineString(WALLP).buffer(1.6), GBOX.buffer(1)])
    def add(g, d, kinds, **k): T.extend(scatter(g.intersection(SITE).difference(hard), d, kinds, have=T, **k))
    P, R, M = 'pine', 'round', 'maple'
    add(WSB, 8, [P, P, P, M]); add(SWB, 7.6, [P, P, P, R, R, M]); [add(q, 8, [P, P, P, R, R, M]) for q in NWB]; add(BN, 7.5, [R, R, R, M]); add(BE, 8, [R, R, R, R, M]); add(B2, 7.8, [R, R, R, R, M]); add(FG, 9, [R, R, R, M], s=(.55, .75)); add(BS1, 7.8, [R, R, R, M]); add(B3, 7.8, [R]); add(B4, 7.5, [R]); [add(q, 7.8, [R, R, R, R, M]) for q in EVT]
    add(NEG.difference(POND.buffer(1)).difference(SND).difference(NEP.buffer(.4)), 8.6, [P, R, R, M]); add(SOUTH.difference(unary_union(S_P).buffer(.6)), 8.4, [R, R, R, R, R, P, P, M]); add(SBELT, 8.5, [R, P], edge=.6); add(MG, 9, [R], s=(.5, .7)); add(I1, 8.5, [P, R], s=(.6, .8)); add(I2, 7, [P]); add(HB, 7, [R], edge=.8, s=(.6, .8)); add(CLN, 11, [P], s=(.7, .9))
    row = lambda Q, d: [(q[0], q[1], 'pine', rq.uniform(.85, 1.05)) for q in resample(Q, d)]                     # 올림픽로 쪽 소나무 줄
    nl = off([SIDE[i] for i in (3, 4, 5, 6)], 15.5); cand = row(nl, 9) + row(off([OLY[2], OLY[3]], 25), 9); free = SITE.buffer(-1.5).difference(hard)
    for q in cand:
        if free.contains(Point(q[:2])) and all(dist(q[:2], w[:2]) > 7.5 for w in T): T.append(q)
    for x, z, k, s in T:
        if k == 'pine' and not any(g.contains(Point(x, z)) for n, g, _ in REG if n in ('bed', 'lawn', 'flower')): flat('curb', Point(x, z).buffer(.9, 4), .04, '#6b5d48')
        tree(x, z, k, s, .15)
    for n, g, c in REG:
        if n in ('bed', 'flower') and c:
            for x, z, _, _ in scatter(g.difference(hard.buffer(-.6)), 3.9 if g.area < 900 else 5.5, ['b'], edge=.9): all(dist((x, z), w[:2]) > 1.6 for w in T) and bush(x, z, rq.uniform(.45, .85), y=.1)
    print('나무', len(T)); return T
def build(out):
    textures(); import mtex as X; [TEX.__setitem__(k, v) for k, v in _mt(X).items()]; floors(); marks(); under(); props(); pits(); gate_ramp(); median(); joints(); save(f'{out}/site.glb', '롯데월드타워_광장'); T = trees(); save(f'{out}/trees.glb', '롯데월드타워_나무'); return T
def _mt(X): k0 = set(TEX); X.std(); return {k: TEX[k] for k in TEX if k not in k0}
if __name__ == '__main__': build(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/out')
