# 센트라스 서쪽: 단지 땅(danji.glb)·통합 상가(shops.glb)·간판(signs.glb) — python3 build.py 출력폴더. 그리기 함수는 텐즈힐 1·2단지 build.py를 같이 쓴다
import sys, os
HERE2 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE2); sys.path.append(os.path.join(HERE2, '../make_xi'))
from kit import *; import btex; from ground import _sb
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire')); OUTD = sys.argv[1]; b0 = SITE.bounds
exec(cut('build.py', '_src = open', 'V3 = lambda').replace('HERE,', 'T1,')); V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
exec(cut('build.py', "_g = _src[", 'def rims():      ').replace("'deckend')", "'deckend', 'terr')"))
_blk = Polygon(D_((560, 560), (1210, 700), (1210, 760), (560, 760))); wm = lambda p: 'dkgr' if _blk.contains(Point(p)) else 'gran2'
exec(cut('build.py', 'def rims():      ', 'SKIPR =')); exec(cut('build.py', 'class Wall:', '# ── 상가 밑동')); exec(cut('build.py', 'def portal(', "_q = D_(*PARKR)")); exec(cut('build.py', 'def srail(', "srail((1688")); exec(cut('build.py', 'def pavil(', 'pavil(1572')); exec(cut('build.py', 'def bench(', 'def snap(')); exec(cut('build.py', 'def loop(', 'for k, (g, h) in TEN'))
_b2 = open(os.path.join(HERE2, '../make_tenshill2/build.py'), encoding='utf8').read(); c2 = lambda a, e: _b2[_b2.index(a):_b2.index(e, _b2.index(a))]
exec(c2('def shop(w,', "for k in ('A', 'B'")); exec(c2('def poly(w,', 'cl = lambda')); exec(c2('def pend(', 'pend(PK'))
SKIPR = Polygon()
# ════ 단지 땅 ════
ground()
pend(RN, 5.2, -46, 3.0, 5, 'parkin', 1.3); pend(RS, 4.7, -44.6, 3.0, 5, 'parkin', 1.3)
yf = lambda P, v: fence(along(LineString(D_(*P)), 4), 'bfence', 1.2, None, [v] * len(along(LineString(D_(*P)), 4)))
yf([(582, 596), (582.5, 1048), (584, 1106)], YW); yf([(300, 1446), (600, 1446), (637, 1452)], YW)
for (a, b, w, h0, h1) in STN[:4]: srail(a, b, w, h0, h1)
fence(along(LineString(D_((652, 1480), (800, 1466), (872, 1478))), 4), 'bfence', 1.2, None)
for L, w_ in ((RN, 5.9), (RS, 5.4)):                       # 주차장 길 옆 난간
    q = np.array(L.coords); u = (q[-1] - q[0]) / dist(q[0], q[-1]); v = np.array((-u[1], u[0]))
    for s in (1, -1): P = along(LineString([tuple(p + v * s * w_) for p in q[1:]]), 4); fence(P, 'bfence', 1.1, None)
def booth(px, py, a=0): f = Fr(*D(px, py), a); y = YG(*D(px, py)); box3('white', f, -1.3, 1.3, -1.1, 1.1, y - .3, y + 2.9, None, 'nsewt'); box3('paint', f, -1.6, 1.6, -1.4, 1.4, y + 2.9, y + 3.15, '#4a4f54', 'nsewtb'); [quad('bwin', f(-1.1, s * 1.12, y + 1), f(1.1, s * 1.12, y + 1), f(1.1, s * 1.12, y + 2.3), f(-1.1, s * 1.12, y + 2.3)) if s > 0 else quad('bwin', f(1.1, s * 1.12, y + 1), f(-1.1, s * 1.12, y + 1), f(-1.1, s * 1.12, y + 2.3), f(1.1, s * 1.12, y + 2.3)) for s in (1, -1)]; [(lambda p, r: _sign0('inform', (p[0], p[2]), (r[0], r[2]), y + 2.42, y + 2.84, 0))(f(-s * 1.1, s * 1.15, 0), f(s * 1.1, s * 1.15, 0)) for s in (1, -1)]
booth(1052, 652); booth(884, 1775)
def board(k, px, py, a, w, h, y1=0, col='#3f4448'): f = Fr(*D(px, py), a); y = YG(*D(px, py)); [cyl('paint', *f(s * w * .42, 0, 0)[::2], y - .2, y + y1 + h, .05, n=6, col='#8a8f94', cap=False) for s in (1, -1)]; col and box3('paint', f, -w / 2, w / 2, -.07, .07, y + y1, y + y1 + h, col, 'nsewtb'); [(lambda p, r: _sign0(k, (p[0], p[2]), (r[0], r[2]), y + y1 + .03, y + y1 + h - .03, 0))(f(-s * w / 2, s * .09, 0), f(s * w / 2, s * .09, 0)) for s in ((1, -1) if col else (1,))]
board('mallp', 928, 1786, 0, 1.8, 1.0, 1.6); board('park3d', 1328, 782, .55, 8.0, 1.3, .5, None)
slide(*D(790, 1330), .3); slide(*D(870, 1345), 1.1); swing(*D(830, 1310), 0); slide(*D(1095, 900), .2); swing(*D(1075, 930), 0); slide(*D(1080, 1235), .4); swing(*D(1125, 1250), 0)
for k, (g, h) in COURT.items():
    q_ = list(g.exterior.coords)[:4]; c = np.mean(q_, axis=0); y = Y(h) + .03; loop([tuple(c + (np.array(p) - c) * .85) for p in q_], y); a, b_ = [(np.array(q_[i]) + np.array(q_[i + 1])) / 2 for i in (0, 2)]; bar('paint', V3(c + (a - c) * .85, y), V3(c + (b_ - c) * .85, y), .07, '#f1f2ee'); fence(along(LineString([*q_, q_[0]]), 5), 'wire', 3.2, '#3f6a50', None, .09)
for p in ((612, 1205), (960, 1300), (960, 1395), (1160, 1240), (345, 1110), (1090, 830), (1250, 2040)): pavil(*p)
for p, a in (((760, 1262), 0), ((900, 1262), 0), ((680, 1420), .3), ((1045, 1560), 0), ((1230, 1560), 0), ((1300, 760), .6), ((1338, 700), 1.2), ((1300, 1110), 1.57), ((1300, 1400), 1.57), ((1300, 1700), 1.57), ((470, 1100), 0), ((430, 840), 0), ((1290, 2030), .4)): bench(*p, a)
for px, py, r in ((1262, 690, 1.3), (1300, 672, 1.0), (1240, 660, 1.1)): blob(*V3(D(px, py), YG(*D(px, py)) + .35), r, .45, r * .7, '#c9cac8')      # 모서리 광장 돌 의자
# ── 나무 ──
CORE = unary_union([foot(k, 'base').buffer(4.2) for k in BB] + [foot(k).buffer(3) for k in BB] + [EG[k].buffer(3) for k in EG] + [PODS[k].buffer(3) for k in PODS] + [CHG.buffer(5), RN.buffer(9), RS.buffer(8)])
av = unary_union([CORE] + [r[1].buffer(1.5) for r in REG if r[0] in ('drive', 'stair', 'step', 'path', 'play', 'court', 'terr', 'pod', 'walk')]); T = []; exec(cut('build.py', 'def plant(', 'av0 = av'))
K_ = ['round', 'round', 'pine', 'pine', 'ginkgo', 'maple']; YE = LineString(D_((590, 596), (430, 562), (300, 536), (280, 600), (280, 1000), (300, 1150), (300, 1440))).buffer(11)
plant(YARDG.intersection(YE).buffer(-1.8), 42, ['pine', 'pine', 'pine', 'round'], 8, (.7, .95)); plant(YARDG.buffer(-3), 46, K_, 10, (.6, .9))
_a = av; av = CORE; [plant(g.buffer(-1), 3, ['pine'], 7, (.95, 1.15)) for g in GB]; av = _a
plant(N_.intersection(BX(620, 1210, 560, 1770)).difference(CHY).buffer(-1.5), 150, K_, 9, (.65, 1.0)); plant(_sb.buffer(-2), 14, ['pine', 'pine', 'round'], 8, (.8, 1.0)); plant(S_.intersection(BX(1200, 1332, 1975, 2085)).buffer(-1), 12, ['round', 'pine', 'maple'], 8, (.7, .95))
av = unary_union([CORE.difference(CHG.buffer(5)), CHG.buffer(2)]); plant(BX(340, 640, 1464, 1480), 12, ['pine', 'round'], 8, (.7, .9)); plant(G_((292, 1462), (328, 1462), (326, 1520), (300, 1560), (290, 1540)), 3, ['pine'], 7, (.8, 1)); plant(G_((612, 1720), (640, 1695), (700, 1690), (726, 1722), (700, 1755), (640, 1752)), 4, ['pine', 'round'], 7, (.7, .9)); av = _a
I = SITE.buffer(-2.4).difference(unary_union([_a, *[r[1] for r in REG if r[0] == 'front']])); shapely.prepare(I)
for i in range(420):
    p = (R0.uniform(*b0[::2]), R0.uniform(*b0[1::2]))
    if shapely.contains_xy(I, *p): [bush(p[0] + R0.uniform(-2, 2), p[1] + R0.uniform(-2, 2), R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 5 == 0 else '#5f8a3c'])) for _ in range(3)]
for g in GB: [bush(R0.uniform(*g.bounds[::2]), R0.uniform(*g.bounds[1::2]), R0.uniform(.5, .75), R0.choice(['#7a6a48', '#5f8a3c', '#6b7a40'])) for _ in range(9)]
for (L_1, f_), wd in PATHS:
    for k in range(1, int(L_1.length // 34) + 1): p, r = L_1.interpolate(k * 34 - 12), L_1.interpolate(k * 34 - 11); n = np.array((-(r.y - p.y), r.x - p.x)); c = np.array((p.x, p.y)) + n * (wd / 2 + 1.6); shapely.contains_xy(SITE, *c) and not CORE.contains(Point(c)) and lamp(*c)
save(os.path.join(OUTD, 'danji.glb'), 'CentrasWest'); G.clear()
exec(open(os.path.join(HERE2, 'mall.py'), encoding='utf8').read())
# ── 간판 모음 ──
exec(cut('build.py', 'SLOT = {}').replace("'TenshillSigns'", "'CentrasSigns'").replace("os.path.join(HERE, 'shop_slots.json')", "os.path.join(HERE2, 'shop_slots.json')"))
